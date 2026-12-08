#!/usr/bin/env bash
# Run the eval suite against the directory edition.
#
# The eval tool reads a suite only from inside the plugin folder, and the edition's folder is exactly
# what the directory receives, so the suite is copied in for the run and removed afterwards (the copy
# path is gitignored too). Results are kept in directory/eval-results/. Arguments go to
# `claude plugin eval`, e.g.:  bash scripts/eval_edition.sh --case chat-refusal --runs 1 --trust-plugin
set -euo pipefail
root=$(cd "$(dirname "$0")/.." && pwd)
ed="$root/directory/contract-driven-dev"
trap 'rm -rf "$ed/evals"' EXIT
rm -rf "$ed/evals"
cp -r "$root/evals" "$ed/evals"
rm -rf "$ed/evals/results"
status=0
claude plugin eval "$ed" "$@" || status=$?
mkdir -p "$root/directory/eval-results"
cp -r "$ed/evals/results/." "$root/directory/eval-results/" 2>/dev/null || true
exit "$status"
