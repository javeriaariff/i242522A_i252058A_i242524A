#!/bin/sh
# Usage: sh run_all.sh <GROUP_NUMBER>
# Regenerates cases.xlsx, rebuilds the broken test copies and writes validation_report.txt
set -e
python3 generator/main.py --seed "$1" --out cases.xlsx
python3 validator/tests/make_broken.py cases.xlsx
python3 validator/validate.py cases.xlsx --tests validator/tests --report validation_report.txt
