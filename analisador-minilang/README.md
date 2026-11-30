# MiniLang - analisador léxico, sintático e semântico

Projeto acadêmico em Java para a atividade de Aspectos Teóricos da Computação. A atividade pede a evolução de um analisador anterior; esta etapa define a MiniLang e acrescenta análise sintática, construção de AST e verificações semânticas.

## 1. Requisitos

- JDK 17 ou superior.
- Para executar a versão autônoma: nenhum pacote externo.
- Para regenerar o scanner/parser pelas especificações: JFlex 1.9.1, Java CUP 11b e Java CUP Runtime. Os JARs devem ser colocados na pasta `tools/`; nomes e endereços estão em `tools/DEPENDENCIAS.txt`.

## 2. Executar

Windows:

```bat
run.bat exemplos\valido.min
```

O pacote também inclui o executável `analisador.jar` (Java 17+):

```sh
java -jar analisador.jar exemplos/valido.min
```

Linux/macOS:

```sh
./run.sh exemplos/valido.min
```

Sem indicar arquivo, o programa lê a entrada pela entrada padrão. A versão autônoma compila com `javac` antes de executar.

Para executar a geração JFlex + Java CUP depois de colocar os três JARs em `tools/`:

- Windows: `gerar.bat`
- Linux/macOS: `./gerar.sh`

Essa etapa gera `LexerCup.java`, `parser.java` e `sym.java`, compila `GeneratedEntry` e executa o exemplo válido.

## 3. Mini-linguagem

Tipos: `int` e `bool`.

Comandos: declaração, atribuição, `print`, `if/else`, `while` e blocos `{ ... }`.

Operadores: `+ - * /`, `== != < <= > >=`, `&& || !` e parênteses.

Exemplo:

```text
int idade = 20;
int pontos;
bool ativo = true;
pontos = idade + 2 * 3;
if (pontos >= 26 && ativo) {
    print(pontos);
} else {
    print(0);
}
while (idade > 18) {
    idade = idade - 1;
}
```

Identificadores seguem `[a-zA-Z_][a-zA-Z0-9_]*`; inteiros seguem `[0-9]+`. Comentários de linha começam com `//`.

## 4. Verificações semânticas

- variável usada antes de ser declarada;
- declaração duplicada no mesmo escopo;
- atribuição/inicialização com tipo incompatível;
- operadores aritméticos e relacionais exigem operandos `int`;
- operadores lógicos exigem operandos `bool`;
- igualdade exige operandos do mesmo tipo;
- condição de `if` e `while` deve ser `bool`;
- blocos criam escopos locais, permitem sombreamento e impedem o uso externo de variáveis locais.

A tabela de símbolos mantém nome, tipo, escopo, nível e linha da declaração. O analisador não executa o programa: ele constrói a AST e verifica a estrutura/tipos.

## 5. Estrutura

- `src/mini/compiler/MiniCompiler.java`: versão autônoma executável, contendo lexer, parser, AST, impressor e analisador semântico.
- `src/mini/compiler/GeneratedEntry.java`: ponto de entrada para a versão gerada por JFlex + CUP.
- `spec/MiniLang.flex`: especificação do scanner JFlex.
- `spec/MiniLang.cup`: gramática e ações semânticas de construção da AST para Java CUP.
- `exemplos/`: entradas válidas e inválidas para demonstração.
- `testes/`: script de testes e saídas capturadas.
- `run.bat` / `run.sh`: execução autônoma.
- `gerar.bat` / `gerar.sh`: geração do scanner/parser com JFlex + CUP.
- `gerar_relatorio.py`: gerador opcional do PDF, que exige Python 3 e ReportLab.

## 6. Testes

Execute:

```sh
./testes/run-tests.sh
```

No Windows, use:

```bat
testes\run-tests.bat
```

O script verifica seis cenários: programa válido, sombreamento de escopo, erros semânticos, erro sintático, erro léxico e referência a variável fora do escopo.

As mensagens indicam linha e coluna a partir de 1. O programa apresenta a AST e a tabela de símbolos mesmo quando há erros semânticos; erros léxicos e sintáticos interrompem as próximas etapas.

## 7. Observação sobre geradores

A execução autônoma foi compilada e verificada com JDK 17; os seis cenários do script de testes passaram. Os arquivos `.flex` e `.cup` e os scripts de geração estão incluídos para reproduzir a rota JFlex + Java CUP, mas os JARs externos não foram redistribuídos. A regeneração depende da presença dessas ferramentas em `tools/`.
