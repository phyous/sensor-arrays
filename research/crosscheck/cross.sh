#!/bin/bash
set -eu
t=$(mktemp -d)
trap 'rm -rf "$t"' EXIT
c++ -std=c++17 -O3 fast.cpp -o "$t/fast"
pids=()
for ((i=$1;i<=$2;i++)); do
  "$t/fast" 21 "$i" "$i" >"upper21-$i.txt" &
  pids+=("$!")
done
rc=0
for pid in "${pids[@]}";do wait "$pid" || rc=1;done
exit "$rc"
