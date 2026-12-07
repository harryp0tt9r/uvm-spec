#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$ROOT"

./run.sh examples/xor_scalar.csv build/xor_scalar.bin
./run_interpreter.sh build/xor_scalar.bin build/xor_scalar_dump.csv 200 201
cat build/xor_scalar_dump.csv
