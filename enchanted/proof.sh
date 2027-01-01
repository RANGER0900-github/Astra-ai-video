#!/usr/bin/env bash
set -euo pipefail
export LP_NUM_THREADS=2 OPENBLAS_NUM_THREADS=1
dest="proofs/${1:-A}"
mkdir -p proofs
mkdir "$dest"
python lab.py "$dest/crown.jpg" --compare
python lab.py "$dest/snow.jpg" 14.5 14.7 14.95 15.2 15.9
python lab.py "$dest/gift.jpg" 21 22 22.8 23.25 23.9
python lab.py "$dest/recognition.jpg" 39.8 41.6 42.8 44.3 46.3
python lab.py "$dest/impact.jpg" 48.6 49.25 49.85 51.7 52.46
python lab.py "$dest/wings.jpg" 57.3 58.49 58.7 59.2 59.7
python lab.py "$dest/fracture.jpg" 62.5 63.3 63.6 64.3 65.3
echo "Open every sheet in $dest and record the corrections in review.csv."
