# fix_core_imports.py
# Usage: python fix_core_imports.py
# This script will replace lines like:
#   from core.interfaces import TaskInterface
# with:
#   from .interfaces import TaskInterface
# It creates a backup file <original>.bak for every file it modifies.

import re
from pathlib import Path

ROOT = Path("src")
if not ROOT.exists():
    print("Error: 'src' directory not found. Run this script from repo root that contains 'src/'.")
    raise SystemExit(1)

# pattern: starts with optional whitespace, then "from core.<module> import <stuff>"
pattern = re.compile(r"^(\s*)from\s+core\.(\w+)\s+import\s+(.+)$")

files = list(ROOT.rglob("*.py"))
modified = []

for f in files:
    text = f.read_text(encoding="utf-8")
    lines = text.splitlines()
    new_lines = []
    changed = False

    for line in lines:
        m = pattern.match(line)
        if m:
            indent, module, names = m.groups()
            new_line = f"{indent}from .{module} import {names}"
            if new_line != line:
                print(f"[REPLACE] {f}:")
                print(f"  - {line.strip()}")
                print(f"  + {new_line.strip()}")
                changed = True
                new_lines.append(new_line)
                continue
        new_lines.append(line)

    if changed:
        bak = f.with_suffix(f.suffix + ".bak")
        if not bak.exists():
            bak.write_text(text, encoding="utf-8")
        f.write_text("\n".join(new_lines) + "\n", encoding="utf-8")
        modified.append(str(f))

print("\nDone. Files modified:", len(modified))
for m in modified:
    print(" -", m)

if not modified:
    print("No occurrences of 'from core.<module> import ...' found under src/")
