#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 src/build_p1.py
python3 queries/run_queries.py todos
