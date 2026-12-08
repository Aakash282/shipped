#!/usr/bin/env python3
"""Maintainer helper. Run after any change:  python3 sync.py

Generates, from prompt.src.md and the committed kit files:
  PROMPT.md       standard: fetches the kit from GitHub, pinned to one commit and fingerprinted
  PROMPT-KIT.md   bring-your-own-copy: the user attaches shipped-kit.zip, nothing is fetched
  PROMPT-SOLO.md  no files at all: the agent builds the page from a written design brief
  shipped-kit.zip the four kit files
  demo.html       the template with the sample data

Commit changes to the kit files (template.html, build.py, SCHEMA.md, CODE_PROMPT.md) BEFORE running this,
because the prompts pin to the last commit that touched them.
"""
import hashlib, os, re, subprocess, sys, zipfile
here = os.path.dirname(os.path.abspath(__file__))
os.chdir(here)
KIT = ["template.html", "build.py", "SCHEMA.md", "CODE_PROMPT.md"]

if subprocess.run(["git", "diff", "--quiet", "HEAD", "--"] + KIT).returncode != 0:
    sys.exit("Kit files have uncommitted changes. Commit them first, then run sync.py again.")
sha = subprocess.check_output(["git", "log", "-1", "--format=%H", "--"] + KIT, text=True).strip()
sums = "\n".join(f"{hashlib.sha256(open(f, 'rb').read()).hexdigest()}  {f}" for f in KIT)

src = open("prompt.src.md", encoding="utf-8").read()
# Forks: python3 sync.py --repo yourorg/shipped  (rewrites the repo address in the generated prompts)
if "--repo" in sys.argv:
    slug = sys.argv[sys.argv.index("--repo") + 1]
    owner, name = slug.split("/")
    src = src.replace("Aakash282/shipped", slug).replace("aakash282.github.io/shipped", f"{owner.lower()}.github.io/{name}")
MODES = {"std": {"std", "files"}, "kit": {"kit", "files"}, "solo": {"solo"}}
def render(mode):
    keep = MODES[mode]
    def block(m):
        return m.group(2) if m.group(1) in keep else ""
    out = re.sub(r"\[\[(std|kit|solo|files)\]\]\n?(.*?)\[\[/\1\]\]\n?", block, src, flags=re.S)
    out = out.replace("{{SHA}}", sha).replace("{{SUMS}}", sums)
    out = re.sub(r"\n{3,}", "\n\n", out).strip() + "\n"
    assert "[[" not in out and "{{" not in out, mode
    return out
for mode, name in (("std", "PROMPT.md"), ("kit", "PROMPT-KIT.md"), ("solo", "PROMPT-SOLO.md")):
    open(name, "w", encoding="utf-8").write(render(mode))

with zipfile.ZipFile("shipped-kit.zip", "w", zipfile.ZIP_DEFLATED) as z:   # fixed timestamps: same bytes every run
    for f in KIT:
        info = zipfile.ZipInfo(f, date_time=(2026, 1, 1, 0, 0, 0)); info.compress_type = zipfile.ZIP_DEFLATED; info.external_attr = 0o644 << 16
        z.writestr(info, open(f, "rb").read())

subprocess.run([sys.executable, "build.py", "sample-data.json", "demo.html"], check=True)
print(f"Pinned to {sha[:10]}. Wrote PROMPT.md, PROMPT-KIT.md, PROMPT-SOLO.md, shipped-kit.zip, demo.html")
