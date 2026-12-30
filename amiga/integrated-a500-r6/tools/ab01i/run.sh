#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B -m unittest -q test_timing || exit 2
python3 -B timing.py || { rc=$?; [ "$rc" = 10 ] && exit 1; exit 2; }
