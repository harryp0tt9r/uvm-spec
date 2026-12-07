#!/bin/sh
set -eu
ROOT=$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)
cd "$ROOT"

for example in xor_vector_1 xor_vector_2 xor_vector_3; do
    ./run.sh "examples/$example.csv" "build/$example.bin"
    ./run_interpreter.sh "build/$example.bin" "build/${example}_dump.csv" 100 117
    cat "build/${example}_dump.csv"
done
