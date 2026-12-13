# MiniLang — analisador léxico, sintático e semântico em Java

Projeto acadêmico de Aspectos Teóricos da Computação. O analisador lê programas escritos em MiniLang, constrói uma árvore sintática abstrata (AST) e verifica tipos, declarações e escopos. Ele exibe diagnósticos com linha e coluna, além da AST e da tabela de símbolos quando a entrada é sintaticamente válida.

## Demonstração

Crie um arquivo `demo.min` com este conteúdo dentro da pasta `analisador-minilang`:

```text
int pontos = 2 + 3;
print(pontos);
```

Com o JDK 17 ou superior, execute o comando a partir da mesma pasta:

```sh
java -jar analisador.jar demo.min
```

A saída inclui a árvore do programa, a variável `pontos` do tipo `int` na tabela de símbolos e `RESULTADO FINAL: ACEITO`. O comando `print` aparece na árvore sintática, pois o projeto analisa o código e encerra a execução após a validação.

## Código e testes

- [Implementação em Java](analisador-minilang/src/mini/compiler/MiniCompiler.java)
- [Exemplos válidos e inválidos](analisador-minilang/exemplos)
- [Documentação completa e instruções para rodar os seis cenários de teste](analisador-minilang/README.md)
