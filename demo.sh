#!/usr/bin/env bash
# Run one case in the terminal, then build the interactive page.
set -e
cd "$(dirname "$0")"
python3 -m halftruth spin cases/01_one_omission.json
echo
python3 -m halftruth examine cases/01_one_omission.json
echo
python3 -m halftruth report cases/0*.json --study study/results/summary.json --html report.html
echo "Open report.html in a browser."
