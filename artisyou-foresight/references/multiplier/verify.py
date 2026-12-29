"""Offline consistency check. Run with Python 3. No dependencies."""
from pathlib import Path
import hashlib
import re

base = Path(__file__).resolve().parent
text = (base / "README.md").read_text(encoding="utf-8")
def require(ok, label):
    if not ok:
        raise ValueError(label)

for name in ("matrix.png", "indices.png"):
    digest = hashlib.sha256((base / name).read_bytes()).hexdigest()
    require(f"{name} · `{digest}`" in text, name)
rows = [[v.strip() for v in x.strip("|").split("|")]
        for x in text.splitlines() if re.match(r"^\| \d+ ", x)]
require(len(rows) == 20, "row count")
matrix = []
for i, row in enumerate(rows[:10]):
    require(len(row) == 11 and int(row[0]) == i + 1, "row ID")
    require(row[i + 1] == "—" and row.count("—") == 1, "diagonal")
    matrix.append([0 if x == "—" else int(x) for x in row[1:]])
    require(all(1 <= v <= 5 for j,v in enumerate(matrix[i]) if j != i), "scale")
require(sorted(int(r[0]) for r in rows[10:]) == list(range(1,11)), "index IDs")
for row in rows[10:]:
    i = int(row[0]) - 1
    require(sum(matrix[i]) == int(row[3]), "outgoing " + row[0])
    require(sum(r[i] for r in matrix) == int(row[4]), "incoming " + row[0])
require(sum(map(sum, matrix)) == 318, "total")
print("2 source files verified, 90 directed links, 20 indices, totals 318/318")

sector = [[int(v) for v in line.strip("|").split("|")]
          for line in (base / "sectors.md").read_text().splitlines()
          if re.match(r"^\| \d+ ", line)]
require(len(sector)==10, "sector rows")
for i, row in enumerate(sector):
    require(len(row)==10 and row[0]==i+1 and all(1<=n<=5 for n in row[1:9]), "sector scale")
    require(sum(row[1:9])==row[-1]==[38,27,32,34,28,30,36,27,32,28][i], "sector row total")
totals=[sum(row[j] for row in sector) for j in range(1,9)]
require(totals==[41,37,43,42,37,46,31,35] and sum(totals)==312, "sector totals")
require("| Σ | " + " | ".join(map(str,totals+[312])) + " |" in (base/"sectors.md").read_text(), "printed totals")
print("80 sector scores, 18 indices, totals 312/312")
