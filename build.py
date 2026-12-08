#!/usr/bin/env python3
"""Shipped: put data.json into template.html, check it, and write one self-contained HTML file.
Standard library only.

  python3 build.py data.json "Shipped.html"        # check + build (fix any WARN lines, then rebuild)
  python3 build.py --extract Shipped.html data.json  # pull the data back out of a built page
"""
import base64, json, os, re, struct, sys, urllib.request

RAW = "https://raw.githubusercontent.com/Aakash282/shipped/main/template.html"
TAG = re.compile(r'(<script id="shipped-data" type="application/json">)(.*?)(</script>)', re.S)
HEX = re.compile(r"^#[0-9a-fA-F]{6}$")
SENSITIVE = re.compile(
    r"\b(salar(y|ies)|compensation|payroll|bonus(es)?|equity grant|stock options?|layoffs?|laid off|terminat(ed|ion)|fired|"
    r"performance review|perf review|\bpip\b|promotion case|interview(s|ed|ing)?|candidates?|offer letter|recruit(ing|er|ment)|hiring|"
    r"lawsuit|litigation|legal hold|subpoena|\bnda\b|confidential|privileged|classified|"
    r"valuation|fundrais(e|ing)|series [a-f]\b|term sheet|cap table|acquisition|m&a|board deck|board meeting|revenue|\barr\b|bookings|"
    r"diagnos(is|ed)|medical|sick leave|maternity|paternity|therapy|"
    r"password|api key|secret key|access token|vulnerabilit(y|ies)|breach)\b", re.I)


def walk(node, path=""):
    if isinstance(node, dict):
        for k, v in node.items():
            yield from walk(v, f"{path}.{k}" if path else k)
    elif isinstance(node, list):
        for i, v in enumerate(node):
            yield from walk(v, f"{path}[{i}]")
    elif isinstance(node, str):
        yield path, node


def privacy(d):
    """CHECK lines: words that often signal HR, finance, legal, health or security content. A human-style second look."""
    out = []
    for path, text in walk(d):
        if path.endswith("source") or path.startswith("brand.") or path.endswith("criterion"):
            continue
        if path.endswith("url") or path.endswith(".logo"):
            if path.endswith("url") and text and not re.match(r"https?://", text):
                out.append(f"WARN {path} is not an http(s) link; it will not be shown")
            continue
        m = SENSITIVE.search(text)
        if m:
            out.append(f"CHECK '{m.group(0)}' appears in {path}: remove or reword it unless it is clearly harmless")
    return out


def lum(h):
    c = [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]
    c = [v / 12.92 if v <= 0.03928 else ((v + 0.055) / 1.055) ** 2.4 for v in c]
    return 0.2126 * c[0] + 0.7152 * c[1] + 0.0722 * c[2]


def contrast(a, b):
    x, y = sorted((lum(a), lum(b)), reverse=True)
    return (x + 0.05) / (y + 0.05)


def embed_logo(d, base):
    """Turn brand.logo (local path or https URL) into a data: URI so the page works offline.
    Drops it (page then shows the company name) if it can't be fetched or has no transparent background."""
    b = d.get("brand") or {}
    src = b.get("logo")
    if not src or str(src).startswith("data:"):
        return []
    try:
        if re.match(r"https?://", src):
            req = urllib.request.Request(src, headers={"User-Agent": "Mozilla/5.0"})
            with urllib.request.urlopen(req, timeout=10) as r:
                raw, ctype = r.read(400_001), r.headers.get_content_type()
        else:
            path = src if os.path.isabs(src) else os.path.join(base, src)
            raw = open(path, "rb").read()
            ctype = {".svg": "image/svg+xml", ".png": "image/png", ".webp": "image/webp"}.get(os.path.splitext(path)[1].lower(), "")
    except Exception as e:
        b.pop("logo", None)
        return [f"logo could not be loaded ({e.__class__.__name__}); showing the company name instead"]
    if raw.lstrip()[:5] in (b"<svg ", b"<?xml") or b"<svg" in raw[:400]:
        ctype = "image/svg+xml"
    if len(raw) > 400_000:
        b.pop("logo", None)
        return ["logo is over 400 KB; use a smaller SVG or PNG (showing the company name instead)"]
    if ctype == "image/png":
        has_alpha = raw[25:26] in (b"\x04", b"\x06") or b"tRNS" in raw[:4096]
        if not has_alpha:
            b.pop("logo", None)
            return ["logo PNG has no transparent background; showing the company name instead"]
    elif ctype not in ("image/svg+xml", "image/webp"):
        b.pop("logo", None)
        return [f"logo type '{ctype or 'unknown'}' can't be transparent (use SVG or PNG); showing the company name instead"]
    b["logo"] = f"data:{ctype};base64," + base64.b64encode(raw).decode()
    return []


def check(d):
    w = []
    if not isinstance(d.get("meta"), dict):
        w.append("meta is missing")
    elif not (d["meta"].get("fullName") or "").strip():
        w.append("meta.fullName is missing; the page must show whose it is")
    b = d.get("brand") or {}
    cols = {k: b[k] for k in ("primary", "accent", "accent2", "dark", "light") if k in b}
    for k, v in cols.items():
        if not HEX.match(str(v)):
            w.append(f"brand.{k} '{v}' is not a #RRGGBB hex color")
    cols = {k: v for k, v in cols.items() if HEX.match(str(v))}
    if "dark" in cols and lum(cols["dark"]) > 0.05:
        w.append("brand.dark is not dark enough; use a near-black brand color")
    if "light" in cols and lum(cols["light"]) < 0.7:
        w.append("brand.light is not light enough; use a near-white brand color")
    for a, c in (("primary", "accent"), ("primary", "accent2"), ("accent", "accent2")):
        if a in cols and c in cols and contrast(cols[a], cols[c]) < 1.25:
            w.append(f"brand.{a} and brand.{c} are nearly the same color; pick a more distinct {c}")
    for k in ("primary", "accent", "accent2"):
        if k in cols and max(contrast(cols[k], "#FFFFFF"), contrast(cols[k], cols.get("dark", "#0E0A24"))) < 4.5:
            w.append(f"brand.{k} is mid-tone; the page will darken/lighten it for readability (OK, but check it still looks on-brand)")
    for i, it in enumerate((d.get("numbers") or {}).get("items", [])):
        if not isinstance(it.get("value"), (int, float)):
            w.append(f"numbers.items[{i}].value must be a number")
        lab = str(it.get("label", "")).lower()
        if isinstance(it.get("value"), float) and 0 < it["value"] < 1:
            w.append(f"numbers.items[{i}] value {it['value']} looks like a fraction; use a whole-number percentage with suffix '%'")
        if re.search(r"\bof (your|the)\b|percent|share|\brate\b", lab) and not it.get("suffix"):
            w.append(f"numbers.items[{i}] '{it.get('label')}' looks like a percentage but has no suffix '%'")
        if re.search(r"\bhours?\b", lab) is None and re.search(r"\b(spend|spent|cost)\b", lab) and not it.get("prefix"):
            w.append(f"numbers.items[{i}] '{it.get('label')}' looks like money but has no prefix")
    wk = d.get("weekly") or {}
    n = len(wk.get("labels", []))
    for k, v in wk.items():
        if k != "labels" and isinstance(v, list) and n and len(v) != n:
            w.append(f"weekly.{k} has {len(v)} values but weekly.labels has {n}")
    for k, key in (("busiestWeek", "busy"), ("productiveWeek", "productive")):
        o = d.get(k)
        if o and wk.get(key) and not (0 <= o.get("index", -1) < len(wk[key])):
            w.append(f"{k}.index is outside weekly.{key}")
    for i, m in enumerate((d.get("greatestHits") or {}).get("items", [])):
        if len(str(m.get("excerpt", "")).split()) > 25:
            w.append(f"greatestHits.items[{i}].excerpt is over 25 words; trim it")
    hm = (d.get("rhythm") or {}).get("heatmap")
    if hm and (len(hm) != 7 or any(len(r) != 24 for r in hm)):
        w.append("rhythm.heatmap must be 7 rows (Mon to Sun) of 24 numbers")
    text = json.dumps(d, ensure_ascii=False)
    if "—" in text:
        w.append("an em dash appears in the copy; rewrite with commas or colons")
    return w


def main(a):
    if len(a) >= 2 and a[0] == "--extract":
        html = open(a[1], encoding="utf-8").read()
        m = TAG.search(html)
        if not m:
            sys.exit("No Shipped data found in that file.")
        data = json.loads(m.group(2).replace("<\\/", "</"))
        out = a[2] if len(a) > 2 else "data.json"
        json.dump(data, open(out, "w", encoding="utf-8"), ensure_ascii=False, indent=1)
        print(f"Wrote {out}")
        return
    if not a:
        sys.exit(__doc__)
    data = json.load(open(a[0], encoding="utf-8"))
    out = a[1] if len(a) > 1 else "Shipped.html"
    for line in embed_logo(data, os.path.dirname(os.path.abspath(a[0]))) + check(data):
        print("WARN", line)
    for line in privacy(data):
        print(line)
    local = os.path.join(os.path.dirname(os.path.abspath(__file__)), "template.html")
    tpl = open(local, encoding="utf-8").read() if os.path.exists(local) else urllib.request.urlopen(RAW).read().decode("utf-8")
    blob = json.dumps(data, ensure_ascii=False, indent=1).replace("</", "<\\/")
    html, n = TAG.subn(lambda m: m.group(1) + "\n" + blob + "\n" + m.group(3), tpl, count=1)
    if n != 1:
        sys.exit("Template is missing the shipped-data block.")
    open(out, "w", encoding="utf-8").write(html)
    print(f"Wrote {out} ({len(html) // 1024} KB)")


if __name__ == "__main__":
    main(sys.argv[1:])
