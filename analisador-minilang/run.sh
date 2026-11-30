#!/usr/bin/env sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
mkdir -p "$ROOT/out"
rm -rf "$ROOT/out"/*
javac --release 17 -encoding UTF-8 -d "$ROOT/out" "$ROOT/src/mini/compiler/MiniCompiler.java"
exec java -cp "$ROOT/out" mini.compiler.MiniCompiler "$@"
