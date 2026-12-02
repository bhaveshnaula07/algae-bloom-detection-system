#!/usr/bin/env bash
# For platforms without Docker (Render "Python" runtime, etc.):  Build command: ./build.sh
set -euo pipefail
pip install -r requirements.txt
python -m backend.ml.train
