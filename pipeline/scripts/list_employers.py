"""List employers in the cached JobTech months, to build/check institutions_se.csv.

  python scripts/list_employers.py              # prefix, orgnrs, count
  python scripts/list_employers.py --unlinked   # share and top unlinked employers
"""
import json
import sys
from collections import Counter, defaultdict
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from radar.institutions import InstitutionIndex  # noqa: E402

CACHE = ROOT / ".cache" / "jobtech"
CSV = ROOT.parent / "data" / "reference" / "institutions_se.csv"


def hits():
    for p in sorted(CACHE.glob("*.json")):
        yield from json.loads(p.read_text())


def main():
    if "--unlinked" in sys.argv:
        idx = InstitutionIndex.load(CSV)
        total, unlinked = 0, Counter()
        for h in hits():
            total += 1
            e = h.get("employer") or {}
            if not idx.link(e.get("name") or "", e.get("organization_number")):
                unlinked[(e.get("name") or "").split(",")[0].strip()] += 1
        n = sum(unlinked.values())
        print(f"unlinked {n}/{total} = {n / max(total, 1):.1%}")
        for name, c in unlinked.most_common(40):
            print(c, name)
        return
    counts, orgs = Counter(), defaultdict(Counter)
    for h in hits():
        e = h.get("employer") or {}
        prefix = (e.get("name") or "").split(",")[0].strip()
        counts[prefix] += 1
        if e.get("organization_number"):
            orgs[prefix][e["organization_number"]] += 1
    for prefix, c in counts.most_common():
        print(c, prefix, dict(orgs[prefix]), sep="\t")


if __name__ == "__main__":
    main()
