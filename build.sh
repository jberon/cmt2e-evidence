#!/bin/sh
# Rebuild every file that is worked out from the others, in the right order. Run from the dataset root.
set -e
for step in make_phenotypes make_analysis make_variants_md make_summaries_md refresh_datapackage make_page make_workbook; do
  python3 -I $step.py
done
python3 -I check.py
