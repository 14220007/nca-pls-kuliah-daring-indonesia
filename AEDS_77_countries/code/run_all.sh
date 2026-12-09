#!/bin/sh
# Place "final dataset 1st wave.csv" in ../data/ (or set GSS_DATA), then run from this folder.
set -e
for s in 00_scores 01_nca_pooled_and_country 02_heldback_and_regression 03_sensitivity_accuracy_target 04_reliability_groups_equal_n 05_confidence_intervals_diagnostics 06_figures; do echo "== $s"; python3 $s.py; done
