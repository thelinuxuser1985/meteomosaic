#!/usr/bin/env python3
"""Builds dist/meteomosaic-<version>.plasmoid for the KDE store or for installing with
kpackagetool6 -t Plasma/Applet -i FILE. Run: python3 -I tools/build_package.py"""
import hashlib
import json
import os
import re
import subprocess
import sys
import zipfile

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
PKG = os.path.join(ROOT, "plasmoid")

with open(os.path.join(PKG, "metadata.json"), encoding="utf-8") as f:
    version = json.load(f)["KPlugin"]["Version"]
with open(os.path.join(PKG, "contents/code/meteomosaic/__init__.py"), encoding="utf-8") as f:
    code = re.search(r'__version__ = "([^"]+)"', f.read()).group(1)
if code != version:
    sys.exit("versions differ: metadata.json %s, __init__.py %s" % (version, code))
if subprocess.call([sys.executable, "-I", os.path.join(ROOT, "tools/build_langs.py"), "--check"]):
    sys.exit(1)
if subprocess.call([sys.executable, "-I", os.path.join(ROOT, "tools/check_sources.py")]):
    sys.exit(1)

out = os.path.join(ROOT, "dist", "meteomosaic-%s.plasmoid" % version)
os.makedirs(os.path.dirname(out), exist_ok=True)
files = [os.path.join(d, n) for d, dirs, names in os.walk(PKG) if "__pycache__" not in d for n in names]
with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
    for p in sorted(files):
        z.write(p, os.path.relpath(p, PKG))
    z.write(os.path.join(ROOT, "LICENSE"), "LICENSE")
# Copy it over latest.json in the project root only after the package is in the GitHub release v<version>.
with open(out, "rb") as f:
    sha = hashlib.sha256(f.read()).hexdigest()
with open(os.path.join(ROOT, "dist", "latest.json"), "w", encoding="utf-8") as f:
    f.write(json.dumps({"version": version, "sha256": sha}) + "\n")
print("%s: %d files, %d KB" % (os.path.relpath(out, ROOT), len(files) + 1, os.path.getsize(out) // 1024))
