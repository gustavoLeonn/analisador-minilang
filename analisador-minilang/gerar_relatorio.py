from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import getSampleStyleSheet, ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (
    SimpleDocTemplate, Paragraph, Spacer, Table, TableStyle, PageBreak,
    Preformatted, KeepTogether, HRFlowable
)
from reportlab.lib.colors import HexColor
from datetime import date
from html import escape
import os
from pathlib import Path

ROOT = Path(__file__).resolve().parent
OUT = ROOT / "Relatorio.pdf"

FONT_DIRS = [
    Path(os.environ.get("WINDIR", r"C:\Windows")) / "Fonts",
    Path("/usr/share/fonts/truetype/dejavu"),
    Path("/System/Library/Fonts/Supplemental"),
]


def find_font(*names):
    for directory in FONT_DIRS:
        for name in names:
            candidate = directory / name
            if candidate.is_file():
                return str(candidate)
    raise FileNotFoundError("Fonte TrueType necessaria nao encontrada: " + ", ".join(names))


pdfmetrics.registerFont(TTFont("DejaVu", find_font("arial.ttf", "DejaVuSans.ttf", "Arial.ttf")))
pdfmetrics.registerFont(TTFont("DejaVu-Bold", find_font("arialbd.ttf", "DejaVuSans-Bold.ttf", "Arial Bold.ttf")))
pdfmetrics.registerFont(TTFont("DejaVuMono", find_font("consola.ttf", "DejaVuSansMono.ttf", "Menlo.ttc")))
pdfmetrics.registerFontFamily("DejaVu", normal="DejaVu", bold="DejaVu-Bold", italic="DejaVu", boldItalic="DejaVu-Bold")

NAVY = HexColor("#18364A")
BLUE = HexColor("#2E6F89")
PALE = HexColor("#EAF2F5")
PALE2 = HexColor("#F5F8FA")
TEXT = HexColor("#202A30")
MUTED = HexColor("#5D6B73")
BORDER = HexColor("#C7D5DC")

styles = getSampleStyleSheet()
styles.add(ParagraphStyle(name="CoverTitle", fontName="DejaVu-Bold", fontSize=26, leading=32, textColor=NAVY, spaceAfter=10, alignment=TA_CENTER))
styles.add(ParagraphStyle(name="CoverSub", fontName="DejaVu", fontSize=12, leading=18, textColor=MUTED, alignment=TA_CENTER, spaceAfter=8))
styles.add(ParagraphStyle(name="H1x", fontName="DejaVu-Bold", fontSize=16, leading=20, textColor=NAVY, spaceBefore=7, spaceAfter=8, keepWithNext=True))
styles.add(ParagraphStyle(name="H2x", fontName="DejaVu-Bold", fontSize=11.5, leading=15, textColor=BLUE, spaceBefore=8, spaceAfter=5, keepWithNext=True))
styles.add(ParagraphStyle(name="Bodyx", fontName="DejaVu", fontSize=9.1, leading=13.2, textColor=TEXT, spaceAfter=6))
styles.add(ParagraphStyle(name="Smallx", fontName="DejaVu", fontSize=8, leading=11, textColor=MUTED, spaceAfter=4))
styles.add(ParagraphStyle(name="TableHeadx", fontName="DejaVu-Bold", fontSize=8.2, leading=10, textColor=colors.white))
styles.add(ParagraphStyle(name="TableCellx", fontName="DejaVu", fontSize=8, leading=10.5, textColor=TEXT))
styles.add(ParagraphStyle(name="CodeTitlex", fontName="DejaVu-Bold", fontSize=8.2, leading=10, textColor=BLUE, spaceBefore=5, spaceAfter=3))
styles.add(ParagraphStyle(name="Calloutx", fontName="DejaVu", fontSize=8.4, leading=12, textColor=NAVY, backColor=PALE, borderColor=BORDER, borderWidth=0.6, borderPadding=7, spaceBefore=5, spaceAfter=8))
code_style = ParagraphStyle(name="Codex", fontName="DejaVuMono", fontSize=7.2, leading=9.3, textColor=TEXT, backColor=PALE2, borderColor=BORDER, borderWidth=0.5, borderPadding=6, spaceBefore=3, spaceAfter=7)

ACCENTS = [
    ("LEXICO", "LÉXICO"), ("SINTATICO", "SINTÁTICO"), ("SEMANTICO", "SEMÂNTICO"),
    ("ARVORE", "ÁRVORE"), ("GRAMATICA", "GRAMÁTICA"),
    ("CONCLUSAO", "CONCLUSÃO"), ("REFERENCIAS", "REFERÊNCIAS"),
    ("Implementacao", "Implementação"), ("implementacao", "implementação"),
    ("Execucao", "Execução"), ("execucao", "execução"),
    ("Conclusao", "Conclusão"), ("conclusao", "conclusão"),
    ("Referencias", "Referências"), ("referencias", "referências"),
    ("Teoricos", "Teóricos"), ("teoricos", "teóricos"),
    ("Computacao", "Computação"), ("computacao", "computação"),
    ("Academico", "Acadêmico"), ("academico", "acadêmico"),
    ("Relatorio", "Relatório"), ("relatorio", "relatório"),
    ("Especificacao", "Especificação"), ("especificacao", "especificação"),
    ("Especificacoes", "Especificações"), ("especificacoes", "especificações"),
    ("Analise", "Análise"), ("analise", "análise"),
    ("Sintatica", "Sintática"), ("sintatica", "sintática"),
    ("Sintatico", "Sintático"), ("sintatico", "sintático"),
    ("Semantica", "Semântica"), ("semantica", "semântica"),
    ("Semantico", "Semântico"), ("semantico", "semântico"),
    ("Semanticos", "Semânticos"), ("semanticos", "semânticos"),
    ("Lexico", "Léxico"), ("lexico", "léxico"),
    ("Arvore", "Árvore"), ("arvore", "árvore"),
    ("Gramatica", "Gramática"), ("gramatica", "gramática"),
    ("Codigo", "Código"), ("codigo", "código"),
    ("logicas", "lógicas"), ("logica", "lógica"),
    ("declaracoes", "declarações"), ("declaracao", "declaração"),
    ("atribuicoes", "atribuições"), ("atribuicao", "atribuição"),
    ("expressoes", "expressões"), ("expressao", "expressão"),
    ("repeticao", "repetição"), ("simbolos", "símbolos"),
    ("producao", "produção"), ("producoes", "produções"),
    ("nao", "não"), ("Nao", "Não"),
    ("variaveis", "variáveis"), ("incompativeis", "incompatíveis"),
    ("variavel", "variável"), ("niveis", "níveis"),
    ("compativel", "compatível"), ("compativeis", "compatíveis"),
    ("numero", "número"), ("Numeros", "Números"), ("numeros", "números"),
    ("execucao", "execução"), ("geracao", "geração"),
    ("evolucao", "evolução"), ("construida", "construída"),
    ("tabulacoes", "tabulações"), ("comentarios", "comentários"),
    ("versao", "versão"), ("condicao", "condição"),
    ("inicializacao", "inicialização"), ("comparacao", "comparação"),
    ("Aritmetica", "Aritmética"), ("aritmetica", "aritmética"),
    ("aritmeticas", "aritméticas"),
    ("verificacao", "verificação"), ("construcao", "construção"),
    ("posicao", "posição"), ("integracao", "integração"),
    ("Observacao", "Observação"), ("Comparacao", "Comparação"),
    ("Logicos", "Lógicos"), ("logicos", "lógicos"),
    ("Producao", "Produção"),
    ("Producoes", "Produções"), ("Simbolos", "Símbolos"),
    ("Precedencia", "Precedência"), ("aritmeticos", "aritméticos"),
    ("sequencia", "sequência"), ("classicas", "clássicas"),
    ("apresentacao", "apresentação"),
    ("saida", "saída"), ("referencia", "referência"),
    ("ja", "já"), ("simbolo", "símbolo"),
    ("tecnico", "técnico"),
    ("valido", "válido"), ("validos", "válidos"),
    ("invalido", "inválido"), ("invalidos", "inválidos"),
    ("padrao", "padrão"), ("associatividade", "associatividade"),
    ("lingua", "língua"),
]


def P(text, style="Bodyx"):
    for source, replacement in ACCENTS:
        text = text.replace(source, replacement)
    return Paragraph(escape(text), styles[style])

def code(text):
    return Preformatted(text.strip("\n"), code_style)

def table(data, widths, header=True):
    t = Table(data, colWidths=widths, repeatRows=1 if header else 0, hAlign="LEFT")
    cmds = [
        ("GRID", (0,0), (-1,-1), 0.45, BORDER),
        ("VALIGN", (0,0), (-1,-1), "TOP"),
        ("LEFTPADDING", (0,0), (-1,-1), 6),
        ("RIGHTPADDING", (0,0), (-1,-1), 6),
        ("TOPPADDING", (0,0), (-1,-1), 5),
        ("BOTTOMPADDING", (0,0), (-1,-1), 5),
    ]
    if header:
        cmds += [("BACKGROUND", (0,0), (-1,0), NAVY), ("TEXTCOLOR", (0,0), (-1,0), colors.white)]
        if len(data) > 1:
            cmds += [("ROWBACKGROUNDS", (0,1), (-1,-1), [colors.white, PALE2])]
    t.setStyle(TableStyle(cmds))
    return t


def footer(canvas, doc):
    canvas.saveState()
    w, h = A4
    if doc.page > 1:
        canvas.setStrokeColor(BORDER)
        canvas.setLineWidth(0.5)
        canvas.line(18*mm, h-14*mm, w-18*mm, h-14*mm)
        canvas.setFont("DejaVu", 7.4)
        canvas.setFillColor(MUTED)
        canvas.drawString(18*mm, h-10.5*mm, "MINILANG - ANALISADOR LÉXICO, SINTÁTICO E SEMÂNTICO")
    canvas.setStrokeColor(BORDER)
    canvas.setLineWidth(0.5)
    canvas.line(18*mm, 14*mm, w-18*mm, 14*mm)
    canvas.setFont("DejaVu", 7.4)
    canvas.setFillColor(MUTED)
    canvas.drawString(18*mm, 9*mm, "Aspectos Teóricos da Computação")
    canvas.drawRightString(w-18*mm, 9*mm, str(doc.page))
    canvas.restoreState()


doc = SimpleDocTemplate(
    str(OUT), pagesize=A4,
    rightMargin=19*mm, leftMargin=19*mm,
    topMargin=21*mm, bottomMargin=20*mm,
    title="Analisador sintatico e semantico - MiniLang",
    author="Relatorio academico",
    subject="Trabalho de compiladores - Java, JFlex e Java CUP"
)
story = []

# CAPA
story += [Spacer(1, 24*mm), P("ANALISADOR LÉXICO,\nSINTÁTICO E SEMÂNTICO", "CoverTitle"),
          P("MiniLang - Java, JFlex e Java CUP", "CoverSub"), Spacer(1, 10*mm),
          HRFlowable(width="45%", thickness=1.4, color=BLUE, hAlign="CENTER"), Spacer(1, 14*mm)]
meta = [
    [P("Disciplina", "TableHeadx"), P("Aspectos Teoricos da Computacao", "TableCellx")],
    [P("Trabalho", "TableHeadx"), P("Analisador lexico, sintatico e semantico", "TableCellx")],
    [P("Linguagem", "TableHeadx"), P("MiniLang", "TableCellx")],
    [P("Tecnologias", "TableHeadx"), P("Java 17+, JFlex 1.9.1 e Java CUP 11b", "TableCellx")],
    [P("Data", "TableHeadx"), P(date.today().strftime("%d/%m/%Y"), "TableCellx")],
]
mt = Table(meta, colWidths=[35*mm, 95*mm], hAlign="CENTER")
mt.setStyle(TableStyle([
    ("BACKGROUND", (0,0), (0,-1), NAVY), ("BACKGROUND", (1,0), (1,-1), PALE2),
    ("GRID", (0,0), (-1,-1), 0.5, BORDER), ("VALIGN", (0,0), (-1,-1), "MIDDLE"),
    ("LEFTPADDING", (0,0), (-1,-1), 9), ("RIGHTPADDING", (0,0), (-1,-1), 9),
    ("TOPPADDING", (0,0), (-1,-1), 8), ("BOTTOMPADDING", (0,0), (-1,-1), 8),
]))
story += [mt, Spacer(1, 23*mm), P("Relatorio tecnico do front-end de um compilador: especificacao da linguagem, gramatica livre de contexto, arvore sintatica, tabela de simbolos e verificacoes semanticas.", "CoverSub"), PageBreak()]

# 1 CONTEXTO
story += [P("1. Objetivo e evolução do projeto", "H1x"),
          P("A atividade pede que o analisador anterior seja ampliado com analise sintatica e semantica. Este projeto define a MiniLang para demonstrar as etapas de um front-end de compilador: reconhecer tokens, validar a estrutura do codigo, construir uma arvore sintatica abstrata (AST) e aplicar regras semanticas."),
          P("A MiniLang permite declaracoes, atribuicoes, expressoes aritmeticas e logicas, comandos condicionais, repeticao e blocos. O pacote inclui uma versao autonoma executavel e especificacoes JFlex/Java CUP com scripts de geracao; a execucao da rota gerada depende dos JARs externos descritos em tools/DEPENDENCIAS.txt."),
          P("1.1 Fluxo geral", "H2x"),
          code("Código-fonte\n    |\n    v\nAnalisador léxico  -> tokens com linha/coluna\n    |\n    v\nAnalisador sintático -> AST (árvore sintática abstrata)\n    |\n    v\nAnalisador semântico -> escopos + tabela de símbolos + tipos\n    |\n    v\nRelatório de erros e resultado final"),
          P("A AST representa a estrutura reconhecida sem manter pontuacao desnecessaria. A verificacao semantica percorre essa arvore e consulta a tabela de simbolos para resolver identificadores e conferir tipos."),
          P("1.2 Exemplo de programa", "H2x"),
          code("int idade = 20;\nint pontos;\nbool ativo = true;\npontos = idade + 2 * 3;\n\nif (pontos >= 26 && ativo) {\n    bool aprovado = true;\n    print(pontos);\n} else {\n    print(0);\n}\n\nwhile (idade > 18) {\n    idade = idade - 1;\n}"),
          P("O analisador reconhece a sintaxe desse exemplo e verifica os usos de idade, pontos, ativo e aprovado. O programa nao executa as operacoes: seu papel e reconhecer a estrutura e verificar regras semanticas."), PageBreak()]

# 2 LANGUAGE / LEXICAL
story += [P("2. Especificacao da MiniLang", "H1x"),
          P("2.1 Elementos lexicos", "H2x"),
          P("A linguagem usa identificadores ASCII, inteiros decimais e palavras reservadas. Espacos, tabulacoes, quebras de linha e comentarios de linha iniciados por // sao ignorados pelo scanner."),
          table([
              [P("Token", "TableHeadx"), P("Padrao / exemplos", "TableHeadx"), P("Observacao", "TableHeadx")],
              [P("Palavras reservadas", "TableCellx"), P("int, bool, if, else, while, print, true, false", "TableCellx"), P("Reconhecidas antes do identificador", "TableCellx")],
              [P("IDENTIFIER", "TableCellx"), P("[a-zA-Z_][a-zA-Z0-9_]*", "TableCellx"), P("Ex.: idade, pontos, _aux2", "TableCellx")],
              [P("NUMBER", "TableCellx"), P("[0-9]+", "TableCellx"), P("Inteiros", "TableCellx")],
              [P("Operadores aritmeticos", "TableCellx"), P("+ - * /", "TableCellx"), P("Operandos int", "TableCellx")],
              [P("Operadores relacionais", "TableCellx"), P("== != < <= > >=", "TableCellx"), P("Comparacao", "TableCellx")],
              [P("Operadores logicos", "TableCellx"), P("&& || !", "TableCellx"), P("Valores bool", "TableCellx")],
              [P("Delimitadores", "TableCellx"), P("( ) { } ;", "TableCellx"), P("Agrupamento, blocos e fim de comando", "TableCellx")],
          ], [42*mm, 68*mm, 54*mm]),
          P("2.2 Sintaxe dos comandos", "H2x"),
          code("declaracao  := tipo IDENTIFIER [ '=' expressao ] ';'\ntipo        := 'int' | 'bool'\natribuicao  := IDENTIFIER '=' expressao ';'\nprint       := 'print' '(' expressao ')' ';'\nif          := 'if' '(' expressao ')' bloco [ 'else' bloco ]\nwhile       := 'while' '(' expressao ')' bloco\nbloco       := '{' comando* '}'"),
          P("As chaves criam um escopo local. O else e opcional, mas os corpos de if, else e while devem ser blocos entre chaves."),
          P("2.3 Precedencia dos operadores", "H2x"),
          table([
              [P("Nivel (menor para maior)", "TableHeadx"), P("Operadores", "TableHeadx"), P("Associatividade", "TableHeadx")],
              [P("1", "TableCellx"), P("||", "TableCellx"), P("Esquerda", "TableCellx")],
              [P("2", "TableCellx"), P("&&", "TableCellx"), P("Esquerda", "TableCellx")],
              [P("3", "TableCellx"), P("== !=", "TableCellx"), P("Esquerda", "TableCellx")],
              [P("4", "TableCellx"), P("< <= > >=", "TableCellx"), P("Esquerda", "TableCellx")],
              [P("5", "TableCellx"), P("+ -", "TableCellx"), P("Esquerda", "TableCellx")],
              [P("6", "TableCellx"), P("* /", "TableCellx"), P("Esquerda", "TableCellx")],
              [P("7", "TableCellx"), P("! - (unarios)", "TableCellx"), P("Direita", "TableCellx")],
          ], [55*mm, 55*mm, 54*mm]), PageBreak()]

# 3 GLC
story += [P("3. Gramatica livre de contexto (GLC)", "H1x"),
          P("A gramatica abaixo define a estrutura dos programas MiniLang. O simbolo inicial e Programa; epsilon representa uma lista de comandos vazia. A hierarquia dos nao-terminais de expressao codifica a precedencia dos operadores e evita ambiguidades comuns em expressoes mistas."),
          P("3.1 Producoes dos comandos", "H2x"),
          code("Programa -> Lista\nLista -> Comando Lista | epsilon\n\nComando -> Declaracao ';'\n         | Atribuicao ';'\n         | print '(' Expressao ')' ';'\n         | if '(' Expressao ')' Bloco\n         | if '(' Expressao ')' Bloco else Bloco\n         | while '(' Expressao ')' Bloco\n         | Bloco\n\nDeclaracao -> Tipo IDENTIFIER\n            | Tipo IDENTIFIER '=' Expressao\nTipo -> int | bool\nAtribuicao -> IDENTIFIER '=' Expressao\nBloco -> '{' Lista '}'"),
          P("3.2 Producoes das expressoes", "H2x"),
          code("Expressao -> Ou\nOu -> Ou '||' E | E\nE -> E '&&' Igualdade | Igualdade\nIgualdade -> Igualdade '==' Relacional\n           | Igualdade '!=' Relacional\n           | Relacional\nRelacional -> Relacional '<' Soma\n            | Relacional '<=' Soma\n            | Relacional '>' Soma\n            | Relacional '>=' Soma\n            | Soma\nSoma -> Soma '+' Produto | Soma '-' Produto | Produto\nProduto -> Produto '*' Unaria | Produto '/' Unaria | Unaria\nUnaria -> '!' Unaria | '-' Unaria | Primaria\nPrimaria -> NUMBER | true | false | IDENTIFIER\n          | '(' Expressao ')'"),
          P("3.3 Simbolos da gramatica", "H2x"),
          P("Terminais incluem palavras reservadas, identificadores, numeros, operadores e delimitadores. Nao-terminais incluem Programa, Lista, Comando, Tipo, Declaracao, Atribuicao, Bloco e os niveis de expressao Ou, E, Igualdade, Relacional, Soma, Produto, Unaria e Primaria."),
          P("A especificacao completa tambem esta em spec/gramatica.txt. O arquivo spec/MiniLang.cup registra a mesma hierarquia de producoes em Java CUP e inclui acoes para construir os nos da AST."), PageBreak()]

# 4 SEMANTICS
story += [P("4. Arvore sintatica e analise semantica", "H1x"),
          P("4.1 Arvore sintatica abstrata", "H2x"),
          P("A AST é construída a partir das produções da gramática. Os nós representam declarações, atribuições, comandos, blocos, literais, variáveis e operadores. Cada nó mantém linha e coluna para que erros possam ser associados a uma posição do código-fonte."),
          code("Programa\n  Declaracao int idade [2:5]\n    Inteiro 20 [2:13]\n  Declaracao int pontos [3:5]\n  Atribuicao pontos [6:1]\n    Binario '+' [6:16]\n      Variavel idade [6:10]\n      Binario '*' [6:20]\n        Inteiro 2 [6:18]\n        Inteiro 3 [6:22]\n  If [8:1]\n    Condicao\n      Binario '&&' [8:18]\n        Binario '>=' [8:12]\n          Variavel pontos [8:5]\n          Inteiro 26 [8:15]\n        Variavel ativo [8:21]"),
          P("O exemplo mostra a precedencia: a arvore posiciona a multiplicacao como subarvore do operador de soma. A expressao logica tambem e representada como uma arvore de operadores."),
          P("4.2 Tabela de simbolos e escopos", "H2x"),
          P("A tabela registra nome, tipo, identificador do escopo, nivel de aninhamento e linha da declaracao. O escopo global contem as declaracoes do programa. Cada bloco cria um escopo filho. A busca de nomes comeca no escopo atual e segue para os pais, permitindo sombreamento de variaveis externas. Uma variavel declarada em um bloco nao pode ser usada depois que esse bloco termina."),
          table([
              [P("Nome", "TableHeadx"), P("Tipo", "TableHeadx"), P("Escopo", "TableHeadx"), P("Nivel", "TableHeadx"), P("Linha", "TableHeadx")],
              [P("idade", "TableCellx"), P("INT", "TableCellx"), P("global", "TableCellx"), P("0", "TableCellx"), P("2", "TableCellx")],
              [P("pontos", "TableCellx"), P("INT", "TableCellx"), P("global", "TableCellx"), P("0", "TableCellx"), P("3", "TableCellx")],
              [P("ativo", "TableCellx"), P("BOOL", "TableCellx"), P("global", "TableCellx"), P("0", "TableCellx"), P("4", "TableCellx")],
              [P("aprovado", "TableCellx"), P("BOOL", "TableCellx"), P("bloco-1", "TableCellx"), P("1", "TableCellx"), P("9", "TableCellx")],
          ], [36*mm, 30*mm, 42*mm, 27*mm, 29*mm]),
          P("4.3 Regras semanticas", "H2x"),
          table([
              [P("Regra", "TableHeadx"), P("Verificacao", "TableHeadx")],
              [P("Declaracao", "TableCellx"), P("Nao permite repetir o mesmo nome dentro do escopo atual.", "TableCellx")],
              [P("Uso de variavel", "TableCellx"), P("Toda variavel usada deve existir no escopo atual ou em um escopo pai.", "TableCellx")],
              [P("Atribuicao", "TableCellx"), P("O tipo da expressao deve ser igual ao tipo da variavel.", "TableCellx")],
              [P("Aritmetica", "TableCellx"), P("+, -, *, / exigem dois operandos int e produzem int.", "TableCellx")],
              [P("Comparacao", "TableCellx"), P("<, <=, >, >= exigem int e produzem bool; == e != comparam tipos iguais.", "TableCellx")],
              [P("Logica", "TableCellx"), P("&& e || exigem bool; ! exige bool. Resultado bool.", "TableCellx")],
              [P("Condicao", "TableCellx"), P("A expressao de if e while deve ser bool.", "TableCellx")],
          ], [39*mm, 125*mm]), PageBreak()]

# 5 IMPLEMENTATION AND ERRORS
story += [P("5. Implementacao e tratamento de erros", "H1x"),
          P("5.1 Arquivos do projeto", "H2x"),
          table([
              [P("Arquivo", "TableHeadx"), P("Responsabilidade", "TableHeadx")],
              [P("src/mini/compiler/MiniCompiler.java", "TableCellx"), P("Versao executavel autonoma: scanner, parser, AST, impressao da AST e analise semantica.", "TableCellx")],
              [P("spec/MiniLang.flex", "TableCellx"), P("Especificacao JFlex do scanner, com tokens e posicoes.", "TableCellx")],
              [P("spec/MiniLang.cup", "TableCellx"), P("Gramatica Java CUP e acoes de construcao da AST.", "TableCellx")],
              [P("src/mini/compiler/GeneratedEntry.java", "TableCellx"), P("Entrada alternativa usada depois da geracao de LexerCup, parser e sym.", "TableCellx")],
              [P("exemplos/", "TableCellx"), P("Programas validos e casos que demonstram erros lexicos, sintaticos, semanticos e de escopo.", "TableCellx")],
              [P("run.bat / run.sh", "TableCellx"), P("Compilacao e execucao da versao autonoma.", "TableCellx")],
              [P("gerar.bat / gerar.sh", "TableCellx"), P("Geracao JFlex + Java CUP quando os JARs externos estao presentes em tools/.", "TableCellx")],
          ], [61*mm, 103*mm]),
          P("5.2 Erros identificados", "H2x"),
          table([
              [P("Categoria", "TableHeadx"), P("Exemplo", "TableHeadx"), P("Comportamento", "TableHeadx")],
              [P("Lexico", "TableCellx"), P("int x = 10 @ 2;", "TableCellx"), P("Caractere nao reconhecido, com linha e coluna. A analise e interrompida.", "TableCellx")],
              [P("Sintatico", "TableCellx"), P("int x = ;", "TableCellx"), P("Expressao esperada apos '='; o parser informa a posicao do token inesperado.", "TableCellx")],
              [P("Semantico", "TableCellx"), P("int x = true;", "TableCellx"), P("Inicializacao incompativel: esperado int, recebido bool.", "TableCellx")],
              [P("Escopo", "TableCellx"), P("Declarar dentro de bloco e usar fora", "TableCellx"), P("Variavel nao encontrada apos o encerramento do bloco.", "TableCellx")],
          ], [27*mm, 53*mm, 84*mm]),
          P("Os erros lexicos e sintaticos impedem a construcao confiavel da AST e encerram o processamento. Erros semanticos sao acumulados: o programa continua percorrendo a AST para informar mais de um problema na mesma execucao."),
          P("5.3 Execucao", "H2x"),
          code("Windows:\n  run.bat exemplos\\valido.min\n  testes\\run-tests.bat\n\nLinux/macOS:\n  ./run.sh exemplos/valido.min\n  ./testes/run-tests.sh\n\nGerar scanner/parser (apos instalar os JARs em tools/):\n  Windows: gerar.bat\n  Linux/macOS: ./gerar.sh"),
          P("A versao autonoma foi recompilada com JDK 17 e os seis cenarios automatizados passaram. A rota de geracao JFlex/Java CUP esta configurada pelos arquivos de especificacao e scripts, mas depende dos JARs externos descritos em tools/DEPENDENCIAS.txt."), PageBreak()]

# 6 TESTS AND CONCLUSION
story += [P("6. Testes, resultados e conclusao", "H1x"),
          P("6.1 Casos de teste", "H2x"),
          table([
              [P("Teste", "TableHeadx"), P("Arquivo", "TableHeadx"), P("Resultado esperado", "TableHeadx"), P("Resultado obtido", "TableHeadx")],
              [P("Programa valido com if/else e while", "TableCellx"), P("valido.min", "TableCellx"), P("Aceito", "TableCellx"), P("Aceito", "TableCellx")],
              [P("Sombreamento de escopo", "TableCellx"), P("escopo.min", "TableCellx"), P("Aceito", "TableCellx"), P("Aceito", "TableCellx")],
              [P("Tipos incompativeis e nome nao declarado", "TableCellx"), P("erro_semantico.min", "TableCellx"), P("Rejeitado", "TableCellx"), P("4 erros semanticos", "TableCellx")],
              [P("Expressao ausente", "TableCellx"), P("erro_sintatico.min", "TableCellx"), P("Rejeitado", "TableCellx"), P("Erro sintatico", "TableCellx")],
              [P("Caractere '@' invalido", "TableCellx"), P("erro_lexico.min", "TableCellx"), P("Rejeitado", "TableCellx"), P("Erro lexico", "TableCellx")],
              [P("Uso fora do bloco", "TableCellx"), P("erro_escopo.min", "TableCellx"), P("Rejeitado", "TableCellx"), P("Variavel nao declarada", "TableCellx")],
          ], [54*mm, 34*mm, 33*mm, 43*mm]),
          P("O script testes/run-tests.bat foi executado no Windows com JDK 17: dois casos validos e quatro invalidos passaram. O script testes/run-tests.sh oferece a mesma verificacao em Linux/macOS. As saidas estao na pasta testes/."),
          P("6.2 Conclusao", "H2x"),
          P("O projeto demonstra a integração conceitual das etapas clássicas de um front-end: tokens são reconhecidos pelo scanner, a sequência é validada pela gramática, a AST representa a estrutura e a análise semântica verifica nomes, escopos e tipos. A tabela de símbolos e os erros com posição tornam o processo observável durante a apresentação."),
          P("A MiniLang reúne comandos e expressões em uma gramática explícita. O pacote inclui especificações JFlex e Java CUP, além de uma versão autônoma executável que facilita a reprodução sem dependências externas."),
          P("Referencias", "H2x"),
          P("JFlex. The Fast Scanner Generator for Java. https://jflex.de/ (documentacao e versao 1.9.1)."),
          P("Java CUP. Gerador LALR para Java. Artefatos java-cup e java-cup-runtime, versao 11b-20160615-1, Maven Central: https://repo.maven.apache.org/maven2/com/github/vbmacher/ ."),
          P("O analisador nao executa os programas MiniLang; ele reconhece a estrutura, exibe a AST e verifica nomes, escopos e tipos.", "Smallx")]

doc.build(story, onFirstPage=footer, onLaterPages=footer)
print(OUT)
