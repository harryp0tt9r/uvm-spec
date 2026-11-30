#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$ROOT"

./run.sh examples/copy_array.csv build/copy_array.bin
./run_interpreter.sh build/copy_array.bin build/copy_dump.csv 200 203 \
  --data examples/copy_data.csv \
  --initial-dump build/initial_dump.csv 100 103

cat build/initial_dump.csv
cat build/copy_dump.csv
