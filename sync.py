#!/usr/bin/env python3
"""Maintainer helper: rebuild demo.html from the sample and gist/shipped.md from HOW_TO_USE.md + PROMPT.md.
Run after changing the template, sample data, or prompt:  python3 sync.py"""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(here, "build.py"), os.path.join(here, "sample-data.json"), os.path.join(here, "demo.html")], check=True)
how = open(os.path.join(here, "HOW_TO_USE.md"), encoding="utf-8").read().rstrip()
prompt = open(os.path.join(here, "PROMPT.md"), encoding="utf-8").read().rstrip()
os.makedirs(os.path.join(here, "gist"), exist_ok=True)
out = f"{how}\n\n## The prompt\n\nHover the box and click the copy icon in its top-right corner, or select all of it.\n\n````text\n{prompt}\n````\n"
open(os.path.join(here, "gist", "shipped.md"), "w", encoding="utf-8").write(out)
print("Wrote demo.html and gist/shipped.md")
