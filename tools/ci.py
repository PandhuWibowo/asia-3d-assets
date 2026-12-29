"""Everything that has to be right before a push, the same on your computer and on GitHub.
    python3 tools/ci.py                     what changed since origin/main
    python3 tools/ci.py --since COMMIT      what changed since a commit
    python3 tools/ci.py --all               everything
    git config core.hooksPath .githooks     once: from then on `git push` runs this first and stops at an error. `git push --no-verify` goes past it
Needs Python and git. With pipx it also runs the linters, with Node.js it reads the scripts of the gallery and tries the MCP server. On GitHub nothing may be left out."""
import argparse, os, pathlib, shutil, subprocess, sys, tempfile, time
from concurrent.futures import ThreadPoolExecutor
ROOT = pathlib.Path(__file__).resolve().parent.parent; STRICT = bool(os.environ.get("CI")); RUFF, ZIZMOR, ACTIONLINT = "ruff==0.17.8", "zizmor==1.33.1", "actionlint-py==1.7.12.25"; SHELLCHECK = "shellcheck-py==0.12.0.1"
def git(*a): return subprocess.run(["git", *a], cwd=ROOT, check=True, capture_output=True, text=True).stdout
def run(*command): r = subprocess.run([str(c) for c in command], cwd=ROOT, stdout=subprocess.PIPE, stderr=subprocess.STDOUT, text=True); return r.returncode, r.stdout.strip()
def files(*patterns): return [f for f in git("ls-files", "-z", *patterns).split("\0") if f and (ROOT / f).exists()]
def pipx(package, *a):
    """A linter in exactly this version, without installing it for good."""
    if not shutil.which("pipx"): return None, "pipx is missing"
    code, text = run("pipx", "run", "--spec", package, package.split("==")[0].removesuffix("-py"), *a)
    return (None, "it could not be loaded") if code and any(s in text for s in ("No matching distribution", "ConnectionError", "Failed to establish", "No route to host", "nodename nor servname")) else (code, text)
def assets(since): return run(sys.executable, "tools/site/check.py", *(["--since", since] if since else []))
def surfaces(since):
    """Hints and never an error: where a new model has two surfaces on one spot."""
    if not shutil.which("pipx"): return None, "pipx is missing"
    new = {pathlib.PurePath(f) for f in git("diff", "--name-only", "-z", "--diff-filter=d", f"{since}...HEAD", "--", "assets").split("\0") if f} if since else set(map(pathlib.PurePath, files("assets/*.glb"))); names = sorted(f.stem for f in new if f.name == f"{f.parent.name}.glb")
    if not names: return 0, ""
    code, text = run("pipx", "run", "tools/site/doubled.py", "--hints", *names)
    if code: return None, "it could not be loaded"
    if text and os.environ.get("GITHUB_STEP_SUMMARY"): open(os.environ["GITHUB_STEP_SUMMARY"], "a").write(f"\n### Surfaces on the same spot\n\n{text}\n")
    return 0, text
def python(since): return pipx(RUFF, "check", "--quiet", "--output-format", "concise", *files("*.py"))
def javascript(since):
    if not shutil.which("node"): return None, "Node.js is missing"
    with ThreadPoolExecutor(4) as p: bad = [t for c, t in p.map(lambda f: run("node", "--check", f), files("*.js", "*.mjs")) if c]
    return int(bool(bad)), "\n".join(bad)
def mcp(since): return run("node", "tools/mcp/test.mjs") if shutil.which("node") else (None, "Node.js is missing")
def workflows(since):
    if since and not git("diff", "--name-only", f"{since}...HEAD", "--", ".github", "tools/ci.py"): return 0, "nothing changed"
    with tempfile.TemporaryDirectory() as d:
        # GitHub's computers have a shellcheck of their own and yours may not: name one version, so that both find the same. SC2068: lists of names are split on purpose
        sh = pathlib.Path(d, "shellcheck"); sh.write_text(f'#!/bin/sh\nexec pipx run --spec {SHELLCHECK} shellcheck "$@"\n'); sh.chmod(0o755)
        found = [pipx(ZIZMOR, "--offline", "--no-progress", "--format", "plain", "--min-severity", "medium", ".github/workflows"), pipx(SHELLCHECK, "--severity", "warning", "--exclude", "SC2068", *files("*.sh", ".githooks/*"))]
        found.append(pipx(ACTIONLINT, "-shellcheck", sh, "-pyflakes=", *files(".github/workflows/*.yml")))
    lost = [t for c, t in found if c is None]; return (None, lost[0]) if lost else (max(c for c, _ in found), "\n".join(t for c, t in found if c))
def main():
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter); p.add_argument("--since", default="origin/main"); p.add_argument("--all", action="store_true"); a = p.parse_args(); since = None if a.all else a.since; start = time.time(); bad = 0
    def timed(f): t = time.time(); return *f(since), time.time() - t
    with ThreadPoolExecutor(4) as pool:
        jobs = [(f.__name__, pool.submit(timed, f)) for f in (assets, surfaces, python, javascript, mcp, workflows)]
        for name, j in jobs:
            code, text, took = j.result(); wrong = code or (code is None and STRICT); bad += bool(wrong); print(f"{'ERROR' if wrong else 'left out' if code is None else 'ok':9}{name}  {took:.1f} s" + (f"  ({text})" if code is None else ""), flush=True)
            if text and (code or name in ("assets", "surfaces")): print("\n".join("    " + l for l in text.splitlines()))
    print(f"{'Fix the errors first' if bad else 'All good'}, {time.time() - start:.0f} s"); return 1 if bad else 0
if __name__ == "__main__": sys.exit(main())
