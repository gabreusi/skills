#!/usr/bin/env bash
set -eu
git init -q .
cp -R "$(dirname "$0")/files/." . 2>/dev/null || true
git add -A && git -c user.email=e@e -c user.name=e commit -qm init
