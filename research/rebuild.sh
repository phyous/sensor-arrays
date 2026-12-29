#!/bin/bash
# Run from a disposable copy. The default checks saved results.
# 'full' also redoes both exhaustive searches and all simulations.
set -euo pipefail
cd "$(dirname "$0")"
if [[ "$#" -gt 0 && "$1" != full ]]; then echo "Use bash rebuild.sh [full]" >&2; exit 2; fi
tmp=$(mktemp -d)
trap 'rm -rf "$tmp"' EXIT
if [[ "${1:-check}" == full ]];then
 (
 cd census
 c++ -std=c++17 -O3 census.cpp -o "$tmp/census"
 for n in {6..21}; do
   lo=$((n-1)); hi=$(( (n*(n-1)/2+1)/2 ))
   if [[ $n == 20 ]];then lo=66;fi
   if [[ $n == 21 ]];then lo=76; hi=90;fi
   for ((l=hi;l>=lo;l--));do
     file="results/$n-$l.txt"
     "$tmp/census" "$n" "$l" > "$file"
     if ((n<20)) && grep -q '^S ' "$file"; then break;fi
   done
 done
 )
 (
 cd crosscheck
 c++ -std=c++17 -O3 ruler.cpp -o "$tmp/ruler"
 c++ -std=c++17 -O3 fast.cpp -o "$tmp/fast"
 for n in {11..17};do "$tmp/ruler" "$n" $((n-1));done >result.txt
 "$tmp/fast" 18 56 >outcome18.txt
 "$tmp/fast" 19 62 68 >outcome19.txt
 "$tmp/fast" 19 69 75 >upper19.txt
 "$tmp/fast" 20 66 72 >outcome20.txt
 for i in {73..82};do "$tmp/fast" 20 "$i" "$i" >upper20-$i.txt; done
 for i in {79..90};do "$tmp/fast" 21 "$i" "$i" >upper21-$i.txt; done
 )
 (
 cd experiment
 c++ -std=c++17 -O3 candidates.cpp -o "$tmp/candidates"
 "$tmp/candidates" 20 66 66 0 >all66.txt
 "$tmp/candidates" 20 72 72 0 >max-layouts.txt
 uv run --python 3.12 rankall.py > all-rank.txt
 uv run --python 3.12 experiment.py > run.txt
 uv run --python 3.12 holdout.py
 )
fi
python3 verify.py
(cd census && python3 reliability.py)
(cd experiment && uv run --python 3.12 summarize.py > summary.txt && uv run --python 3.12 validate.py > validation.txt && uv run --python 3.12 catalog.py > catalog.txt)
(cd paper && uv run --python 3.12 figures.py && tectonic paper.tex)
