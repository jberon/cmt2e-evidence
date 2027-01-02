#!/bin/sh
# Rebuild every file that is worked out from the others, in the right order, and then run the checks. Needs Python 3.12 or newer, and openpyxl.
set -e
cd "$(dirname "$0")"
for step in make_phenotypes make_analysis make_baseline make_list make_variant_tables make_figures make_trees make_summaries make_answers make_datapackage make_reading_list make_phenopackets make_genome_files make_page make_change_pages make_form make_workbook check; do
  python3 "$step.py"
done
