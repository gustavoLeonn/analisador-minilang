#!/usr/bin/env sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")" && pwd)"
JFLEX="$ROOT/tools/jflex-full-1.9.1.jar"
CUP="$ROOT/tools/java-cup-11b-20160615-1.jar"
CUP_RUNTIME="$ROOT/tools/java-cup-runtime-11b-20160615-1.jar"
for file in "$JFLEX" "$CUP" "$CUP_RUNTIME"; do
  if [ ! -f "$file" ]; then
    echo "Dependencia ausente: $file"
    echo "Consulte tools/DEPENDENCIAS.txt e coloque os tres JARs nessa pasta."
    exit 1
  fi
done
mkdir -p "$ROOT/out" "$ROOT/src/mini/compiler"
java -jar "$JFLEX" -d "$ROOT/src/mini/compiler" "$ROOT/spec/MiniLang.flex"
java -cp "$CUP:$CUP_RUNTIME" java_cup.Main -parser parser -symbols sym -destdir "$ROOT/src/mini/compiler" "$ROOT/spec/MiniLang.cup"
rm -rf "$ROOT/out"/*
javac --release 17 -encoding UTF-8 -cp "$CUP_RUNTIME" -d "$ROOT/out" \
  "$ROOT/src/mini/compiler/MiniCompiler.java" \
  "$ROOT/src/mini/compiler/GeneratedEntry.java" \
  "$ROOT/src/mini/compiler/LexerCup.java" \
  "$ROOT/src/mini/compiler/parser.java" \
  "$ROOT/src/mini/compiler/sym.java"
echo "Geracao concluida. Executando exemplo valido:"
java -cp "$ROOT/out:$CUP_RUNTIME" mini.compiler.GeneratedEntry "$ROOT/exemplos/valido.min"
