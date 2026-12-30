#!/bin/sh
set -eu
cd "$(dirname "$0")"
python3 -B check_board.py
python3 -B -m unittest -v test_ab01
python3 -B compare.py
