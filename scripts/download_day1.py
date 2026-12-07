#!/usr/bin/env python3
"""Download GSE253900 SOFT metadata and 18 patient ChIP-seq BED peak files.

Uses only Python's standard library. Run from the repository root:
    python scripts/download_day1.py --max-mb 150

The script deliberately downloads BED.gz peak files only. It does not fetch
large BigWig tracks, raw reads, Hi-C matrices, or the 6.4 GB parent archive.
"""
from __future__ import annotations

import argparse
import csv
import gzip
import hashlib
import sys
import time
import urllib.request
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "data" / "metadata" / "sample_manifest.tsv"
METADATA_URL = (
    "https://ftp.ncbi.nlm.nih.gov/geo/series/"
    "GSE253nnn/GSE253900/soft/GSE253900_family.soft.gz"
)
METADATA_OUT = ROOT / "data" / "metadata" / "GSE253900_family.soft.gz"
BED_DIR = ROOT / "data" / "raw_bed"
REPORT = ROOT / "data" / "metadata" / "download_report.tsv"
USER_AGENT = "EndometrialCancerEpigenomicsStudentProject/1.0 (GEO public data download)"


def sha256_file(path: Path) -> str:
    digest = hashlib.sha256()
    with path.open("rb") as handle:
        for chunk in iter(lambda: handle.read(1024 * 1024), b""):
            digest.update(chunk)
    return digest.hexdigest()


def fetch(url: str, destination: Path, retries: int = 3) -> tuple[int, str]:
    destination.parent.mkdir(parents=True, exist_ok=True)
    temp = destination.with_suffix(destination.suffix + ".part")
    last_error: Exception | None = None
    for attempt in range(1, retries + 1):
        try:
            request = urllib.request.Request(url, headers={"User-Agent": USER_AGENT})
            with urllib.request.urlopen(request, timeout=90) as response, temp.open("wb") as out:
                while True:
                    chunk = response.read(1024 * 1024)
                    if not chunk:
                        break
                    out.write(chunk)
            temp.replace(destination)
            return destination.stat().st_size, sha256_file(destination)
        except Exception as exc:  # network, HTTP, filesystem
            last_error = exc
            if temp.exists():
                temp.unlink()
            if attempt < retries:
                time.sleep(2 * attempt)
    raise RuntimeError(f"Failed after {retries} attempts: {url}\n{last_error}")


def probe_size(url: str) -> int | None:
    """Return Content-Length for a URL, or None when the server omits it."""
    request = urllib.request.Request(
        url, method="HEAD", headers={"User-Agent": USER_AGENT}
    )
    try:
        with urllib.request.urlopen(request, timeout=30) as response:
            value = response.headers.get("Content-Length")
            return int(value) if value is not None else None
    except Exception:
        return None


def verify_gzip(path: Path) -> None:
    # Read the full stream so gzip CRC/truncation errors are caught.
    with gzip.open(path, "rb") as handle:
        while handle.read(1024 * 1024):
            pass


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--max-mb", type=float, default=150.0,
                        help="Maximum cumulative compressed download size (default: 150 MB)")
    parser.add_argument("--skip-metadata", action="store_true",
                        help="Skip downloading GSE253900 family SOFT metadata")
    parser.add_argument("--check-only", action="store_true",
                        help="Probe remote file sizes without downloading")
    args = parser.parse_args()

    if not MANIFEST.exists():
        print(f"ERROR: manifest not found: {MANIFEST}", file=sys.stderr)
        return 2

    with MANIFEST.open(newline="", encoding="utf-8") as handle:
        rows = list(csv.DictReader(handle, delimiter="\t"))

    expected = 18
    if len(rows) != expected:
        print(f"ERROR: expected {expected} manifest rows, found {len(rows)}", file=sys.stderr)
        return 2

    healthy = sum(row["condition"] == "healthy" for row in rows)
    tumour = sum(row["condition"] == "tumour" for row in rows)
    er = sum(row["assay_target"] == "ERalpha" for row in rows)
    h3 = sum(row["assay_target"] == "H3K27ac" for row in rows)
    if (healthy, tumour, er, h3) != (8, 10, 9, 9):
        print("ERROR: unexpected group/assay counts in manifest", file=sys.stderr)
        return 2

    cumulative = 0
    results: list[dict[str, str | int]] = []
    budget = int(args.max_mb * 1024 * 1024)

    # First make a HEAD-based size estimate, when the GEO server provides it.
    urls = []
    if not args.skip_metadata:
        urls.append(("GSE253900", METADATA_URL))
    urls.extend((row["gsm_accession"], row["bed_download_url"]) for row in rows)
    known_total = 0
    unknown_sizes = []
    print("Checking remote file sizes (HEAD requests)...")
    for accession, url in urls:
        size = probe_size(url)
        if size is None:
            unknown_sizes.append(accession)
            print(f"  {accession}: size not reported by server")
        else:
            known_total += size
            print(f"  {accession}: {size:,} bytes")
    if not unknown_sizes:
        print(f"\nEstimated total: {known_total / (1024*1024):.3f} MB")
        if known_total > budget:
            print("ERROR: remote files exceed the configured size budget; no files downloaded.", file=sys.stderr)
            return 2
    else:
        print(f"\nKnown-size subtotal: {known_total / (1024*1024):.3f} MB; "
              f"{len(unknown_sizes)} remote size(s) unknown. Actual byte cap remains enforced during download.")
    if args.check_only:
        return 0

    failures = 0
    if not args.skip_metadata:
        try:
            size, checksum = fetch(METADATA_URL, METADATA_OUT)
            verify_gzip(METADATA_OUT)
            if size > budget:
                METADATA_OUT.unlink(missing_ok=True)
                raise RuntimeError("metadata file alone exceeds configured size budget")
            cumulative += size
            results.append({"accession": "GSE253900", "file": METADATA_OUT.name,
                            "status": "downloaded_and_gzip_verified", "bytes": size,
                            "sha256": checksum, "url": METADATA_URL})
            print(f"[OK] metadata: {size:,} bytes")
        except Exception as exc:
            results.append({"accession": "GSE253900", "file": METADATA_OUT.name,
                            "status": f"FAILED: {exc}", "bytes": 0, "sha256": "",
                            "url": METADATA_URL})
            failures = 1
            print(f"[ERROR] metadata: {exc}", file=sys.stderr)

    for index, row in enumerate(rows, start=1):
        dest = BED_DIR / row["bed_filename"]
        url = row["bed_download_url"]
        try:
            if dest.exists():
                size = dest.stat().st_size
                verify_gzip(dest)
                checksum = sha256_file(dest)
                status = "already_present_and_gzip_verified"
            else:
                size, checksum = fetch(url, dest)
                verify_gzip(dest)
                status = "downloaded_and_gzip_verified"
            if cumulative + size > budget:
                if status.startswith("downloaded"):
                    dest.unlink(missing_ok=True)
                raise RuntimeError(
                    f"150 MB-style budget exceeded: cumulative would be "
                    f"{(cumulative + size) / (1024*1024):.2f} MB"
                )
            cumulative += size
            results.append({"accession": row["gsm_accession"], "file": dest.name,
                            "status": status, "bytes": size, "sha256": checksum,
                            "url": url})
            print(f"[{index:02d}/18] [OK] {row['gsm_accession']} {row['sample_title']} "
                  f"{size:,} bytes")
        except Exception as exc:
            failures += 1
            results.append({"accession": row["gsm_accession"], "file": dest.name,
                            "status": f"FAILED: {exc}", "bytes": 0, "sha256": "",
                            "url": url})
            print(f"[{index:02d}/18] [ERROR] {row['gsm_accession']}: {exc}", file=sys.stderr)

    REPORT.parent.mkdir(parents=True, exist_ok=True)
    fieldnames = ["accession", "file", "status", "bytes", "sha256", "url"]
    with REPORT.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=fieldnames, delimiter="\t")
        writer.writeheader()
        writer.writerows(results)

    print("\nDOWNLOAD SUMMARY")
    print(f"BED files in manifest: {len(rows)}")
    print(f"Cumulative downloaded/present size: {cumulative / (1024*1024):.3f} MB")
    print(f"Configured budget: {args.max_mb:.1f} MB")
    print(f"Failures: {failures}")
    print(f"Report: {REPORT.relative_to(ROOT)}")
    return 1 if failures else 0


if __name__ == "__main__":
    raise SystemExit(main())
