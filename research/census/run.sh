#!/bin/bash
# One process per aperture, no parallel threads per process.
set -eu
n=$1
first=$2
last=$3
mkdir -p results
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
c++ -std=c++17 -O3 census.cpp -o "$t/census"
pids=()
for ((i=first;i<=last;i++)); do
    "$t/census" "$n" "$i" > "results/$n-$i.txt" &
    pids+=("$!")
done
rc=0
for pid in "${pids[@]}"; do wait "$pid" || rc=1; done
exit "$rc"
