# Workers' exposure to AI across development stages: a Python translation of the authors' Stata code

Lewandowski, Madoń and Park, IBS Working Paper 02/2025 (version of October 2026). The authors posted data and Stata code
on https://karol-madon.com. This folder translates the estimates into Python, so they run without Stata.
The result equals the authors' posted exposure file. It does not equal the printed table of the October 2026 version,
which rests on other data, nor that of any earlier public version. The full account is in [`../IMPROVEMENT-REPORT.md`](../IMPROVEMENT-REPORT.md).

Run order (`sh run_all.sh`): `code/exposures.py` (2_out_of_sample_predictions.do), `code/global_distribution.py`
(3_global_AI_distribution.do), `code/drivers.py` (1_microdata_regression_analysis.do, Tables S6 and S7),
`code/question_weights.py` (1_6 and 1_7, the estimates), `code/make_checks.py`. `code/common.py` holds the regression as
Stata reports it. `code/question_sets.py` lists the survey questions of each ability (variable names only, from the authors' do-files).

Inputs: see `inputs/SOURCES.tsv`. None of the authors' files is kept here, and neither
are the five results that repeat their values row by row (`out/exposures.csv`, `out/us_occupations.csv`, `out/table_s9.csv`,
`out/table_s7.csv`, `out/question_weights.csv`): `run_all.sh` writes them, and `test/withheld.sha256` holds their checksums.
Results and checks: `out/`. `code/compare_editions.py` compares the package with the public versions of the paper.
