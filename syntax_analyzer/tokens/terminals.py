
"""
Terminal mapping for the Calx PDA syntax analyzer.

Converts DFA token categories and lexemes into
context-free grammar terminal symbols without
modifying the original tokens.
"""


# Terminals that depend on both token type and lexeme.
LEXEME_TERMINALS = {
    ("ARITH_OP", "+"): "PLUS",
    ("ARITH_OP", "-"): "MINUS",
    ("ARITH_OP", "*"): "MULTIPLY",
    ("ARITH_OP", "/"): "DIVIDE",
    ("ARITH_OP", "%"): "MODULO",

    ("EXPONENT", "^"): "POWER",

    ("NEWLINE", "\n"): "NEWLINE",
    ("NEWLINE", "\\n"): "ESCAPED_NEWLINE",
    ("TAB", "\\t"): "ESCAPED_TAB"
}


# Terminals that depend only on the token type.
TYPE_TERMINALS = {
    "DELIM_LPAREN": "LPAREN",
    "DELIM_RPAREN": "RPAREN",

    "DELIM_LBRACKET": "LBRACKET",
    "DELIM_RBRACKET": "RBRACKET",

    "DELIM_LBRACE": "LBRACE",
    "DELIM_RBRACE": "RBRACE",

    "DELIM_COLON": "COLON",
    "DELIM_COMMA": "COMMA",
    "DELIM_DOT": "DOT"
}


def get_terminal(token):
    """
    Return the grammar terminal represented by a token.
    """

    key = (token.type, token.lexeme)

    # Priority 1: Match both token type and lexeme.
    if key in LEXEME_TERMINALS:
        return LEXEME_TERMINALS[key]

    # Priority 2: Match token type.
    if token.type in TYPE_TERMINALS:
        return TYPE_TERMINALS[token.type]

    # Priority 3: Preserve the original token type.
    return token.type


# ==================================================
# ORIGINAL BNF TERMINAL ALIGNMENT
# ==================================================

# Categories whose names differ from the original BNF.

BNF_CATEGORY_MAP = {

    "IDENTIFIER": "ID",

    "DURATION": "DURATION_LIT",

    "INT_LIT": "INT_LIT",

    "FLOAT_LIT": "FLOAT_LIT",

    "INDENT": "INDENT",

    "DEDENT": "DEDENT",

    "EOF": "EOF"
}


# Categories whose lexemes represent BNF terminals.

BNF_LEXEME_CATEGORIES = {

    # Keywords
    "KW_DOMAIN",
    "KW_PROJECTION",
    "KW_MOL_ATTRIBUTE",
    "KW_FUNCTION",
    "KW_CONDITIONAL",
    "KW_LOOP_CONTROL",
    "KW_STATEMENT",
    "KW_IO",
    "KW_MODULE",
    "KW_LOGICAL",
    "KW_SIM",

    # Scientific vocabulary
    "TYPE_SPEC",
    "DIM_CLASS",
    "UNIT",
    "STATE_FLAG",
    "NOISE_WORD",

    # Operators
    "ARITH_OP",
    "REL_OP",
    "ASSIGN",
    "COMP_ASSIGN",
    "MATMUL",
    "EXPONENT",

    # Delimiters
    "DELIM_LPAREN",
    "DELIM_RPAREN",
    "DELIM_LBRACKET",
    "DELIM_RBRACKET",
    "DELIM_LBRACE",
    "DELIM_RBRACE",
    "DELIM_COLON",
    "DELIM_COMMA",
    "DELIM_DOT",
    "DOT"
}


def get_bnf_terminal(token):
    """
    Convert a lexical token into its corresponding
    original BNF terminal.

    The original Token object is not modified.
    """

    # Distinguish physical and escaped newlines.

    if token.type == "NEWLINE":

        if token.lexeme == "\n":
            return "NEWLINE"

        if token.lexeme == "\\n":
            return "ESCAPED_NEWLINE"

    if token.type == "TAB":
        return "ESCAPED_TAB"

    # Categories requiring explicit renaming.

    if token.type in BNF_CATEGORY_MAP:
        return BNF_CATEGORY_MAP[token.type]

    # Categories represented by their actual lexeme.

    if token.type in BNF_LEXEME_CATEGORIES:
        return token.lexeme

    # Preserve remaining categories for later handling.

    return token.type
