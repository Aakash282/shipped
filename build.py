#!/usr/bin/env python3
"""Shipped: put data.json into template.html and write one self-contained HTML file.
Standard library only. Usage:  python3 build.py data.json "Shipped.html"
"""
import json, os, re, sys, urllib.request

RAW = "https://raw.githubusercontent.com/Aakash282/shipped/main/template.html"
TAG = re.compile(r'(<script id="shipped-data" type="application/json">)(.*?)(</script>)', re.S)

def main():
    if len(sys.argv) < 2:
        sys.exit(__doc__)
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    out = sys.argv[2] if len(sys.argv) > 2 else "Shipped.html"
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")
    tpl = open(local, encoding="utf-8").read() if os.path.exists(local) else urllib.request.urlopen(RAW).read().decode("utf-8")
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    html, n = TAG.subn(lambda m: m.group(1) + "\n" + blob + "\n" + m.group(3), tpl, count=1)
    if n != 1:
        sys.exit("Template is missing the shipped-data block.")
    open(out, "w", encoding="utf-8").write(html)
    print(f"Wrote {out} ({len(html) // 1024} KB)")

if __name__ == "__main__":
    main()
