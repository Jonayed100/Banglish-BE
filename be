#!/bin/sh
# Run BE from this folder without installing anything:
#   ./be run examples/01_hello.be
DIR="$(cd "$(dirname "$0")" && pwd)"
PYTHONPATH="$DIR${PYTHONPATH:+:$PYTHONPATH}" exec python3 -m be_lang "$@"
