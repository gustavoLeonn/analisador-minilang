package mini.compiler;

import java_cup.runtime.Symbol;

%%
%public
%class LexerCup
%unicode
%cup
%line
%column

%{
    private Symbol token(int type) {
        return new Symbol(type, yyline + 1, yycolumn + 1);
    }

    private Symbol token(int type, Object value) {
        return new Symbol(type, yyline + 1, yycolumn + 1, value);
    }
%}

LineTerminator = \r\n|\r|\n
WhiteSpace = [ \t\f]|{LineTerminator}
Identifier = [a-zA-Z_][a-zA-Z0-9_]*
Integer = [0-9]+

%%

"int"       { return token(sym.INT); }
"bool"      { return token(sym.BOOL); }
"if"        { return token(sym.IF); }
"else"      { return token(sym.ELSE); }
"while"     { return token(sym.WHILE); }
"print"     { return token(sym.PRINT); }
"true"      { return token(sym.TRUE); }
"false"     { return token(sym.FALSE); }

{Integer}   { return token(sym.NUMBER, Integer.valueOf(yytext())); }
{Identifier} { return token(sym.IDENTIFIER, yytext()); }

"+"         { return token(sym.PLUS); }
"-"         { return token(sym.MINUS); }
"*"         { return token(sym.STAR); }
"/"         { return token(sym.SLASH); }
"="         { return token(sym.ASSIGN); }
"=="        { return token(sym.EQUAL); }
"!="        { return token(sym.NOT_EQUAL); }
"<="        { return token(sym.LESS_EQUAL); }
">="        { return token(sym.GREATER_EQUAL); }
"<"         { return token(sym.LESS); }
">"         { return token(sym.GREATER); }
"&&"        { return token(sym.AND); }
"||"        { return token(sym.OR); }
"!"         { return token(sym.NOT); }
"("         { return token(sym.LEFT_PAREN); }
")"         { return token(sym.RIGHT_PAREN); }
"{"         { return token(sym.LEFT_BRACE); }
"}"         { return token(sym.RIGHT_BRACE); }
";"         { return token(sym.SEMICOLON); }

"//"[^\r\n]* { /* comentario de linha: ignorar */ }
{WhiteSpace}+ { /* espacos e quebras de linha: ignorar */ }

[^] {
    throw new RuntimeException("Erro lexico na linha " + (yyline + 1)
        + ", coluna " + (yycolumn + 1) + ": caractere nao reconhecido '" + yytext() + "'");
}
