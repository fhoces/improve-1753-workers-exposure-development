# Improvement of "Workers' exposure to AI across development stages" (Lewandowski, Madoń and Park)

IBS Working Paper 02/2025, version of October 2026.

**What was improved, and how it was checked: see the report, [IMPROVEMENT-REPORT.md](IMPROVEMENT-REPORT.md).**

This repository holds one improvement made by the census of quantitative analyses of AI and the US economy. The authors
posted their data and code, but the code is written for Stata, a paid program. This work is a Python translation of it, with
checks against the authors' posted result files, and a comparison with the printed versions of the paper. Everything is in
`improved/`. It holds none of the authors' materials: no paper, no data file, no result file of theirs.

## Where to get the original materials

- **The paper**, in the five public versions that were read (addresses in section 2 of the report). The version used is
  https://ibs.org.pl/wp-content/uploads/2025/03/Workers_AI_exposure_across_development_stages_IBS_WP_202502.pdf.
- **The authors' replication package** (Stata do-files, data and result files, dated 29 October 2026): the link
  "Replication package (ZIP)" on https://karol-madon.com. No sign-in is needed. No license was found in it. The files the
  code reads, with their checksums, are listed in `improved/inputs/SOURCES.tsv`.
- **The raw surveys** (PIAAC, STEP, China Urban Labor Survey): held by the OECD, the World Bank and the Chinese Academy of
  Social Sciences. The package holds the authors' prepared files, so they are not needed here.

## Running

Python 3 with pandas, numpy, scipy and openpyxl. From `improved/`, with the package files put in `inputs/data/` and
`inputs/authors_output/`:

    sh run_all.sh                 # the translation, then the checks (under a minute)
    sh test/run_from_empty.sh     # the same in an empty folder, compared with out/ and the checksums of test/

A script that needs a file that is not in this repository stops and says which file is missing and where to get it.
Reading Figure 2 and comparing the versions of the paper also need PDFs of the paper: see section 8 of the report.
