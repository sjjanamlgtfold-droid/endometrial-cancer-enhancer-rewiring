# Day 1 dataset audit — GSE253900

## Study identity

- Selected subseries: GSE253900
- Parent super-series: GSE235241
- Organism: Homo sapiens
- Tissue: endometrium
- Assays: ERα ChIP-seq and H3K27ac ChIP-seq
- Genome: GRCh37 / hg19
- Processed files selected: 18 individual `.bed.gz` peak files
- Raw sequencing: EGA EGAS00001007240 (controlled access; not required for this project)

## Cohort summary

| Group | Biosamples | ERα | H3K27ac | Total profiles |
|---|---:|---:|---:|---:|
| Healthy | 4 | 4 | 4 | 8 |
| Endometrial cancer | 5 | 5 | 5 | 10 |
| Total | 9 | 9 | 9 | 18 |

## GEO sample accessions

Healthy:
- H1.12: GSM7497555 (ERα), GSM7497556 (H3K27ac)
- H1.147: GSM7497557 (ERα), GSM7497558 (H3K27ac)
- H2.A: GSM7497559 (ERα), GSM7497560 (H3K27ac)
- H2.B: GSM7497561 (ERα), GSM7497562 (H3K27ac)

Endometrial cancer:
- T102: GSM7497563 (ERα), GSM7497564 (H3K27ac)
- T119: GSM7497565 (ERα), GSM7497566 (H3K27ac)
- T33: GSM7497567 (ERα), GSM7497568 (H3K27ac)
- T5: GSM7497569 (ERα), GSM7497570 (H3K27ac)
- T55: GSM7497571 (ERα), GSM7497572 (H3K27ac)

## File-selection and size budget

Selected file type: individual processed BED peak files (`.bed.gz`). Do not download the corresponding BigWig signal tracks for Day 1, because several individual BigWigs are approximately 100–200 MB. Do not download `GSE235241_RAW.tar` (approximately 6.4 GB), raw FASTQ/BAM files, or Hi-C `.mcool` matrices.

The 150 MB budget is enforced by the downloader against cumulative on-disk download size. The exact byte total and SHA-256 values are written to `data/metadata/download_report.tsv` after the user runs the downloader. No precise total is claimed before these downloads complete.

## Processing details reported by GEO

The sample records state that reads were mapped to GRCh37 using BWA; reads below MAPQ 20 were removed; peaks were retained when identified by both MACS2 and DFilter and not overlapping ENCODE GRCh37/Hg19 blacklist regions. GEO sample records list BigWig and BED supplementary content.

## Metadata discrepancy to preserve

Some GEO sample records display `Library strategy: Hi-C`, despite the GSE253900 subseries being titled `ChIP-seq_ECa_patients` and the sample protocols and publication describing ERα/H3K27ac ChIP-seq. Preserve this as a source metadata inconsistency in any analysis report. Do not silently overwrite the original GEO field.

## Interpretation cautions

- Treat the nine biosamples as the biological units: four healthy and five tumour.
- ERα and H3K27ac profiles are two assays from the same tissue identifiers.
- Do not treat peak counts as comparable quantitative signal intensity across samples.
- Do not claim to reproduce the authors' differential-binding analysis from BED intervals alone.

## Publication-noted sample heterogeneity

The paper comments on mixed normal-like/tumour-like epigenetic features in T33 and atypical ERα signal in T119. These samples are retained in the Day 1 manifest. Any downstream analysis should include a sensitivity check rather than automatically discarding either sample.
