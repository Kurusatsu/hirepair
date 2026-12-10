#!/usr/bin/env python3
"""Check that this machine and folder are ready for Hirepair. Stdlib only, reads only.

Usage: python3 scripts/doctor.py [--root .] [--json]

Statuses: ok, missing (fix it before the first run), manual (cannot be checked from here).
Exit code 1 when anything is missing.
"""
import argparse
import json
import os
import re
import shutil
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from build_cv_pdf import find_chrome  # noqa: E402

# From the native messaging host file Claude Code registers (com.anthropic.claude_browser_extension.json).
EXTENSION_ID = "fcoeoabgfenejglbffodgkkbkcdhcgfn"
CHROME_DIRS = ("~/Library/Application Support/Google/Chrome", "~/.config/google-chrome",
               "~/AppData/Local/Google/Chrome/User Data")


def extension_found(dirs=CHROME_DIRS):
    profiles = ["Default"] + [f"Profile {i}" for i in range(1, 21)]
    return any(os.path.isdir(os.path.join(os.path.expanduser(d), p, "Extensions", EXTENSION_ID))
               for d in dirs for p in profiles)


def read(path):
    try:
        with open(path, encoding="utf-8") as fh:
            return fh.read()
    except (OSError, UnicodeDecodeError):
        return ""


def checks(root=".", which=shutil.which, chrome=find_chrome, extension=extension_found, version=sys.version_info):
    def item(key, name, ok, fix, otherwise="missing"):
        return {"id": key, "name": name, "status": "ok" if ok else otherwise, "fix": "" if ok else fix}

    approved = re.search(r"^\s*approved:\s*true\b", read(os.path.join(root, "profile.local.yml")), re.M)
    return [
        item("python", "Python 3.8+", tuple(version[:2]) >= (3, 8), "Install a newer Python 3."),
        item("claude", "Claude Code", bool(which("claude")), "Install it: https://claude.com/claude-code"),
        item("chrome", "Google Chrome", bool(chrome()), "Install Google Chrome, or set CHROME to its path."),
        item("extension", "Claude in Chrome extension", extension(),
             "Not found in the usual Chrome profiles. Check that it is installed and you are signed in to LinkedIn.", "manual"),
        item("gmail", "Gmail connector", False,
             "In Claude, connect Gmail (read and create draft; sending is not needed).", "manual"),
        item("cv", "Your CV (cv.local.md)", bool(read(os.path.join(root, "cv.local.md")).strip()),
             "Run /start-job-agent and give it your CV."),
        item("roles", "Approved roles", bool(approved), "Run /start-job-agent and approve the proposed roles."),
    ]


def main(argv=None):
    ap = argparse.ArgumentParser()
    ap.add_argument("--root", default=".")
    ap.add_argument("--json", action="store_true")
    a = ap.parse_args(argv)
    result = checks(a.root)
    if a.json:
        print(json.dumps(result, indent=1))
    else:
        mark = {"ok": "[ok]     ", "missing": "[MISSING]", "manual": "[check]  "}
        for c in result:
            print(f"{mark[c['status']]} {c['name']}" + (f": {c['fix']}" if c["fix"] else ""))
    return 1 if any(c["status"] == "missing" for c in result) else 0


if __name__ == "__main__":
    sys.exit(main())
