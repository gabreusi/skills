#!/usr/bin/env bash
set -eu
git init -q .
cp -R "$(dirname "$0")/files/." . 2>/dev/null || true
