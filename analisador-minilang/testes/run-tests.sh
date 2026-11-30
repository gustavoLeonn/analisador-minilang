#!/usr/bin/env sh
set -eu
ROOT="$(CDPATH= cd -- "$(dirname -- "$0")/.." && pwd)"
"$ROOT/run.sh" "$ROOT/exemplos/valido.min" > "$ROOT/testes/saida_valido.txt"
grep -q 'RESULTADO FINAL: ACEITO' "$ROOT/testes/saida_valido.txt"
"$ROOT/run.sh" "$ROOT/exemplos/escopo.min" > "$ROOT/testes/saida_escopo.txt"
grep -q 'RESULTADO FINAL: ACEITO' "$ROOT/testes/saida_escopo.txt"
"$ROOT/run.sh" "$ROOT/exemplos/erro_semantico.min" > "$ROOT/testes/saida_semantico.txt"
grep -q 'RESULTADO FINAL: REJEITADO' "$ROOT/testes/saida_semantico.txt"
grep -q 'ERRO SEMANTICO' "$ROOT/testes/saida_semantico.txt"
"$ROOT/run.sh" "$ROOT/exemplos/erro_sintatico.min" > "$ROOT/testes/saida_sintatico.txt"
grep -q 'ERRO SINTATICO' "$ROOT/testes/saida_sintatico.txt"
"$ROOT/run.sh" "$ROOT/exemplos/erro_lexico.min" > "$ROOT/testes/saida_lexico.txt"
grep -q 'ERRO LEXICO' "$ROOT/testes/saida_lexico.txt"
"$ROOT/run.sh" "$ROOT/exemplos/erro_escopo.min" > "$ROOT/testes/saida_escopo_invalido.txt"
grep -q 'variavel.*nao declarada' "$ROOT/testes/saida_escopo_invalido.txt"
printf '6 grupos de testes executados: 2 validos e 4 invalidos. Todos passaram.\n'
