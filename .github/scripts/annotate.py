"""Liest Swift-/Xcode-Logs und gibt Compiler-Fehler als GitHub-Annotations aus."""
import os
import re
import sys

PATTERN = re.compile(r"^(?P<file>/[^:\n]+\.swift):(?P<line>\d+):(?:(?P<col>\d+):)? (?P<kind>error|warning): (?P<msg>.+)$")
FAILED_TEST = re.compile(r"^(?P<file>/[^:\n]+\.swift):(?P<line>\d+): error: (?P<msg>.+ failed.*)$")
root = os.environ.get("GITHUB_WORKSPACE", os.getcwd()).rstrip("/") + "/"

seen = set()
errors = 0
for path in sys.argv[1:]:
    if not os.path.exists(path):
        continue
    with open(path, encoding="utf-8", errors="replace") as log:
        for raw in log:
            m = PATTERN.match(raw.strip()) or FAILED_TEST.match(raw.strip())
            if not m:
                continue
            kind = m.groupdict().get("kind") or "error"
            if kind == "warning":
                continue
            file = m["file"].replace(root, "")
            key = (file, m["line"], m["msg"])
            if key in seen:
                continue
            seen.add(key)
            errors += 1
            msg = m["msg"].replace("%", "%25").replace("\n", "%0A")
            print(f"::error file={file},line={m['line']},title={os.path.basename(path)}::{msg}")

print(f"{errors} Fehler gefunden")
