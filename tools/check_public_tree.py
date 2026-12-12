#!/usr/bin/env python3
"""Safety gate for the staged public source tree; checks tracked blobs, not private files."""
import re
import subprocess
import sys
from pathlib import PurePosixPath

def git(*args):
    return subprocess.check_output(["git", *args])

paths = git("ls-files", "--cached", "-z").split(b"\0")
deny_name = re.compile(r"\.(gba|gbc?|nds|srm|sav|ss[0-9]|state[^.]*|apk|aab|so|dll|exe|jar|dex|p12|pem|key|jks|keystore|png|jpe?g|webp|gif|bmp|zip|7z|gz|tar|bin|elf)$", re.I)
deny_dir = {".local", "out", "build", "dist", "generated", "assets-generated", "work", "__pycache__", "node_modules"}
deny_content = [
    rb"-----BEGIN (?:OPENSSH |RSA |EC |DSA |ENCRYPTED )?PRIVATE KEY-----",
    rb"gh[pousr]_[A-Za-z0-9]{25,}",
    rb"github_pat_[A-Za-z0-9_]{25,}",
    rb"[A-Z]:[\\/]Users[\\/][A-Za-z0-9_. -]+[\\/]",
    rb"(?:10\.0\.\d+\.\d+|192\.168\.\d+\.\d+)",
]
fail = []
for encoded in filter(None, paths):
    name = encoded.decode("utf-8", "strict")
    p = PurePosixPath(name)
    if deny_name.search(name) or any(part.lower() in deny_dir for part in p.parts) or p.name.startswith(".env"):
        fail.append(f"{name}: local artifact")
        continue
    content = git("show", ":" + name)
    if b"\0" in content or len(content) > 1_000_000:
        fail.append(f"{name}: binary or unexpected large file")
    if not name.endswith("check_public_tree.py") and any(re.search(pattern, content) for pattern in deny_content):
        fail.append(f"{name}: private-looking content")
if fail:
    sys.exit("\n".join(fail))
print("Public source tree checks passed")
