package mini.compiler;

import java.io.StringReader;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java_cup.runtime.Symbol;

/** Entrada alternativa usada quando MiniLang.flex e MiniLang.cup sao gerados. */
final class GeneratedEntry {
    public static void main(String[] args) throws Exception {
        if (args.length != 1) {
            System.out.println("Uso: java mini.compiler.GeneratedEntry arquivo.min");
            return;
        }
        String source = Files.readString(Path.of(args[0]), StandardCharsets.UTF_8);
        try {
            LexerCup lexer = new LexerCup(new StringReader(source));
            parser syntax = new parser(lexer);
            Symbol result = syntax.parse();
            if (syntax.encontrouErroSintatico || result == null || !(result.value instanceof Ast.Program)) {
                System.out.println("RESULTADO FINAL: REJEITADO na analise sintatica.");
                return;
            }
            Ast.Program program = (Ast.Program) result.value;
            System.out.println("[LEXICO] Scanner JFlex concluiu.");
            System.out.println("[SINTATICO] Parser JCup reconheceu a entrada.");
            System.out.println("=== ARVORE SINTATICA ===");
            System.out.print(AstPrinter.print(program));
            SemanticAnalyzer semantic = new SemanticAnalyzer();
            semantic.analyze(program);
            System.out.println("=== TABELA DE SIMBOLOS ===");
            for (VariableSymbol symbol : semantic.symbols()) {
                System.out.printf("%-16s %-8s %-12s nivel=%d linha=%d%n", symbol.name, symbol.type,
                    symbol.scopeName, symbol.depth, symbol.line);
            }
            if (semantic.errors().isEmpty()) System.out.println("[SEMANTICO] Sem erros. RESULTADO FINAL: ACEITO.");
            else {
                for (String error : semantic.errors()) System.out.println(error);
                System.out.println("RESULTADO FINAL: REJEITADO - erro(s) semantico(s).");
            }
        } catch (RuntimeException e) {
            System.out.println("[ERRO LEXICO/EXECUCAO] " + e.getMessage());
            System.out.println("RESULTADO FINAL: REJEITADO.");
        }
    }
}
