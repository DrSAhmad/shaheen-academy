"""Site maintenance for Shaheen Academy (GitHub Pages, no build step).

Tasks:
  split-app  Split app.js into js/*.js at its banner comments. Each chunk
             is a self-contained IIFE, so loading the files as classic
             scripts in the original order preserves behaviour exactly.
             index.html (and any page loading app.js) is updated, and
             app.js becomes a short pointer so old links still explain.
  split-css  Split styles.css into css/*.css at section comments;
             styles.css stays as the entry point using @import, so every
             page that links styles.css keeps working unchanged.
  check      node --check every JS file and verify local references.

Run via Actions > Maintain site, or locally: python3 tools/maintain.py check
"""
import re, shutil, subprocess, sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
CACHE_VERSION = "2026-12-27.1"

def read(p): return (ROOT / p).read_text(encoding="utf-8")
def write(p, s):
    f = ROOT / p; f.parent.mkdir(parents=True, exist_ok=True)
    f.write_text(s, encoding="utf-8"); print("wrote", p, len(s))

def version_sw(extra, remove=()):
    sw = read("sw.js")
    sw = re.sub(r"var CACHE_VERSION = '[^']*';[^\n]*\n", "", sw)
    sw = re.sub(r"var CACHE = '[^']*';",
                f"var CACHE_VERSION = '{CACHE_VERSION}'; // bump on every release\nvar CACHE = 'shaheen-' + CACHE_VERSION;", sw, count=1)
    for item in remove:
        sw = sw.replace(f"'{item}',\n", "")
    for item in extra:
        if (ROOT / item[2:]).exists() and f"'{item}'" not in sw:
            sw = sw.replace("var PRECACHE = [", f"var PRECACHE = [\n'{item}',", 1)
    write("sw.js", sw)

NAMES = [("dynamic", "js/features.js"), ("mock", "js/mock-test.js"),
         ("blog", "js/pages.js"), ("engine", "js/engine.js")]

def split_app():
    src = read("app.js")
    if "Split into js/" in src:
        print("app.js already split"); return
    starts = [m.start() for m in re.finditer(r"(?m)^/\* =+", src)]
    if len(starts) < 2: raise SystemExit("banner comments not found; refusing to guess")
    starts.append(len(src))
    files = []
    for i in range(len(starts) - 1):
        chunk = src[starts[i]:starts[i + 1]].strip() + "\n"
        head = chunk[:600].lower()
        name = next((n for k, n in NAMES if k in head and n not in files), f"js/part-{i + 1}.js")
        files.append(name); write(name, chunk)
    tags = "\n".join(f'<script src="{f}"></script>' for f in files)
    for page in ROOT.glob("*.html"):
        text = page.read_text(encoding="utf-8")
        new = re.sub(r'<script src="app\.js"></script>', tags, text)
        if new != text: write(page.name, new)
    write("app.js", "/* Split into js/ modules by tools/maintain.py, loaded by index.html\n"
          "   in this order: " + ", ".join(files) + ". Edit those files. */\n")
    version_sw(["./" + f for f in files], remove=["./app.js"])

def split_css():
    src = read("styles.css")
    if src.lstrip().startswith("@import"):
        print("styles.css already split"); return
    starts = [m.start() for m in re.finditer(r"(?m)^/\* [^\n]*={3,}", src)]
    if len(starts) < 2:
        starts = [m.start() for m in re.finditer(r"(?m)^/\* -{3,}", src)]
    if len(starts) < 2: raise SystemExit("section comments not found; refusing to guess")
    if starts[0] > 0: starts.insert(0, 0)
    starts.append(len(src))
    files, buf, n = [], "", 0
    for i in range(len(starts) - 1):
        buf += src[starts[i]:starts[i + 1]]
        if len(buf) >= 6000 or i == len(starts) - 2:
            n += 1; name = f"css/part-{n}.css"; files.append(name)
            write(name, buf); buf = ""
    write("styles.css", "/* Entry point: parts load in original order (cascade preserved).\n"
          "   Split by tools/maintain.py; edit css/part-*.css. */\n"
          + "\n".join(f'@import url("{f}");' for f in files) + "\n")
    version_sw(["./" + f for f in files])

def check():
    problems = []
    node = shutil.which("node")
    for f in sorted(ROOT.rglob("*.js")):
        if ".git" in f.parts: continue
        print(f"{f.stat().st_size:>8}  {f.relative_to(ROOT)}")
        if node:
            r = subprocess.run([node, "--check", str(f)], capture_output=True, text=True)
            if r.returncode: problems.append(f"{f.relative_to(ROOT)}: {r.stderr.strip()[:300]}")
    for page in sorted(ROOT.glob("*.html")):
        for ref in re.findall(r'(?:src|href)="([^"#]+)"', page.read_text(encoding="utf-8")):
            if re.match(r"(https?:|mailto:|data:|javascript:)", ref): continue
            if not (ROOT / ref.split("?")[0].split("#")[0]).exists():
                problems.append(f"{page.name} -> {ref} not found")
    if "CACHE_VERSION" not in read("sw.js"):
        problems.append("sw.js cache is not versioned")
    if problems: raise SystemExit("CHECK FAILED:\n" + "\n".join(problems))
    print("check OK")

if __name__ == "__main__":
    task = sys.argv[1] if len(sys.argv) > 1 else "check"
    {"split-app": split_app, "split-css": split_css, "check": check}[task]()
    if task != "check": check()
