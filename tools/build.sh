#!/bin/sh
# Rebuild every file that is worked out from the others, in the right order, and then run the checks. Needs Python 3 and openpyxl.
set -e
cd "$(dirname "$0")"
for step in make_phenotypes make_analysis make_variant_tables make_figures make_summaries make_datapackage make_page make_workbook check; do
  python3 "$step.py"
done
