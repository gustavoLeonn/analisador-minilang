package mini.compiler;

import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;

/** Analisador léxico, sintático e semântico autônomo da MiniLang. */
public final class MiniCompiler {
    private MiniCompiler() {}

    public static void main(String[] args) throws IOException {
        String source;
        String sourceName = "entrada padrão";
        if (args.length > 1) {
            System.out.println("Uso: java mini.compiler.MiniCompiler [arquivo.min]");
            return;
        }
        if (args.length == 1) {
            Path path = Path.of(args[0]);
            source = Files.readString(path, StandardCharsets.UTF_8);
            Path fileName = path.getFileName();
            sourceName = fileName == null ? path.toString() : fileName.toString();
        } else {
            source = new String(System.in.readAllBytes(), StandardCharsets.UTF_8);
        }

        System.out.println("MINILANG - ANALISADOR LEXICO, SINTATICO E SEMANTICO");
        System.out.println("Arquivo: " + sourceName);
        System.out.println();

        Ast.Program program;
        try {
            List<Token> tokens = new Lexer(source).scan();
            System.out.println("[LEXICO] Concluido: " + (tokens.size() - 1) + " token(s) reconhecido(s).");
            program = new Parser(tokens).parseProgram();
            System.out.println("[SINTATICO] Codigo reconhecido pela gramatica.");
        } catch (LexicalException e) {
            System.out.println("[ERRO LEXICO] Linha " + e.line + ", coluna " + e.column + ": " + e.getMessage());
            System.out.println("Resultado: REJEITADO na analise lexica.");
            return;
        } catch (ParseException e) {
            System.out.println("[ERRO SINTATICO] Linha " + e.token.line + ", coluna " + e.token.column + ": " + e.getMessage());
            System.out.println("Resultado: REJEITADO na analise sintatica.");
            return;
        }

        System.out.println();
        System.out.println("=== ARVORE SINTATICA ABSTRATA (AST) ===");
        System.out.print(AstPrinter.print(program));

        SemanticAnalyzer semantic = new SemanticAnalyzer();
        semantic.analyze(program);

        System.out.println();
        System.out.println("=== TABELA DE SIMBOLOS ===");
        printSymbolTable(semantic.symbols());

        System.out.println();
        System.out.println("=== RESULTADO SEMANTICO ===");
        if (semantic.errors().isEmpty()) {
            System.out.println("[SEMANTICO] Nenhum erro semantico encontrado.");
            System.out.println("RESULTADO FINAL: ACEITO.");
        } else {
            for (String error : semantic.errors()) System.out.println(error);
            System.out.println("RESULTADO FINAL: REJEITADO - " + semantic.errors().size() + " erro(s) semantico(s).");
        }
    }

    private static void printSymbolTable(List<VariableSymbol> symbols) {
        if (symbols.isEmpty()) {
            System.out.println("(nenhum simbolo declarado)");
            return;
        }
        System.out.printf("%-16s %-10s %-12s %-8s %-8s%n", "NOME", "TIPO", "ESCOPO", "NIVEL", "LINHA");
        System.out.println("------------------------------------------------------------");
        for (VariableSymbol s : symbols) {
            System.out.printf("%-16s %-10s %-12s %-8d %-8d%n", s.name, s.type, s.scopeName, s.depth, s.line);
        }
    }
}

/* ============================== LEXER ============================== */

enum TokenType {
    INT, BOOL, IF, ELSE, WHILE, PRINT, TRUE, FALSE,
    IDENTIFIER, NUMBER,
    PLUS, MINUS, STAR, SLASH,
    ASSIGN, EQUAL, NOT_EQUAL, LESS, LESS_EQUAL, GREATER, GREATER_EQUAL,
    AND, OR, NOT,
    LEFT_PAREN, RIGHT_PAREN, LEFT_BRACE, RIGHT_BRACE, SEMICOLON,
    EOF
}

final class Token {
    final TokenType type;
    final String lexeme;
    final int line;
    final int column;

    Token(TokenType type, String lexeme, int line, int column) {
        this.type = type;
        this.lexeme = lexeme;
        this.line = line;
        this.column = column;
    }

    @Override public String toString() {
        return type + "('" + lexeme + "')@" + line + ":" + column;
    }
}

final class LexicalException extends RuntimeException {
    final int line;
    final int column;
    LexicalException(String message, int line, int column) {
        super(message);
        this.line = line;
        this.column = column;
    }
}

final class Lexer {
    private final String source;
    private final List<Token> tokens = new ArrayList<>();
    private int start;
    private int current;
    private int line = 1;
    private int column = 1;
    private int startLine = 1;
    private int startColumn = 1;

    Lexer(String source) { this.source = source; }

    List<Token> scan() {
        while (!isAtEnd()) {
            start = current;
            startLine = line;
            startColumn = column;
            scanToken();
        }
        tokens.add(new Token(TokenType.EOF, "", line, column));
        return tokens;
    }

    private void scanToken() {
        char c = advance();
        switch (c) {
            case '(': add(TokenType.LEFT_PAREN); break;
            case ')': add(TokenType.RIGHT_PAREN); break;
            case '{': add(TokenType.LEFT_BRACE); break;
            case '}': add(TokenType.RIGHT_BRACE); break;
            case ';': add(TokenType.SEMICOLON); break;
            case '+': add(TokenType.PLUS); break;
            case '-': add(TokenType.MINUS); break;
            case '*': add(TokenType.STAR); break;
            case '/':
                if (match('/')) {
                    while (peek() != '\n' && !isAtEnd()) advance();
                } else add(TokenType.SLASH);
                break;
            case '!': add(match('=') ? TokenType.NOT_EQUAL : TokenType.NOT); break;
            case '=': add(match('=') ? TokenType.EQUAL : TokenType.ASSIGN); break;
            case '<': add(match('=') ? TokenType.LESS_EQUAL : TokenType.LESS); break;
            case '>': add(match('=') ? TokenType.GREATER_EQUAL : TokenType.GREATER); break;
            case '&':
                if (match('&')) add(TokenType.AND);
                else throw error("caractere '&' isolado; utilize '&&'");
                break;
            case '|':
                if (match('|')) add(TokenType.OR);
                else throw error("caractere '|' isolado; utilize '||'");
                break;
            case ' ': case '\r': case '\t': case '\f': break;
            case '\n': break;
            default:
                if (isDigit(c)) number();
                else if (isAlpha(c) || c == '_') identifier();
                else throw error("caractere nao reconhecido '" + c + "'");
        }
    }

    private void number() {
        while (isDigit(peek())) advance();
        add(TokenType.NUMBER);
    }

    private void identifier() {
        while (isAlphaNumeric(peek())) advance();
        String text = source.substring(start, current);
        TokenType type = switch (text) {
            case "int" -> TokenType.INT;
            case "bool" -> TokenType.BOOL;
            case "if" -> TokenType.IF;
            case "else" -> TokenType.ELSE;
            case "while" -> TokenType.WHILE;
            case "print" -> TokenType.PRINT;
            case "true" -> TokenType.TRUE;
            case "false" -> TokenType.FALSE;
            default -> TokenType.IDENTIFIER;
        };
        add(type);
    }

    private boolean isAtEnd() { return current >= source.length(); }
    private char advance() {
        char c = source.charAt(current++);
        if (c == '\r') { line++; column = 1; }
        else if (c == '\n') {
            if (current < 2 || source.charAt(current - 2) != '\r') line++;
            column = 1;
        } else column++;
        return c;
    }
    private boolean match(char expected) {
        if (isAtEnd() || source.charAt(current) != expected) return false;
        advance();
        return true;
    }
    private char peek() { return isAtEnd() ? '\0' : source.charAt(current); }
    private static boolean isDigit(char c) { return c >= '0' && c <= '9'; }
    private static boolean isAlpha(char c) { return (c >= 'a' && c <= 'z') || (c >= 'A' && c <= 'Z'); }
    private static boolean isAlphaNumeric(char c) { return isAlpha(c) || isDigit(c) || c == '_'; }
    private void add(TokenType type) { tokens.add(new Token(type, source.substring(start, current), startLine, startColumn)); }
    private LexicalException error(String message) { return new LexicalException(message, startLine, startColumn); }
}

/* ============================= AST ================================ */

final class Ast {
    private Ast() {}

    abstract static class Node {
        final int line;
        final int column;
        Node(int line, int column) { this.line = line; this.column = column; }
    }
    static final class Program extends Node {
        final List<Stmt> statements;
        Program(List<Stmt> statements, int line, int column) { super(line, column); this.statements = statements; }
    }
    abstract static class Stmt extends Node { Stmt(int line, int column) { super(line, column); } }
    static final class Block extends Stmt {
        final List<Stmt> statements;
        Block(List<Stmt> statements, int line, int column) { super(line, column); this.statements = statements; }
    }
    static final class VarDecl extends Stmt {
        final String declaredType, name;
        final Expr initializer;
        VarDecl(String declaredType, String name, Expr initializer, int line, int column) {
            super(line, column); this.declaredType = declaredType; this.name = name; this.initializer = initializer;
        }
    }
    static final class Assign extends Stmt {
        final String name; final Expr value;
        Assign(String name, Expr value, int line, int column) { super(line, column); this.name = name; this.value = value; }
    }
    static final class Print extends Stmt {
        final Expr expression;
        Print(Expr expression, int line, int column) { super(line, column); this.expression = expression; }
    }
    static final class If extends Stmt {
        final Expr condition; final Block thenBlock, elseBlock;
        If(Expr condition, Block thenBlock, Block elseBlock, int line, int column) {
            super(line, column); this.condition = condition; this.thenBlock = thenBlock; this.elseBlock = elseBlock;
        }
    }
    static final class While extends Stmt {
        final Expr condition; final Block body;
        While(Expr condition, Block body, int line, int column) { super(line, column); this.condition = condition; this.body = body; }
    }
    abstract static class Expr extends Node { Expr(int line, int column) { super(line, column); } }
    static final class IntLiteral extends Expr {
        final int value;
        IntLiteral(int value, int line, int column) { super(line, column); this.value = value; }
    }
    static final class BoolLiteral extends Expr {
        final boolean value;
        BoolLiteral(boolean value, int line, int column) { super(line, column); this.value = value; }
    }
    static final class Variable extends Expr {
        final String name;
        Variable(String name, int line, int column) { super(line, column); this.name = name; }
    }
    static final class Unary extends Expr {
        final String operator; final Expr operand;
        Unary(String operator, Expr operand, int line, int column) { super(line, column); this.operator = operator; this.operand = operand; }
    }
    static final class Binary extends Expr {
        final Expr left, right; final String operator;
        Binary(Expr left, String operator, Expr right, int line, int column) {
            super(line, column); this.left = left; this.operator = operator; this.right = right;
        }
    }
}

/* ============================ PARSER =============================== */

final class ParseException extends RuntimeException {
    final Token token;
    ParseException(String message, Token token) { super(message); this.token = token; }
}

final class Parser {
    private final List<Token> tokens;
    private int current;
    Parser(List<Token> tokens) { this.tokens = tokens; }

    Ast.Program parseProgram() {
        List<Ast.Stmt> statements = new ArrayList<>();
        while (!check(TokenType.EOF)) statements.add(statement());
        return new Ast.Program(statements, 1, 1);
    }

    private Ast.Stmt statement() {
        if (match(TokenType.INT, TokenType.BOOL)) return declaration(previous());
        if (match(TokenType.IF)) return ifStatement(previous());
        if (match(TokenType.WHILE)) return whileStatement(previous());
        if (match(TokenType.PRINT)) return printStatement(previous());
        if (match(TokenType.LEFT_BRACE)) return block(previous());
        if (check(TokenType.IDENTIFIER)) return assignment();
        throw error(peek(), "esperado declaracao, atribuicao, print, if, while ou bloco");
    }

    private Ast.Stmt declaration(Token typeToken) {
        Token name = consume(TokenType.IDENTIFIER, "esperado identificador apos o tipo");
        Ast.Expr initializer = null;
        if (match(TokenType.ASSIGN)) initializer = expression();
        consume(TokenType.SEMICOLON, "esperado ';' ao final da declaracao");
        return new Ast.VarDecl(typeToken.lexeme, name.lexeme, initializer, name.line, name.column);
    }

    private Ast.Stmt assignment() {
        Token name = advance();
        consume(TokenType.ASSIGN, "esperado '=' apos o identificador");
        Ast.Expr value = expression();
        consume(TokenType.SEMICOLON, "esperado ';' ao final da atribuicao");
        return new Ast.Assign(name.lexeme, value, name.line, name.column);
    }

    private Ast.Stmt printStatement(Token keyword) {
        consume(TokenType.LEFT_PAREN, "esperado '(' apos print");
        Ast.Expr value = expression();
        consume(TokenType.RIGHT_PAREN, "esperado ')' apos a expressao de print");
        consume(TokenType.SEMICOLON, "esperado ';' ao final de print");
        return new Ast.Print(value, keyword.line, keyword.column);
    }

    private Ast.Stmt ifStatement(Token keyword) {
        consume(TokenType.LEFT_PAREN, "esperado '(' apos if");
        Ast.Expr condition = expression();
        consume(TokenType.RIGHT_PAREN, "esperado ')' apos a condicao de if");
        consume(TokenType.LEFT_BRACE, "esperado bloco '{...}' apos a condicao de if");
        Ast.Block thenBlock = block(previous());
        Ast.Block elseBlock = null;
        if (match(TokenType.ELSE)) {
            consume(TokenType.LEFT_BRACE, "esperado bloco '{...}' apos else");
            elseBlock = block(previous());
        }
        return new Ast.If(condition, thenBlock, elseBlock, keyword.line, keyword.column);
    }

    private Ast.Stmt whileStatement(Token keyword) {
        consume(TokenType.LEFT_PAREN, "esperado '(' apos while");
        Ast.Expr condition = expression();
        consume(TokenType.RIGHT_PAREN, "esperado ')' apos a condicao de while");
        consume(TokenType.LEFT_BRACE, "esperado bloco '{...}' apos a condicao de while");
        Ast.Block body = block(previous());
        return new Ast.While(condition, body, keyword.line, keyword.column);
    }

    private Ast.Block block(Token openingBrace) {
        List<Ast.Stmt> statements = new ArrayList<>();
        while (!check(TokenType.RIGHT_BRACE) && !check(TokenType.EOF)) statements.add(statement());
        consume(TokenType.RIGHT_BRACE, "esperado '}' para fechar o bloco");
        return new Ast.Block(statements, openingBrace.line, openingBrace.column);
    }

    private Ast.Expr expression() { return or(); }
    private Ast.Expr or() {
        Ast.Expr expr = and();
        while (match(TokenType.OR)) { Token op = previous(); Ast.Expr right = and(); expr = binary(expr, op, right); }
        return expr;
    }
    private Ast.Expr and() {
        Ast.Expr expr = equality();
        while (match(TokenType.AND)) { Token op = previous(); Ast.Expr right = equality(); expr = binary(expr, op, right); }
        return expr;
    }
    private Ast.Expr equality() {
        Ast.Expr expr = comparison();
        while (match(TokenType.EQUAL, TokenType.NOT_EQUAL)) { Token op = previous(); Ast.Expr right = comparison(); expr = binary(expr, op, right); }
        return expr;
    }
    private Ast.Expr comparison() {
        Ast.Expr expr = term();
        while (match(TokenType.LESS, TokenType.LESS_EQUAL, TokenType.GREATER, TokenType.GREATER_EQUAL)) {
            Token op = previous(); Ast.Expr right = term(); expr = binary(expr, op, right);
        }
        return expr;
    }
    private Ast.Expr term() {
        Ast.Expr expr = factor();
        while (match(TokenType.PLUS, TokenType.MINUS)) { Token op = previous(); Ast.Expr right = factor(); expr = binary(expr, op, right); }
        return expr;
    }
    private Ast.Expr factor() {
        Ast.Expr expr = unary();
        while (match(TokenType.STAR, TokenType.SLASH)) { Token op = previous(); Ast.Expr right = unary(); expr = binary(expr, op, right); }
        return expr;
    }
    private Ast.Expr unary() {
        if (match(TokenType.NOT, TokenType.MINUS)) {
            Token op = previous(); return new Ast.Unary(op.lexeme, unary(), op.line, op.column);
        }
        return primary();
    }
    private Ast.Expr primary() {
        if (match(TokenType.NUMBER)) {
            Token t = previous();
            try { return new Ast.IntLiteral(Integer.parseInt(t.lexeme), t.line, t.column); }
            catch (NumberFormatException ex) { throw error(t, "numero inteiro fora do intervalo permitido"); }
        }
        if (match(TokenType.TRUE)) { Token t = previous(); return new Ast.BoolLiteral(true, t.line, t.column); }
        if (match(TokenType.FALSE)) { Token t = previous(); return new Ast.BoolLiteral(false, t.line, t.column); }
        if (match(TokenType.IDENTIFIER)) { Token t = previous(); return new Ast.Variable(t.lexeme, t.line, t.column); }
        if (match(TokenType.LEFT_PAREN)) {
            Ast.Expr expr = expression();
            consume(TokenType.RIGHT_PAREN, "esperado ')' apos a expressao");
            return expr;
        }
        throw error(peek(), "esperada expressao");
    }

    private Ast.Binary binary(Ast.Expr left, Token operator, Ast.Expr right) {
        return new Ast.Binary(left, operator.lexeme, right, operator.line, operator.column);
    }
    private boolean match(TokenType... types) {
        for (TokenType type : types) if (check(type)) { advance(); return true; }
        return false;
    }
    private Token consume(TokenType type, String message) {
        if (check(type)) return advance();
        throw error(peek(), message);
    }
    private boolean check(TokenType type) { return peek().type == type; }
    private Token advance() { if (!check(TokenType.EOF)) current++; return previous(); }
    private boolean atEnd() { return check(TokenType.EOF); }
    private Token peek() { return tokens.get(current); }
    private Token previous() { return tokens.get(current - 1); }
    private ParseException error(Token token, String message) { return new ParseException(message, token); }
}

/* ============================ SEMANTICA ============================ */

enum ValueType { INT, BOOL, ERROR }

final class VariableSymbol {
    final String name;
    final ValueType type;
    final String scopeName;
    final int depth;
    final int line;
    VariableSymbol(String name, ValueType type, String scopeName, int depth, int line) {
        this.name = name; this.type = type; this.scopeName = scopeName; this.depth = depth; this.line = line;
    }
}

final class SemanticAnalyzer {
    private static final class Scope {
        final String name;
        final int depth;
        final Scope parent;
        final Map<String, VariableSymbol> entries = new LinkedHashMap<>();
        Scope(String name, int depth, Scope parent) { this.name = name; this.depth = depth; this.parent = parent; }
    }

    private Scope currentScope;
    private int nextScope = 1;
    private final List<VariableSymbol> symbols = new ArrayList<>();
    private final List<String> errors = new ArrayList<>();

    void analyze(Ast.Program program) {
        currentScope = new Scope("global", 0, null);
        for (Ast.Stmt stmt : program.statements) analyzeStatement(stmt);
    }
    List<VariableSymbol> symbols() { return symbols; }
    List<String> errors() { return errors; }

    private void analyzeStatement(Ast.Stmt stmt) {
        if (stmt instanceof Ast.VarDecl d) {
            ValueType type = declaredType(d.declaredType);
            if (currentScope.entries.containsKey(d.name)) {
                error(d, "variavel '" + d.name + "' ja foi declarada neste escopo");
            } else {
                VariableSymbol symbol = new VariableSymbol(d.name, type, currentScope.name, currentScope.depth, d.line);
                currentScope.entries.put(d.name, symbol);
                symbols.add(symbol);
            }
            if (d.initializer != null) {
                ValueType actual = expressionType(d.initializer);
                checkAssignmentType(type, actual, d.initializer, "inicializacao de '" + d.name + "'");
            }
        } else if (stmt instanceof Ast.Assign a) {
            VariableSymbol symbol = resolve(a.name);
            ValueType actual = expressionType(a.value);
            if (symbol == null) error(a, "variavel '" + a.name + "' nao declarada");
            else checkAssignmentType(symbol.type, actual, a, "atribuicao em '" + a.name + "'");
        } else if (stmt instanceof Ast.Print p) {
            expressionType(p.expression);
        } else if (stmt instanceof Ast.If i) {
            requireBoolean(expressionType(i.condition), i.condition, "a condicao de if deve ser bool");
            analyzeBlock(i.thenBlock);
            if (i.elseBlock != null) analyzeBlock(i.elseBlock);
        } else if (stmt instanceof Ast.While w) {
            requireBoolean(expressionType(w.condition), w.condition, "a condicao de while deve ser bool");
            analyzeBlock(w.body);
        } else if (stmt instanceof Ast.Block b) {
            analyzeBlock(b);
        }
    }

    private void analyzeBlock(Ast.Block block) {
        Scope previous = currentScope;
        currentScope = new Scope("bloco-" + nextScope++, previous.depth + 1, previous);
        for (Ast.Stmt stmt : block.statements) analyzeStatement(stmt);
        currentScope = previous;
    }

    private ValueType expressionType(Ast.Expr expr) {
        if (expr instanceof Ast.IntLiteral) return ValueType.INT;
        if (expr instanceof Ast.BoolLiteral) return ValueType.BOOL;
        if (expr instanceof Ast.Variable v) {
            VariableSymbol symbol = resolve(v.name);
            if (symbol == null) {
                error(v, "variavel '" + v.name + "' nao declarada");
                return ValueType.ERROR;
            }
            return symbol.type;
        }
        if (expr instanceof Ast.Unary u) {
            ValueType operand = expressionType(u.operand);
            if (operand == ValueType.ERROR) return ValueType.ERROR;
            if (u.operator.equals("-") && operand != ValueType.INT) {
                error(u, "operador '-' exige operando int"); return ValueType.ERROR;
            }
            if (u.operator.equals("!") && operand != ValueType.BOOL) {
                error(u, "operador '!' exige operando bool"); return ValueType.ERROR;
            }
            return u.operator.equals("!") ? ValueType.BOOL : ValueType.INT;
        }
        if (expr instanceof Ast.Binary b) {
            ValueType left = expressionType(b.left);
            ValueType right = expressionType(b.right);
            if (left == ValueType.ERROR || right == ValueType.ERROR) return ValueType.ERROR;
            return binaryType(b, left, right);
        }
        return ValueType.ERROR;
    }

    private ValueType binaryType(Ast.Binary b, ValueType left, ValueType right) {
        String op = b.operator;
        if (op.equals("+") || op.equals("-") || op.equals("*") || op.equals("/")) {
            if (left != ValueType.INT || right != ValueType.INT) {
                error(b, "operador '" + op + "' exige dois operandos int"); return ValueType.ERROR;
            }
            return ValueType.INT;
        }
        if (op.equals("<") || op.equals("<=") || op.equals(">") || op.equals(">=")) {
            if (left != ValueType.INT || right != ValueType.INT) {
                error(b, "operador '" + op + "' exige dois operandos int"); return ValueType.ERROR;
            }
            return ValueType.BOOL;
        }
        if (op.equals("&&") || op.equals("||")) {
            if (left != ValueType.BOOL || right != ValueType.BOOL) {
                error(b, "operador '" + op + "' exige dois operandos bool"); return ValueType.ERROR;
            }
            return ValueType.BOOL;
        }
        if (op.equals("==") || op.equals("!=")) {
            if (left != right) {
                error(b, "operador '" + op + "' exige operandos do mesmo tipo"); return ValueType.ERROR;
            }
            return ValueType.BOOL;
        }
        return ValueType.ERROR;
    }

    private void checkAssignmentType(ValueType expected, ValueType actual, Ast.Node node, String context) {
        if (actual != ValueType.ERROR && expected != actual)
            error(node, "tipo incompativel em " + context + ": esperado " + expected.name().toLowerCase() + ", recebido " + actual.name().toLowerCase());
    }
    private void requireBoolean(ValueType actual, Ast.Node node, String message) {
        if (actual != ValueType.ERROR && actual != ValueType.BOOL) error(node, message);
    }
    private ValueType declaredType(String text) { return text.equals("int") ? ValueType.INT : ValueType.BOOL; }
    private VariableSymbol resolve(String name) {
        for (Scope scope = currentScope; scope != null; scope = scope.parent) {
            VariableSymbol symbol = scope.entries.get(name);
            if (symbol != null) return symbol;
        }
        return null;
    }
    private void error(Ast.Node node, String message) {
        errors.add("[ERRO SEMANTICO] Linha " + node.line + ", coluna " + node.column + ": " + message);
    }
}

/* =========================== AST PRINTER =========================== */

final class AstPrinter {
    private AstPrinter() {}
    static String print(Ast.Program program) {
        StringBuilder out = new StringBuilder("Programa\n");
        for (Ast.Stmt stmt : program.statements) statement(stmt, out, 1);
        return out.toString();
    }
    private static void statement(Ast.Stmt s, StringBuilder out, int depth) {
        if (s instanceof Ast.VarDecl d) {
            line(out, depth, "Declaracao " + d.declaredType + " " + d.name + pos(d));
            if (d.initializer != null) expression(d.initializer, out, depth + 1);
        } else if (s instanceof Ast.Assign a) {
            line(out, depth, "Atribuicao " + a.name + pos(a)); expression(a.value, out, depth + 1);
        } else if (s instanceof Ast.Print p) {
            line(out, depth, "Print" + pos(p)); expression(p.expression, out, depth + 1);
        } else if (s instanceof Ast.If i) {
            line(out, depth, "If" + pos(i));
            line(out, depth + 1, "Condicao"); expression(i.condition, out, depth + 2);
            line(out, depth + 1, "Then"); statement(i.thenBlock, out, depth + 2);
            if (i.elseBlock != null) { line(out, depth + 1, "Else"); statement(i.elseBlock, out, depth + 2); }
        } else if (s instanceof Ast.While w) {
            line(out, depth, "While" + pos(w));
            line(out, depth + 1, "Condicao"); expression(w.condition, out, depth + 2);
            line(out, depth + 1, "Corpo"); statement(w.body, out, depth + 2);
        } else if (s instanceof Ast.Block b) {
            line(out, depth, "Bloco" + pos(b));
            for (Ast.Stmt child : b.statements) statement(child, out, depth + 1);
        }
    }
    private static void expression(Ast.Expr e, StringBuilder out, int depth) {
        if (e instanceof Ast.IntLiteral n) line(out, depth, "Inteiro " + n.value + pos(n));
        else if (e instanceof Ast.BoolLiteral b) line(out, depth, "Booleano " + b.value + pos(b));
        else if (e instanceof Ast.Variable v) line(out, depth, "Variavel " + v.name + pos(v));
        else if (e instanceof Ast.Unary u) { line(out, depth, "Unario '" + u.operator + "'" + pos(u)); expression(u.operand, out, depth + 1); }
        else if (e instanceof Ast.Binary b) {
            line(out, depth, "Binario '" + b.operator + "'" + pos(b));
            expression(b.left, out, depth + 1); expression(b.right, out, depth + 1);
        }
    }
    private static String pos(Ast.Node n) { return " [" + n.line + ":" + n.column + "]"; }
    private static void line(StringBuilder out, int depth, String value) {
        out.append("  ".repeat(Math.max(0, depth))).append(value).append('\n');
    }
}
