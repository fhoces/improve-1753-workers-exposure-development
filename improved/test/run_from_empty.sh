#!/bin/sh
# Execution test: copy the code to an empty folder, run everything there, compare every result with out/.
# usage: sh test/run_from_empty.sh <inputs folder>    (the folder holds data/ and authors_output/ of the authors' package,
#        see inputs/SOURCES.tsv; default: inputs/ next to this test)
set -e
HERE="$(cd "$(dirname "$0")/.." && pwd)"
IN="${1:-$HERE/inputs}"
for d in "$IN/data" "$IN/authors_output"; do
  [ -d "$d" ] || { echo "Missing $d: the authors' files are not kept in this repository. Get them from the replication package linked on https://karol-madon.com (inputs/SOURCES.tsv)."; exit 2; }
done
T="$(mktemp -d)"
cp -R "$HERE/code" "$HERE/run_all.sh" "$T/"
mkdir "$T/inputs" "$T/out"
cp "$HERE/inputs/paper_numbers.csv" "$T/inputs/"
cp "$HERE/out/figure2_points.csv" "$T/out/"
EXPOSURE_DATA="$IN/data" EXPOSURE_AUTHORS="$IN/authors_output" sh "$T/run_all.sh" > "$T/log.txt" 2>&1
bad=0; n=0
# three result files repeat values of the authors' package and are not kept in the repository: compared by checksum
for f in "$T"/out/*; do
  b="$(basename "$f")"; n=$((n+1))
  if grep -q "  $b\$" "$HERE/test/withheld.sha256"; then (cd "$T/out" && grep "  $b\$" "$HERE/test/withheld.sha256" | shasum -a 256 -c - > /dev/null 2>&1) || { echo "differs: $b"; bad=1; }
  else cmp -s "$f" "$HERE/out/$b" || { echo "differs: $b"; bad=1; }; fi
done
echo "$n files compared; differences: $bad" | tee "$HERE/test/RESULT.txt"
echo "run folder: $T"
exit $bad
