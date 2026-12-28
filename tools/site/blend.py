"""Looks into .blend files without opening them in Blender: a file for the pack holds shapes, materials, and pictures, but nothing that can run or that reaches outside.
    python3 tools/site/blend.py file.blend ...
Needs only Python, and for files packed with zstd Python 3.14 or the program zstd."""
import gzip, io, re, shutil, struct, subprocess, sys
LIMIT = 2_000_000_000  # bytes after unpacking; more than that is not a model for this pack
FORBIDDEN = {"ChannelDriver": "a driver, which can run Python", "NodeShaderScript": "a script node"}
def unpacked(path):
    """The content of the file, unpacked, and never more than LIMIT."""
    with open(path, "rb") as f: head = f.read(4)
    if head[:2] == b"\x1f\x8b":
        with gzip.open(path) as f: data = f.read(LIMIT + 1)
    elif head == b"\x28\xb5\x2f\xfd":
        try:
            from compression import zstd
            with zstd.open(path) as f: data = f.read(LIMIT + 1)
        except ImportError:
            if not shutil.which("zstd"): raise ValueError("it is packed with zstd; install zstd or Python 3.14 to look into it") from None
            with subprocess.Popen(["zstd", "-dcq", "--", str(path)], stdout=subprocess.PIPE, stderr=subprocess.DEVNULL) as p: data = p.stdout.read(LIMIT + 1); p.kill() if len(data) > LIMIT else p.wait()
            if len(data) <= LIMIT and p.returncode: raise ValueError("it is damaged") from None
    else:
        with open(path, "rb") as f: data = f.read(LIMIT + 1)
    if len(data) > LIMIT: raise ValueError("it is far too large after unpacking")
    return data
def blocks(d):
    """(code, number of its structure, where it begins, length) of every block, and the sign for the byte order."""
    new, old = re.match(rb"BLENDER(\d\d)-(\d\d)v(\d{4})", d), re.match(rb"BLENDER([_-])([vV])\d{3}", d)
    if new: at, e, form = int(new[1]), "<", "4siQqq"
    elif old: at, e, form = 12, "<" if old[2] == b"v" else ">", "4siQii" if old[1] == b"-" else "4siIii"
    else: raise ValueError("it is not a Blender file")
    size, out = struct.calcsize(e + form), []
    while True:
        if at + size > len(d): raise ValueError("it is cut off")
        code, a, _, b, c = struct.unpack_from(e + form, d, at); kind, length = (a, b) if new else (b, a); at += size
        if length < 0 or at + length > len(d): raise ValueError("it is damaged")
        out.append((code.rstrip(b"\0").decode("latin1"), kind, at, length)); at += length
        if code == b"ENDB": return out, e
def structures(d, e):
    """The names of the structures, from the description of itself that every Blender file carries."""
    f = io.BytesIO(d); word = lambda: struct.unpack(e + "i", f.read(4))[0]
    def begin(tag):
        f.seek(-f.tell() % 4, 1)
        if f.read(4) != tag: raise ValueError("its description is damaged")
    def names():
        n, out, text = word(), [], f.getbuffer(); at = f.tell()
        for _ in range(n): end = d.index(b"\0", at); out.append(bytes(text[at:end]).decode("latin1")); at = end + 1
        f.seek(at); return out
    begin(b"SDNA"); begin(b"NAME"); names(); begin(b"TYPE"); types = names(); begin(b"TLEN"); f.seek(2 * len(types), 1); begin(b"STRC"); out = []
    for _ in range(word()): t, n = struct.unpack(e + "hh", f.read(4)); f.seek(4 * n, 1); out.append(types[t])
    return out
def look(path):
    """What a file must not have, in words. An empty list is good."""
    try:
        d = unpacked(path); found, e = blocks(d); dna = next((d[at:at + n] for code, _, at, n in found if code == "DNA1"), None)
        if dna is None: raise ValueError("it does not describe itself")
        names = structures(dna, e); used = {names[k] for code, k, _, n in found if n and code not in ("DNA1", "ENDB", "REND", "TEST", "GLOB") and 0 <= k < len(names)}; codes = {code for code, *_ in found}
    except (ValueError, OSError, EOFError, struct.error, IndexError) as x: return [f"cannot be read: {x}"]
    return [f"has {w}" for w in (["a text or script inside"] if "TX" in codes else []) + (["a link to another Blender file"] if codes & {"LI", "ID"} else []) + [t for s, t in FORBIDDEN.items() if s in used]]
if __name__ == "__main__":
    bad = 0
    for p in sys.argv[1:]: r = look(p); bad += bool(r); print(f"{'ERROR' if r else 'ok':6}{p}  {'; '.join(r)}")
    sys.exit(1 if bad else 0)
