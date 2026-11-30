#!/bin/sh
# Builds explainer.pdf (two passes). Usage: sh build.sh [outdir]
set -e
cd "$(dirname "$0")"
pdflatex -interaction=nonstopmode explainer.tex >/dev/null
pdflatex -interaction=nonstopmode explainer.tex >/dev/null
if [ -n "$1" ]; then mkdir -p "$1"; cp explainer.pdf "$1/"; fi
