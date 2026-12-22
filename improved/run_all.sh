#!/bin/sh
# Runs the whole translation, then the checks. Optional: PAPER_PDF=<the working paper> reads Figure 2 again.
set -e
cd "$(dirname "$0")/code"
OUT="${EXPOSURE_OUT:-../out}"
mkdir -p "$OUT"
# results of an earlier run must not be reported as results of this run
for f in table_s9 models_2digit exposures table1 table_s6 table_s7 question_weights us_occupations worker_score_check; do rm -f "$OUT/$f.csv"; done
rm -f "$OUT/checks.txt"
python3 exposures.py
python3 global_distribution.py
python3 drivers.py
python3 question_weights.py
if [ -n "$PAPER_PDF" ]; then python3 -I read_figure2.py "$PAPER_PDF" "$OUT/figure2_points.csv"; fi
python3 make_checks.py
