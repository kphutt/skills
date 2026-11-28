"""Check a repo's three backlog files. Exit 0 clean, 1 on a finding, 2 if a file is missing."""

import re
import sys
from pathlib import Path

project, prefix = sys.argv[1], sys.argv[2]
root = Path(sys.argv[3]) if len(sys.argv) > 3 else Path(".")
files = {k: root / f"{project}-{k}.md" for k in ("backlog", "archive", "notes")}
missing = [str(p) for p in files.values() if not p.is_file()]
if missing:
    print("missing:", ", ".join(missing))
    sys.exit(2)

backlog = files["backlog"].read_text(encoding="utf-8")
archive = files["archive"].read_text(encoding="utf-8")
row_id = re.compile(rf"^\|\s*(?:<a id=\"[^\"]*\"></a>)?({prefix}-(\d+))\s*\|", re.M)
problems = []

ids = [m.group(1) for text in (backlog, archive) for m in row_id.finditer(text)]
dupes = sorted({i for i in ids if ids.count(i) > 1})
if dupes:
    problems.append(f"an ID is used twice: {dupes}")

next_id = re.search(rf"^Next ID: {prefix}-(\d+)\s*$", backlog, re.M)
if not next_id:
    problems.append("no 'Next ID' line")
else:
    highest = max((int(i.split("-")[1]) for i in ids), default=0)
    if int(next_id.group(1)) <= highest:
        problems.append(f"Next ID {next_id.group(1)} is not above the highest ID {highest}")

# Every open table has the same header row (Blocked adds Since at the end).
headers = re.findall(r"^## (.+)\n\n(?:(?!## ).*\n)*?(\|.*\|)\n\|[-| ]+\|", backlog, re.M)
if len(headers) < 4:
    problems.append(f"found {len(headers)} open tables, expected at least 4")
base = None
for section, header in headers:
    cols = [c.strip() for c in header.strip("|").split("|")]
    if section.strip() == "Blocked":
        cols = cols[:-1] if cols[-1] == "Since" else cols + ["<no Since>"]
    if base is None:
        base = cols
    elif cols != base:
        problems.append(f"section '{section}' has columns {cols}, expected {base}")

for m in re.finditer(r'<a id="([^"]+)"></a>([A-Z]+-\d+)', archive):
    if m.group(1) != m.group(2).lower():
        problems.append(f"archive anchor {m.group(1)} does not match {m.group(2)}")

for p in problems:
    print(p)
print("clean" if not problems else f"{len(problems)} finding(s)")
sys.exit(1 if problems else 0)
