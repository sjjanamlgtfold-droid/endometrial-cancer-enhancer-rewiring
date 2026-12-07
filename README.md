# Endometrial Cancer Enhancer Rewiring

A reproducible computational epigenomics project using patient-derived ERα and H3K27ac ChIP-seq peak files from GEO series **GSE253900**.

## Project scope

- Biological comparison: healthy endometrium (4 biosamples) versus endometrial cancer tissue (5 biosamples).
- ChIP targets: ERα and H3K27ac.
- Processed input: 18 individual compressed BED peak files.
- Genome assembly: GRCh37 / hg19.
- Parent study: GSE235241.
- Raw sequencing reads: controlled-access EGA accession EGAS00001007240; this project does not download raw reads.

This repository begins with the data acquisition and manifest-validation stage. The analysis will use the supplied peak calls, not claim to reproduce raw-read alignment or quantitative differential binding.

## Day 1 setup

1. Validate the sample manifest:

   ```bash
   python scripts/validate_manifest.py
   ```

2. Download the GSE253900 family SOFT metadata and the 18 BED peak files:

   ```bash
   python scripts/download_day1.py --max-mb 150
   ```

3. Inspect `data/metadata/download_report.tsv`. All files should show `downloaded_and_gzip_verified` or `already_present_and_gzip_verified`.

The downloader uses Python's standard library only. It intentionally excludes BigWig tracks, raw reads, Hi-C matrices and the 6.4 GB parent-series archive.

## Sample design

There are nine tissue biosamples. Each has two processed ChIP peak profiles:

- ERα: 4 healthy + 5 tumour.
- H3K27ac: 4 healthy + 5 tumour.

The biological sample counts are therefore n=4 healthy and n=5 tumour **per assay target**. The two assays from the same biosample are paired by tissue identifier, but the healthy and tumour groups are not paired to one another.

## Important metadata caveat

The GEO sample pages for this patient ChIP cohort contain a `library strategy` label of `Hi-C`, while the subseries title is `ChIP-seq_ECa_patients`, the sample protocols describe ERα/H3K27ac chromatin immunoprecipitation, and the associated paper identifies these data as ChIP-seq. We preserve this discrepancy in the audit rather than silently correcting the source metadata. The project will cite the publication and the GEO processed-file descriptions when interpreting the assay.

Some sample titles use shorthand (for example, `H2.A.K27ac`), whereas the processed filename spells out `H3K27ac`. The manifest preserves the GEO title and records the interpreted assay target separately.

## Data provenance

- Patient ChIP-seq subseries: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE253900
- Parent super-series: https://www.ncbi.nlm.nih.gov/geo/query/acc.cgi?acc=GSE235241
- Primary publication: https://doi.org/10.1186/s13059-025-03596-5
- Raw-data archive (controlled access): https://ega-archive.org/studies/EGAS00001007240

## Repository data policy

The `.gitignore` excludes downloaded GEO files and generated outputs by default. Commit scripts, manifests, documentation and small derived tables/figures. For large or third-party data, provide accession-based download instructions and preserve GEO attribution. Do not upload controlled-access raw data.

## Planned analysis (after Day 1 validation)

1. BED file integrity and format QC.
2. Sample-wise and group-recurrent peak summaries.
3. Separate ERα and H3K27ac peak analyses.
4. Cross-mark co-occupancy and genomic annotation.
5. Candidate regulatory-element and target-gene prioritisation.
6. Carefully labelled external expression/3D-chromatin evidence integration.

## Limitations

- BED peak calls are not quantitative read-level signal matrices. Peak presence/overlap does not reproduce the original quantitative differential-binding analysis.
- The ChIP cohort is small (4 healthy, 5 tumour) and unpaired across disease groups.
- The parent study's RNA-seq and Hi-C patient profiles are from a separate six-sample cohort, not the same nine ChIP biosamples.
- H3K27ac and ERα overlap suggests candidate active regulatory regions; it does not independently prove enhancer function.
