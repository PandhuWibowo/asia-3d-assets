"""Renders pictures on a k3s cluster of small servers, together with this computer or without it. Needs only Python here, and Blender for the last step.
    git config farm.nodes "one two three"     once: the servers, by the names they have in ~/.ssh/config and in the cluster
    python3 tools/farm/farm.py install        puts Blender and Godot on them, one after the other (k3s.yaml, install.py)
    python3 tools/farm/farm.py photo scene.blend out.png --width 3840 --samples 256 --here 6
    python3 tools/farm/farm.py photo scene.blend folder --cameras front,rear
    python3 tools/farm/farm.py run one folder -- blender -b -P bake.py     any command on one server: sends the folder, brings back what the command wrote
    python3 tools/farm/farm.py status         what runs now. `stop` ends it, `remove` takes the farm off the cluster
Every machine renders some of the samples of the whole picture (part.py). At the end the shares are averaged and denoised once (merge.py), so the picture is
the same as from one machine that renders all samples. The scene has to be packed into one file (File > External Data > Pack Resources).
After an interruption the same command goes on where it stopped: finished shares stay in dist/farm/, and the servers keep rendering without this computer."""
import argparse, hashlib, json, os, pathlib, re, shlex, shutil, subprocess, sys, tarfile, tempfile, time
from concurrent.futures import ThreadPoolExecutor
HERE = pathlib.Path(__file__).resolve().parent; ROOT = HERE.parent.parent; STORE = ROOT / "dist/farm"
NODES = (os.environ.get("FARM_NODES") or subprocess.run(["git", "-C", ROOT, "config", "farm.nodes"], capture_output=True, text=True).stdout).split()
IMAGE = "docker.io/library/python:3.13-slim-trixie@sha256:8ecf205d1da0963036b80808e1d91b2a92c6eb305ecf9e663b5b4934e33d0f1f"
KUBECTL = "sudo -n /usr/local/bin/k3s kubectl"; IN = KUBECTL + " -n render"
SSH = ["ssh", "-o", "BatchMode=yes", "-o", "ConnectTimeout=15", "-o", "ServerAliveInterval=15", "-o", "ControlMaster=auto", "-o", "ControlPath=~/.ssh/farm-%C", "-o", "ControlPersist=120"]
BLENDER = os.environ.get("BLENDER") or shutil.which("blender") or "/Applications/Blender.app/Contents/MacOS/Blender"
VERSION = hashlib.sha256("".join(re.findall(r"^(?:BLENDER|GODOT|LIBRARIES) = .*", (HERE / "install.py").read_text(), re.M)).encode()).hexdigest()[:12]  # of the tools that belong on the servers
WAIT = 'mkdir -p "$TMPDIR" "$HOME"; until [ -e go ]; do sleep 2; done; bash go 2>&1; echo "FARM exit $?"; until [ -e bye ]; do sleep 5; done'

def ssh(command, **k): return subprocess.run([*SSH, NODES[0], command], **k)
class Failed(SystemExit): """The command on the server ended with an error."""
def kube(command, data=None, must=True):
    for _ in range(20):
        r = ssh(f"{IN} {command}", input=data, capture_output=True, text=True)
        if r.returncode != 255: break  # 255 = ssh itself: the line is down for a moment, and the job on the server goes on
        time.sleep(10)
    if must and r.returncode: sys.exit(f"kubectl {command.split(' --')[0]}: {r.stderr.strip()}")
    return r.stdout
def apply(*things): kube("apply -f -", json.dumps({"apiVersion": "v1", "kind": "List", "items": things}))
def job(role, node, command, memory):
    """One job per server and role. It gets nearly the whole processor, but only as long as nobody else on the server wants it.
    All jobs have the same SELinux level: with one of its own, each new job would take the tools away from the job that already runs beside it."""
    name = f"{role}-{node}"; labels = {"app": "render", "role": role}
    pod = {"restartPolicy": "Never", "nodeSelector": {"kubernetes.io/hostname": node}, "priorityClassName": "render", "serviceAccountName": "render", "automountServiceAccountToken": False, "enableServiceLinks": False, "terminationGracePeriodSeconds": 3,
        "securityContext": {"runAsUser": 65534, "runAsGroup": 65534, "fsGroup": 65534, "runAsNonRoot": True, "seLinuxOptions": {"level": "s0:c271,c828"}, "seccompProfile": {"type": "RuntimeDefault"}},
        "containers": [{"name": "farm", "image": IMAGE, "command": ["bash", "-c", command], "workingDir": "/work",
            "env": [{"name": k, "value": v} for k, v in {"HOME": "/work/home", "TMPDIR": "/work/tmp", "LD_LIBRARY_PATH": "/tools/lib", "PATH": "/tools/blender:/tools/godot:/usr/local/bin:/usr/bin:/bin", "PYTHONUNBUFFERED": "1"}.items()],
            "resources": {"requests": {"cpu": "10m", "memory": "64Mi"}, "limits": {"cpu": "1700m", "memory": memory, "ephemeral-storage": "14Gi"}},
            "securityContext": {"allowPrivilegeEscalation": False, "readOnlyRootFilesystem": True, "capabilities": {"drop": ["ALL"]}},
            "volumeMounts": [{"name": "work", "mountPath": "/work"}, {"name": "scripts", "mountPath": "/farm", "readOnly": True}, {"name": "tools", "mountPath": "/tools", "readOnly": role != "install"}]}],
        "volumes": [{"name": "work", "emptyDir": {"sizeLimit": "12Gi"}}, {"name": "scripts", "configMap": {"name": "scripts"}}, {"name": "tools", "persistentVolumeClaim": {"claimName": f"tools-{node}"}}]}
    return {"apiVersion": "batch/v1", "kind": "Job", "metadata": {"name": name, "namespace": "render", "labels": labels}, "spec": {"backoffLimit": 0, "activeDeadlineSeconds": 86400, "ttlSecondsAfterFinished": 120, "template": {"metadata": {"labels": labels}, "spec": pod}}}
def scripts(): return {"apiVersion": "v1", "kind": "ConfigMap", "metadata": {"name": "scripts", "namespace": "render"}, "data": {n: (HERE / n).read_text() for n in ("install.py", "part.py")}}
def start(role, nodes, command=WAIT, memory="3584Mi"):
    """Starts one job on each server and gives back the names of the pods, once they run."""
    apply(scripts(), *(job(role, n, command, memory) for n in nodes)); pods = {}
    for n in nodes: kube(f"wait --for=create pod -l batch.kubernetes.io/job-name={role}-{n} --timeout=60s"); kube(f"wait --for=condition=Ready pod -l batch.kubernetes.io/job-name={role}-{n} --timeout=170s"); pods[n] = pod_of(role)[n]
    return pods
def pod_of(role): return {p["spec"]["nodeName"]: p["metadata"]["name"] for p in json.loads(kube(f"get pods -l role={role} -o json"))["items"] if p["status"]["phase"] == "Running" and "deletionTimestamp" not in p["metadata"]}
def end(role, nodes): kube(f"delete job --ignore-not-found --cascade=foreground --wait=true {' '.join(f'{role}-{n}' for n in nodes)}")  # foreground: waits until the pods are gone too, or the next start would wait for a dying pod
def digest(path):
    with open(path, "rb") as f: return hashlib.file_digest(f, "sha256").hexdigest()
def send(pods, path, name):
    """Uploads a file once. The first server hands it to all pods."""
    give = f"""f=$(mktemp -p /var/tmp farm.XXXXXX); trap 'rm -f "$f"' EXIT; cat > "$f"; for p in {' '.join(pods)}; do {IN} exec -i "$p" -- sh -c 'cat > {name}.part && mv {name}.part {name} && sha256sum {name}' < "$f" & done; wait"""
    for _ in range(3):
        with open(path, "rb") as f: r = ssh(give, stdin=f, capture_output=True, text=True)
        if r.stdout.count(digest(path)) == len(pods): return
    sys.exit(f"{path} does not arrive in one piece: {r.stderr.strip()}")
def fetch(pod, name, target):
    """Goes through a file on the first server, because kubectl cuts the connection when the reader is as slow as a home line."""
    for _ in range(3):
        with open(f"{target}.part", "wb") as f: ssh(f"""f=$(mktemp -p /var/tmp farm.XXXXXX); trap 'rm -f "$f"' EXIT; {IN} exec {pod} -- cat {shlex.quote(name)} > "$f" && cat "$f\"""", stdout=f, stderr=subprocess.DEVNULL)
        if kube(f"exec {pod} -- sha256sum {shlex.quote(name)}").split()[0] == digest(f"{target}.part"): return os.replace(f"{target}.part", target)
    sys.exit(f"{name} does not arrive in one piece from {pod}")
def go(pods, command):
    for p, c in zip(pods, command): kube(f"exec -i {p} -- sh -c 'cat > go.part && mv go.part go'", c)
def servers():
    """The servers that are in the cluster, ready, and have the tools."""
    there = {n["metadata"]["name"] for n in json.loads(ssh(f"{KUBECTL} get nodes -o json", capture_output=True, text=True, check=True).stdout)["items"] if any(c["type"] == "Ready" and c["status"] == "True" for c in n["status"]["conditions"])}
    claims = {c["metadata"]["name"]: c["metadata"].get("annotations", {}).get("farm/tools") for c in json.loads(kube("get pvc -o json"))["items"]}
    return [n for n in NODES if n in there], [n for n in NODES if n in there and claims.get(f"tools-{n}") == VERSION]
def follow(role, pods, extra=lambda: "", every=15):
    """Waits until every pod is done and yields its server, with a line about the progress in between."""
    left, seen = dict(pods), ""
    while left:
        lines = {n: kube(f"logs {p} --tail=60", must=False) for n, p in left.items()}
        for n, text in lines.items():
            if m := re.search(r"FARM exit (\d+)", text):
                if m[1] != "0": raise Failed(f"{n} stopped with an error:\n" + "\n".join(text.splitlines()[-25:]))
                del left[n]; yield n
            elif not text and n not in pod_of(role): sys.exit(f"{n}: the pod is gone. The same command starts its share again.")
        state = "  ".join(f"{n} {(re.findall(r'FARM at (.*)', t) or ['starts'])[-1]}" for n, t in lines.items() if n in left) + "  " + extra()
        if state.strip() and state != seen: print(time.strftime("%H:%M:%S"), state, flush=True); seen = state
        if left: time.sleep(every)

def install(a):
    r = ssh(f"{KUBECTL} get nodes -o name", capture_output=True, text=True); known = r.stdout.replace("node/", "").split()
    if not known or set(NODES) - set(known): sys.exit(f"The cluster has {known or 'no'} nodes, not {NODES}. {r.stderr}")
    r = ssh(f"{KUBECTL} apply -f -", input=(HERE / "k3s.yaml").read_text(), text=True, capture_output=True); print(r.stdout + r.stderr, end="")
    if r.returncode: sys.exit("The cluster does not take k3s.yaml")
    for n in a.only or NODES:
        apply({"apiVersion": "v1", "kind": "PersistentVolumeClaim", "metadata": {"name": f"tools-{n}", "namespace": "render"}, "spec": {"accessModes": ["ReadWriteOnce"], "storageClassName": "local-path", "resources": {"requests": {"storage": "4Gi"}}}})
        end("install", [n]); print(f"{n}: installing", flush=True); pods = start("install", [n], memory="1536Mi"); go(pods.values(), ["python3 /farm/install.py /tools"])
        for _ in follow("install", pods, every=10): print(kube(f"logs {pods[n]}"), end="", flush=True)
        kube(f"annotate --overwrite pvc tools-{n} farm/tools={VERSION}"); end("install", [n])

def photo(a):
    scene, out = pathlib.Path(a.scene).resolve(), pathlib.Path(a.out).resolve(); cameras = [c for c in a.cameras.split(",") if c]
    if cameras and out.suffix: sys.exit("With --cameras the second name is a folder")
    key = hashlib.sha256(f"{digest(scene)} {a.width} {a.samples} {cameras}".encode()).hexdigest()[:12]; box = STORE / key; box.mkdir(parents=True, exist_ok=True); plan = box / "plan.json"
    up, ready = servers(); speeds = json.loads((STORE / "speed.json").read_text()) if (STORE / "speed.json").exists() else {}
    if plan.exists(): shares = json.loads(plan.read_text()); print("Going on with", key)
    else:
        machines = [n for n in ready if n in (a.on or ready)] + ["here"] * bool(a.here); known = [speeds[m] for m in machines if m in speeds]
        if not machines: sys.exit("No server has the tools: run farm.py install")
        weight = [speeds.get(m, sum(known) / len(known) if known else 1) for m in machines]; edges = [round(a.samples * sum(weight[:i]) / sum(weight)) for i in range(len(machines) + 1)]
        shares = [[m, s, e - s] for m, s, e in zip(machines, edges, edges[1:]) if e > s]; plan.write_text(json.dumps(shares))
    files = lambda s, c: [f"{x or 'picture'}.{s:05d}.{c}.exr" for x in cameras or [""]]; open_ = [x for x in shares if not all((box / f).exists() for f in files(*x[1:]))]
    task = lambda s, c, threads, folder: json.dumps({"samples": a.samples, "start": s, "count": c, "width": a.width, "threads": threads, "cameras": cameras, "out": folder})
    print("  ".join(f"{m}: {c} of {a.samples} samples" for m, s, c in shares), flush=True); local = None; log = box / "here.log"
    if mine := [x for x in open_ if x[0] == "here"]:
        local = subprocess.Popen(["nice", "-n", "10", BLENDER, "-b", "--factory-startup", scene, "--python-exit-code", "1", "-P", HERE / "part.py", "--", task(*mine[0][1:], a.here or 6, str(box))], stdout=open(log, "w"), stderr=subprocess.STDOUT)
    far = {m: (s, c) for m, s, c in open_ if m != "here"}; running = {}
    if far:
        busy = json.loads(kube("get jobs -l role=photo -o json"))["items"]; other = [j["metadata"]["name"] for j in busy if j["metadata"].get("annotations", {}).get("farm/picture") not in (None, key)]
        if other: sys.exit("The servers still render another picture. Wait for it, or end it with: farm.py stop")
        running = {n: p for n, p in pod_of("photo").items() if n in far}; fresh = [n for n in far if n not in running]
        if fresh:
            end("photo", fresh); new = start("photo", fresh); kube(f"annotate --overwrite job {' '.join(f'photo-{n}' for n in fresh)} farm/picture={key}")
            print(f"Sending {scene.stat().st_size / 1e6:.0f} MB to {len(new)} servers", flush=True); send(new.values(), scene, "scene.blend")
            go(new.values(), [f"exec blender -b --factory-startup scene.blend --python-exit-code 1 -P /farm/part.py -- {shlex.quote(task(*far[n], 2, 'out'))}" for n in new]); running |= new
        for n in follow("photo", running, lambda: f"here {(re.findall(r'FARM at (.*)', log.read_text()) or ['starts'])[-1]}" if local and local.poll() is None else ""):
            text = kube(f"logs {running[n]} --tail=60"); print(f"{n}:", "; ".join(re.findall(r"FARM done (.*)", text)), flush=True)
            for f in files(*far[n]): fetch(running[n], f"out/{f}", box / f)
            end("photo", [n]); note(speeds, n, text)
    if local:
        if local.wait(): sys.exit("The share of this computer failed:\n" + "\n".join(log.read_text().splitlines()[-25:]))
        print("here:", "; ".join(re.findall(r"FARM done (.*)", log.read_text()))); note(speeds, "here", log.read_text())
    (STORE / "speed.json").write_text(json.dumps(speeds)); (out if cameras else out.parent).mkdir(parents=True, exist_ok=True)
    for i, c in enumerate(cameras or [""]):
        target = out / f"{c}.png" if cameras else out; r = subprocess.run([BLENDER, "-b", "--factory-startup", scene, "--python-exit-code", "1", "-P", HERE / "merge.py", "--", target, *(box / files(s, n)[i] for _, s, n in shares)], capture_output=True, text=True)
        if r.returncode: sys.exit(r.stdout[-3000:] + r.stderr[-3000:])
        print(re.search(r"FARM (saved .*)", r.stdout)[1])
    if not a.keep: shutil.rmtree(box)
def note(speeds, machine, text):
    """Remembers how fast a machine is, so that next time all of them finish together."""
    if m := re.findall(r"(\d+) samples at (\d+) x (\d+) in (\d+) s", text): speeds[machine] = round(sum(int(n) * int(w) * int(h) for n, w, h, _ in m) / max(sum(int(t) for *_, t in m), 1))

def run(a):
    folder = pathlib.Path(a.folder).resolve(); command = a.command[1:] if a.command[:1] == ["--"] else a.command
    if a.node not in servers()[1]: sys.exit(f"{a.node} is not ready, or has no tools")
    if a.node in pod_of("run"): sys.exit(f"{a.node} is still busy, see: farm.py status")
    end("run", [a.node])
    try: pod = start("run", [a.node])[a.node]
    except SystemExit: end("run", [a.node]); raise  # it never became ready: no idle job stays on the server
    with tempfile.TemporaryDirectory() as t:
        with tarfile.open(f"{t}/in.tar", "w") as f: f.add(folder, "job")
        send([pod], f"{t}/in.tar", "in.tar")
        go([pod], [f"tar xf in.tar && rm in.tar && cd job && touch ../began && sleep 1 && {shlex.join(command)} || exit; find . -type f -newer ../began -print0 | tar cf ../out.tar --null -T -"])
        try:
            for _ in follow("run", {a.node: pod}): print(kube(f"logs {pod} --tail=15"), end="")
        except Failed: end("run", [a.node]); raise  # nothing stays behind on the server
        fetch(pod, "out.tar", f"{t}/out.tar")
        with tarfile.open(f"{t}/out.tar") as f: names = f.getnames(); f.extractall(folder, filter="data")
    end("run", [a.node]); print(f"{len(names)} files came back:", *names[:20])

def status(a):
    print(ssh(f"{KUBECTL} top nodes; {IN} get pods -o wide --no-headers 2>&1 | awk '{{print $1, $3, $5, $7}}'; {IN} top pods --no-headers 2>/dev/null", capture_output=True, text=True).stdout, end=""); up, ready = servers(); print("Tools installed on:", *(ready or ["none"]))
def stop(a): kube("delete jobs -l app=render --wait=true"); print("Nothing is running any more.")
def remove(a):
    if input("This deletes the namespace `render` with Blender and Godot from the cluster. Type yes: ") == "yes": print(ssh(f"{KUBECTL} delete namespace render; {KUBECTL} delete priorityclass render", capture_output=True, text=True).stdout)

if __name__ == "__main__":
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); s = p.add_subparsers(required=True, metavar="command")
    c = s.add_parser("install"); c.add_argument("--only", nargs="*", help="only these servers"); c.set_defaults(f=install)
    c = s.add_parser("photo"); c.add_argument("scene"); c.add_argument("out"); c.add_argument("--width", type=int, default=0, help="in pixels, instead of the size in the scene"); c.add_argument("--samples", type=int, default=256); c.add_argument("--cameras", default="", help="names of cameras, with commas")
    c.add_argument("--here", type=int, default=0, metavar="THREADS", help="let this computer render a share, too"); c.add_argument("--on", nargs="*", help="only these servers"); c.add_argument("--keep", action="store_true", help="keep the shares in dist/farm/"); c.set_defaults(f=photo)
    c = s.add_parser("run"); c.add_argument("node"); c.add_argument("folder"); c.add_argument("command", nargs=argparse.REMAINDER); c.set_defaults(f=run)
    for n, f in ("status", status), ("stop", stop), ("remove", remove): s.add_parser(n).set_defaults(f=f)
    a = p.parse_args()
    if not NODES: sys.exit('No servers yet: git config farm.nodes "one two three"')
    a.f(a)
