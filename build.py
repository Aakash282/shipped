#!/usr/bin/env python3
"""Inject Work Wrapped data into the HTML template. Standard library only.

Usage:
  python3 build.py data.json                      # writes work-wrapped.html next to data.json
  python3 build.py data.json out.html             # custom output path
  python3 build.py data.json out.html --template template.html
  python3 build.py data.json --link https://<user>.github.io/work-wrapped/template.html
      # prints a shareable-to-yourself URL with the data compressed into the #fragment
      # (the fragment never reaches the server; anyone with the URL can see the data)
"""
import base64, json, os, re, sys, zlib, urllib.request

DEFAULT_TEMPLATE = "https://raw.githubusercontent.com/Aakash282/work-wrapped/main/template.html"
PATTERN = re.compile(r'(<script id="wrapped-data" type="application/json">)(.*?)(</script>)', re.S)


def load_template(src):
    if os.path.exists(src):
        return open(src, encoding="utf-8").read()
    with urllib.request.urlopen(src) as r:
        return r.read().decode("utf-8")


def main(argv):
    args, opts, i = [], {}, 0
    while i < len(argv):
        if argv[i].startswith("--"):
            opts[argv[i]] = argv[i + 1] if i + 1 < len(argv) else ""
            i += 2
        else:
            args.append(argv[i])
            i += 1
    if not args:
        sys.exit(__doc__)
    data_path = args[0]
    data = json.load(open(data_path, encoding="utf-8"))
    if "--link" in opts:
        raw = json.dumps(data, separators=(",", ":"), ensure_ascii=False).encode()
        c = zlib.compressobj(9, zlib.DEFLATED, -15)
        payload = base64.urlsafe_b64encode(c.compress(raw) + c.flush()).decode().rstrip("=")
        print(f"{opts['--link']}#d={payload}")
        return
    out = args[1] if len(args) > 1 else os.path.join(os.path.dirname(os.path.abspath(data_path)), "work-wrapped.html")
    here = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")
    tpl = load_template(opts.get("--template") or (here if os.path.exists(here) else DEFAULT_TEMPLATE))
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    html, n = PATTERN.subn(lambda m: m.group(1) + "\n" + blob + "\n" + m.group(3), tpl, count=1)
    if n != 1:
        sys.exit("Could not find the wrapped-data script tag in the template.")
    open(out, "w", encoding="utf-8").write(html)
    print(f"Wrote {out} ({len(html)//1024} KB)")


if __name__ == "__main__":
    main(sys.argv[1:])
