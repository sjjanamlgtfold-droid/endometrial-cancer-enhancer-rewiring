#!/usr/bin/env python3
"""Validate the project sample manifest using only the Python standard library."""
import csv
from collections import Counter, defaultdict
from pathlib import Path

root = Path(__file__).resolve().parents[1]
path = root / "data/metadata/sample_manifest.tsv"
with path.open(newline="", encoding="utf-8") as handle:
    rows = list(csv.DictReader(handle, delimiter="\t"))

assert len(rows) == 18, f"Expected 18 rows, found {len(rows)}"
assert len({r['gsm_accession'] for r in rows}) == 18, "Duplicate GSM accessions"
assert len({r['bed_filename'] for r in rows}) == 18, "Duplicate BED filenames"

by_group = Counter(r["condition"] for r in rows)
by_target = Counter(r["assay_target"] for r in rows)
by_donor = defaultdict(set)
for row in rows:
    by_donor[row["biosample_id"]].add(row["assay_target"])
    assert row["genome_assembly"] == "GRCh37/hg19"
    assert row["file_format"] == "BED.gz"

assert by_group == {"healthy": 8, "tumour": 10}, by_group
assert by_target == {"ERalpha": 9, "H3K27ac": 9}, by_target
assert len(by_donor) == 9, f"Expected 9 biosamples, found {len(by_donor)}"
assert all(targets == {"ERalpha", "H3K27ac"} for targets in by_donor.values())
assert sum(r["condition"] == "healthy" and r["assay_target"] == "ERalpha" for r in rows) == 4
assert sum(r["condition"] == "healthy" and r["assay_target"] == "H3K27ac" for r in rows) == 4
assert sum(r["condition"] == "tumour" and r["assay_target"] == "ERalpha" for r in rows) == 5
assert sum(r["condition"] == "tumour" and r["assay_target"] == "H3K27ac" for r in rows) == 5

print("Manifest validation: PASS")
print(f"Samples: {len(rows)}; biosamples: {len(by_donor)}")
print(f"Conditions: {dict(by_group)}")
print(f"Assay targets: {dict(by_target)}")
print("Each biosample has one ERalpha and one H3K27ac profile.")
