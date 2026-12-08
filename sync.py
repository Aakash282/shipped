#!/usr/bin/env python3
"""Maintainer helper: rebuild demo.html from the sample data. Run after changing template.html or sample-data.json."""
import os, subprocess, sys
here = os.path.dirname(os.path.abspath(__file__))
subprocess.run([sys.executable, os.path.join(here, "build.py"), os.path.join(here, "sample-data.json"), os.path.join(here, "demo.html")], check=True)
