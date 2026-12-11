# evaluates input against multiple DFA transition tables; longest valid match wins

GROUPS = {
    "ALPHABET":           lambda c: ("a" <= c <= "z") or ("A" <= c <= "Z"),
    "DIGITS":             lambda c: "0" <= c <= "9",
    "ANY_CHAR":           lambda c: True,
    "NOT_NEWLINE":        lambda c: c != "\n" and c != "\r",
    "NOT_QUOTE":          lambda c: c != '"',
    "NOT_DOUBLE_STRING":  lambda c: c not in ('"', "\\", "\n", "\r"),
    "NOT_SINGLE_STRING":  lambda c: c not in ("'", "\\", "\n", "\r"),
    "ROW_CHAR":           lambda c: c not in ("[", "]", "\n", "\r"),
}


def word_table(words):
    table = {"Q1": {}}
    accept = []
    state_after = {"": "Q1"}
    for word in words:
        so_far = ""
        for ch in word:
            longer = so_far + ch
            if longer not in state_after:
                new_state = "Q" + str(len(state_after) + 1)
                state_after[longer] = new_state
                table[new_state] = {}
                table[state_after[so_far]][ch] = new_state
            so_far = longer
        accept.append(state_after[so_far])
    return table, accept


def symbol_table(symbol):
    table = {}
    for i, ch in enumerate(symbol):
        table["Q" + str(i + 1)] = {ch: "Q" + str(i + 2)}
    last = "Q" + str(len(symbol) + 1)
    table[last] = {}
    return table, [last]


# =============================================================================
# VOCABULARIES & TRANSITION TABLES
# =============================================================================

DOMAIN_KEYWORDS = [
    "reaction", "theory", "task", "run", "compound", "contract",
    "on_success", "on_failure"
]

SIMULATION_KEYWORDS = [
    "equation", "method", "basis", "solvent",
    "scheduler", "cpus", "memory", "walltime"
]

FUNCTION_KEYWORDS     = ["def", "return"]
CONDITIONAL_KEYWORDS  = ["if", "elif", "else", "match", "case"]
LOOP_CONTROL_KEYWORDS = ["for", "in", "while", "break", "continue", "range"]
STATEMENT_KEYWORDS    = ["pass", "yield"]
IO_KEYWORDS           = ["print", "read"]
MODULE_KEYWORDS       = ["from", "import"]
LOGICAL_KEYWORDS      = ["is", "not", "and", "or"]

TYPE_SPECS  = ["Float", "Integer", "Boolean", "String", "mol", "Vector", "Matrix"]
DIM_CLASSES = ["Length", "Mass", "Time", "Temp", "Pressure", "Energy", "Amount", "Volume", "Dipole", "Data"]
UNITS = [
    "kcal/mol", "kJ/mol",
    "Kelvin", "Celsius", "kg", "g", "mg", "m", "km", "cm", "nm", "Angstrom",
    "mmol", "L", "mL", "Joule", "Debye", "kJ", "Hartree", "eV", "s", "fs",
    "ps", "ns", "bar", "atm", "Pa", "GB", "MB", "mol"
]
STATE_FLAGS = ["converged", "stationary", "radical"]
NOISE_WORDS = ["the"]

# DFA transition tables and accept states for all keyword/vocabulary groups
KW_DOMAIN_TABLE, KW_DOMAIN_ACCEPT               = word_table(DOMAIN_KEYWORDS)
KW_PROJECTION_TABLE, KW_PROJECTION_ACCEPT       = word_table(["to"])
KW_MOL_ATTRIBUTE_TABLE, KW_MOL_ATTRIBUTE_ACCEPT = word_table(["formula", "molecular_weight"])
KW_FUNCTION_TABLE, KW_FUNCTION_ACCEPT           = word_table(FUNCTION_KEYWORDS)
KW_CONDITIONAL_TABLE, KW_CONDITIONAL_ACCEPT     = word_table(CONDITIONAL_KEYWORDS)
KW_LOOP_CONTROL_TABLE, KW_LOOP_CONTROL_ACCEPT   = word_table(LOOP_CONTROL_KEYWORDS)
KW_STATEMENT_TABLE, KW_STATEMENT_ACCEPT         = word_table(STATEMENT_KEYWORDS)
KW_IO_TABLE, KW_IO_ACCEPT                       = word_table(IO_KEYWORDS)
KW_MODULE_TABLE, KW_MODULE_ACCEPT               = word_table(MODULE_KEYWORDS)
KW_LOGICAL_TABLE, KW_LOGICAL_ACCEPT             = word_table(LOGICAL_KEYWORDS)
KW_SIM_TABLE, KW_SIM_ACCEPT                     = word_table(SIMULATION_KEYWORDS)
TYPE_SPEC_TABLE, TYPE_SPEC_ACCEPT               = word_table(TYPE_SPECS)
DIM_CLASS_TABLE, DIM_CLASS_ACCEPT               = word_table(DIM_CLASSES)
UNIT_TABLE, UNIT_ACCEPT                         = word_table(UNITS)
STATE_FLAG_TABLE, STATE_FLAG_ACCEPT             = word_table(STATE_FLAGS)
NOISE_WORD_TABLE, NOISE_WORD_ACCEPT             = word_table(NOISE_WORDS)
BOOL_LIT_TABLE, BOOL_LIT_ACCEPT                 = word_table(["True", "False"])
NULL_LIT_TABLE, NULL_LIT_ACCEPT                 = word_table(["None"])

IDENTIFIER_TABLE = {
    "Q1": {"ALPHABET": "Q2", "_": "Q2"},
    "Q2": {"ALPHABET": "Q2", "DIGITS": "Q2", "_": "Q2"},
}
IDENTIFIER_ACCEPT = ["Q2"]

INTEGER_TABLE = {
    "Q1": {"DIGITS": "Q2"},
    "Q2": {"DIGITS": "Q2"},
}
INTEGER_ACCEPT = ["Q2"]

FLOAT_TABLE = {
    "Q1": {"DIGITS": "Q2"},
    "Q2": {"DIGITS": "Q2", ".": "Q3"},
    "Q3": {"DIGITS": "Q4"},
    "Q4": {"DIGITS": "Q4"},
}
FLOAT_ACCEPT = ["Q4"]

DURATION_TABLE = {
    "Q1": {"DIGITS": "Q2"},
    "Q2": {"DIGITS": "Q3"},
    "Q3": {"DIGITS": "Q3", ":": "Q4"},
    "Q4": {"DIGITS": "Q5"},
    "Q5": {"DIGITS": "Q6"},
    "Q6": {":": "Q7"},
    "Q7": {"DIGITS": "Q8"},
    "Q8": {"DIGITS": "Q9"},
    "Q9": {},
}
DURATION_ACCEPT = ["Q9"]

# Matches an inner matrix/vector row literal such as [1.0, 0.0, 0.0]
MATRIX_ROW_TABLE = {
    "Q1": {"[": "Q2"},
    "Q2": {"ROW_CHAR": "Q2", "]": "Q3"},
    "Q3": {},
}
MATRIX_ROW_ACCEPT = ["Q3"]

# Multi-char and single-char operators
VALID_OPERATORS = {
    "<=>": "REL_OP",
    "=>":  "REL_OP",
    "->":  "REL_OP",
    "==":  "REL_OP",
    "!=":  "REL_OP",
    "<=":  "REL_OP",
    ">=":  "REL_OP",
    "<":   "REL_OP",
    ">":   "REL_OP",
    "+=":  "COMP_ASSIGN",
    "-=":  "COMP_ASSIGN",
    "*=":  "COMP_ASSIGN",
    "/=":  "COMP_ASSIGN",
    "=":   "ASSIGN",
    "@":   "MATMUL",
    "^":   "EXPONENT",
    "+":   "ARITH_OP",
    "-":   "ARITH_OP",
    "*":   "ARITH_OP",
    "/":   "ARITH_OP",
    "%":   "ARITH_OP",
}

# Individual DFA tables for punctuation and structural delimiters
DELIM_LPAREN_TABLE, DELIM_LPAREN_ACCEPT     = symbol_table("(")
DELIM_RPAREN_TABLE, DELIM_RPAREN_ACCEPT     = symbol_table(")")
DELIM_LBRACKET_TABLE, DELIM_LBRACKET_ACCEPT = symbol_table("[")
DELIM_RBRACKET_TABLE, DELIM_RBRACKET_ACCEPT = symbol_table("]")
DELIM_LBRACE_TABLE, DELIM_LBRACE_ACCEPT     = symbol_table("{")
DELIM_RBRACE_TABLE, DELIM_RBRACE_ACCEPT     = symbol_table("}")
DELIM_COLON_TABLE, DELIM_COLON_ACCEPT       = symbol_table(":")
DELIM_COMMA_TABLE, DELIM_COMMA_ACCEPT       = symbol_table(",")
DELIM_DOT_TABLE, DELIM_DOT_ACCEPT           = symbol_table(".")

SINGLE_COMMENT_TABLE = {
    "Q1": {"#": "Q2"},
    "Q2": {"NOT_NEWLINE": "Q2"},
}
SINGLE_COMMENT_ACCEPT = ["Q2"]

MULTI_COMMENT_TABLE = {
    "Q1": {'"': "Q2"},
    "Q2": {'"': "Q3"},
    "Q3": {'"': "Q4"},
    "Q4": {"NOT_QUOTE": "Q4", '"': "Q5"},
    "Q5": {"NOT_QUOTE": "Q4", '"': "Q6"},
    "Q6": {"NOT_QUOTE": "Q4", '"': "Q7"},
    "Q7": {},
}
MULTI_COMMENT_ACCEPT = ["Q7"]

NEWLINE_TABLE = {"Q1": {"\n": "Q2"}, "Q2": {}}
NEWLINE_ACCEPT = ["Q2"]

BLANK_TABLE = {
    "Q1": {" ": "Q2", "\t": "Q2"},
    "Q2": {" ": "Q2", "\t": "Q2"},
}
BLANK_ACCEPT = ["Q2"]

# DFA machines evaluated at each cursor position
MACHINES = [
    ("UNIT",              UNIT_ACCEPT,             UNIT_TABLE),
    ("KW_DOMAIN",         KW_DOMAIN_ACCEPT,        KW_DOMAIN_TABLE),
    ("KW_PROJECTION",     KW_PROJECTION_ACCEPT,    KW_PROJECTION_TABLE),
    ("KW_MOL_ATTRIBUTE",  KW_MOL_ATTRIBUTE_ACCEPT, KW_MOL_ATTRIBUTE_TABLE),
    ("KW_FUNCTION",       KW_FUNCTION_ACCEPT,      KW_FUNCTION_TABLE),
    ("KW_CONDITIONAL",    KW_CONDITIONAL_ACCEPT,   KW_CONDITIONAL_TABLE),
    ("KW_LOOP_CONTROL",   KW_LOOP_CONTROL_ACCEPT,  KW_LOOP_CONTROL_TABLE),
    ("KW_STATEMENT",      KW_STATEMENT_ACCEPT,     KW_STATEMENT_TABLE),
    ("KW_IO",             KW_IO_ACCEPT,            KW_IO_TABLE),
    ("KW_MODULE",         KW_MODULE_ACCEPT,        KW_MODULE_TABLE),
    ("KW_LOGICAL",        KW_LOGICAL_ACCEPT,       KW_LOGICAL_TABLE),
    ("KW_SIM",            KW_SIM_ACCEPT,           KW_SIM_TABLE),
    ("TYPE_SPEC",         TYPE_SPEC_ACCEPT,        TYPE_SPEC_TABLE),
    ("DIM_CLASS",         DIM_CLASS_ACCEPT,        DIM_CLASS_TABLE),
    ("STATE_FLAG",        STATE_FLAG_ACCEPT,       STATE_FLAG_TABLE),
    ("NOISE_WORD",        NOISE_WORD_ACCEPT,       NOISE_WORD_TABLE),

    ("BOOL_LIT",          BOOL_LIT_ACCEPT,         BOOL_LIT_TABLE),
    ("NULL_LIT",          NULL_LIT_ACCEPT,         NULL_LIT_TABLE),
    ("DURATION",          DURATION_ACCEPT,         DURATION_TABLE),
    ("FLOAT_LIT",         FLOAT_ACCEPT,            FLOAT_TABLE),
    ("INT_LIT",           INTEGER_ACCEPT,          INTEGER_TABLE),
    ("IDENTIFIER",        IDENTIFIER_ACCEPT,       IDENTIFIER_TABLE),
    ("MULTI_COMMENT",     MULTI_COMMENT_ACCEPT,    MULTI_COMMENT_TABLE),
    ("MATRIX_LIT",        MATRIX_ROW_ACCEPT,       MATRIX_ROW_TABLE),

    ("DELIM_LPAREN",      DELIM_LPAREN_ACCEPT,     DELIM_LPAREN_TABLE),
    ("DELIM_RPAREN",      DELIM_RPAREN_ACCEPT,     DELIM_RPAREN_TABLE),
    ("DELIM_LBRACKET",    DELIM_LBRACKET_ACCEPT,   DELIM_LBRACKET_TABLE),
    ("DELIM_RBRACKET",    DELIM_RBRACKET_ACCEPT,   DELIM_RBRACKET_TABLE),
    ("DELIM_LBRACE",      DELIM_LBRACE_ACCEPT,     DELIM_LBRACE_TABLE),
    ("DELIM_RBRACE",      DELIM_RBRACE_ACCEPT,     DELIM_RBRACE_TABLE),
    ("DELIM_COLON",       DELIM_COLON_ACCEPT,      DELIM_COLON_TABLE),
    ("DELIM_COMMA",       DELIM_COMMA_ACCEPT,      DELIM_COMMA_TABLE),
    ("DELIM_DOT",         DELIM_DOT_ACCEPT,        DELIM_DOT_TABLE),

    ("COMMENT",           SINGLE_COMMENT_ACCEPT,   SINGLE_COMMENT_TABLE),
    ("NEWLINE",           NEWLINE_ACCEPT,          NEWLINE_TABLE),
    ("BLANK",             BLANK_ACCEPT,            BLANK_TABLE),
]

WORD_TOKENS = {
    "KW_DOMAIN", "KW_FUNCTION", "KW_CONDITIONAL", "KW_LOOP_CONTROL", "KW_STATEMENT",
    "KW_IO", "KW_MODULE", "KW_LOGICAL", "KW_SIM", "KW_PROJECTION", "KW_MOL_ATTRIBUTE",
    "TYPE_SPEC", "DIM_CLASS", "UNIT", "STATE_FLAG", "NOISE_WORD", "BOOL_LIT",
    "NULL_LIT", "IDENTIFIER"
}

OPERATOR_CHARS = set("+-*/%^=<>!@")
DELIMITER_CHARS = set("()[]{},:.")


# =============================================================================
# SCANNER ENGINE
# =============================================================================

def is_word_char(c):
    return c.isascii() and (c.isalnum() or c == "_")


def end_of_word(text, pos):
    while pos < len(text) and is_word_char(text[pos]):
        pos += 1
    return pos


def end_of_line(text, pos):
    nl = text.find("\n", pos)
    return len(text) if nl == -1 else nl


def next_state(table, state, ch):
    if state not in table:
        return None
    for label, target in table[state].items():
        if label in GROUPS:
            if GROUPS[label](ch):
                return target
        elif label == ch:
            return target
    return None


def longest_match(accept, table, text, pos):
    state = "Q1"
    longest = -1
    i = pos
    while i < len(text):
        state = next_state(table, state, text[i])
        if state is None:
            break
        i += 1
        if state in accept:
            longest = i
    return longest


def has_spaced_projection(text, pos):
    cursor = pos + 1
    has_space = False
    while cursor < len(text) and text[cursor].isspace():
        has_space = True
        cursor += 1
    if not text.startswith("to", cursor):
        return False
    cursor += 2
    if cursor < len(text) and is_word_char(text[cursor]):
        return False
    while cursor < len(text) and text[cursor].isspace():
        has_space = True
        cursor += 1
    return has_space and cursor < len(text) and text[cursor] == "("


def duration_candidate_end(text, pos):
    cursor = pos
    for group_index in range(3):
        while cursor < len(text) and text[cursor].isdigit():
            cursor += 1
        if group_index < 2:
            if cursor >= len(text) or text[cursor] != ":":
                return None
            cursor += 1
    return cursor


def emit_token(tokens, token_type, lexeme, text, start, parser_mode=False):
    """
    Emit a token using either the original lexical format
    or the position-aware parser format.
    """
    if parser_mode:
        from syntax_analyzer.tokens.token_model import Token

        line = text.count("\n", 0, start) + 1
        column = start - text.rfind("\n", 0, start)

        tokens.append(Token(token_type, lexeme, line, column))
    else:
        tokens.append((token_type, lexeme))



def scan_string_tokens(text, pos, tokens, parser_mode=False):
    quote = text[pos]

    emit_token(tokens, "STRING_DEL", quote, text, pos, parser_mode)

    pos += 1
    buf = []
    buf_start = pos

    while pos < len(text) and text[pos] not in ("\n", "\r"):
        ch = text[pos]

        if ch == quote:
            if buf:
                emit_token(
                    tokens, "STRING_LIT", "".join(buf),
                    text, buf_start, parser_mode
                )

            emit_token(
                tokens, "STRING_DEL", quote,
                text, pos, parser_mode
            )

            return pos + 1

        if ch == "\\" and pos + 1 < len(text) and text[pos + 1] not in ("\n", "\r"):
            esc = text[pos + 1]

            if esc in ("n", "t"):
                if buf:
                    emit_token(
                        tokens, "STRING_LIT", "".join(buf),
                        text, buf_start, parser_mode
                    )
                    buf = []

                escape_type = "NEWLINE" if esc == "n" else "TAB"

                emit_token(
                    tokens, escape_type, "\\" + esc,
                    text, pos, parser_mode
                )

                pos += 2
                buf_start = pos
                continue

            else:
                buf.append("\\" + esc)
                pos += 2
                continue

        buf.append(ch)
        pos += 1

    if buf:
        emit_token(
            tokens, "STRING_LIT", "".join(buf),
            text, buf_start, parser_mode
        )

    return pos




def scan_fstring_tokens(text, pos, tokens, parser_mode=False):
    prefix = text[pos]
    quote = text[pos + 1]

    emit_token(
        tokens, "FSTRING_START", prefix + quote,
        text, pos, parser_mode
    )

    pos += 2
    buf = []
    buf_start = pos

    while pos < len(text) and text[pos] not in ("\n", "\r"):
        ch = text[pos]

        if ch == quote:
            if buf:
                emit_token(
                    tokens, "FSTRING_MID", "".join(buf),
                    text, buf_start, parser_mode
                )

            emit_token(
                tokens, "FSTRING_END", quote,
                text, pos, parser_mode
            )

            return pos + 1

        if ch == "\\" and pos + 1 < len(text) and text[pos + 1] not in ("\n", "\r"):
            esc = text[pos + 1]

            if esc in ("n", "t"):
                if buf:
                    emit_token(
                        tokens, "FSTRING_MID", "".join(buf),
                        text, buf_start, parser_mode
                    )
                    buf = []

                escape_type = "NEWLINE" if esc == "n" else "TAB"

                emit_token(
                    tokens, escape_type, "\\" + esc,
                    text, pos, parser_mode
                )

                pos += 2
                buf_start = pos
                continue

            else:
                buf.append("\\" + esc)
                pos += 2
                continue

        if ch == "{":
            if buf:
                emit_token(
                    tokens, "FSTRING_MID", "".join(buf),
                    text, buf_start, parser_mode
                )
                buf = []

            emit_token(
                tokens, "DELIM_LBRACE", "{",
                text, pos, parser_mode
            )

            pos += 1
            expr_start = pos
            depth = 1

            while pos < len(text) and text[pos] not in ("\n", "\r") and depth > 0:
                if text[pos] == "{":
                    depth += 1

                elif text[pos] == "}":
                    depth -= 1

                    if depth == 0:
                        break

                pos += 1

            inner_expr = text[expr_start:pos]

            if inner_expr:
                inner_tokens = tokenize(
                    inner_expr,
                    bracket_depth=0,
                    parser_mode=parser_mode
                )

                if parser_mode:
                    base_line = text.count("\n", 0, expr_start) + 1
                    base_column = expr_start - text.rfind(
                        "\n", 0, expr_start
                    )

                    for token in inner_tokens:
                        if token.line == 1:
                            token.column += base_column - 1

                        token.line += base_line - 1

                tokens.extend(inner_tokens)

            if pos < len(text) and text[pos] == "}":
                emit_token(
                    tokens, "DELIM_RBRACE", "}",
                    text, pos, parser_mode
                )

                pos += 1

            buf_start = pos
            continue

        buf.append(ch)
        pos += 1

    if buf:
        emit_token(
            tokens, "FSTRING_MID", "".join(buf),
            text, buf_start, parser_mode
        )

    return pos


# Catches errors
def validate_candidate(text, pos, token_type, end, bracket_depth=0, parser_mode=False):
    lexeme = text[pos:end]

    # MATRIX_LIT only applies to inner rows inside an outer [ ... ] list/matrix
    # Preserve composite matrix rows in default lexer mode.
    # Expose individual tokens in parser mode.

    if token_type == "MATRIX_LIT":
        if parser_mode or bracket_depth == 0:
            return ("DELIM_LBRACKET", "[", pos + 1)

    # Unterminated multi-line comment (consumes to EOF)
    if text.startswith('"""', pos) and token_type != "MULTI_COMMENT":
        return (
            "LEXICAL_ERROR",
            f"{text[pos:]} -> Unterminated multi-line comment (missing closing '\"\"\"')",
            len(text),
        )

    # .to() projection check
    if token_type == "DELIM_DOT" and has_spaced_projection(text, pos):
        return (
            "LEXICAL_ERROR",
            ". -> Whitespace is not allowed inside a .to(...) projection",
            end,
        )

    # Duration literal for HH:MM:SS
    if token_type == "DURATION" and end < len(text) and (
        is_word_char(text[end]) or text[end] == ":"
    ):
        bad_end = end
        while bad_end < len(text) and (is_word_char(text[bad_end]) or text[bad_end] == ":"):
            bad_end += 1
        return (
            "LEXICAL_ERROR",
            f"{text[pos:bad_end]} -> Invalid duration (expected HH:MM:SS)",
            bad_end,
        )

    if token_type in ("INT_LIT", "FLOAT_LIT") and duration_candidate_end(text, pos) is not None:
        bad_end = duration_candidate_end(text, pos)
        while bad_end < len(text) and (is_word_char(text[bad_end]) or text[bad_end] == ":"):
            bad_end += 1
        return (
            "LEXICAL_ERROR",
            f"{text[pos:bad_end]} -> Invalid duration (expected HH:MM:SS)",
            bad_end,
        )

    # Calx Rule 1: Identifiers cannot begin with a digit
    if token_type in ("INT_LIT", "FLOAT_LIT") and end < len(text) and (
        text[end].isalpha() or text[end] == "_"
    ):
        bad_end = end_of_word(text, end)
        bad_id = text[pos:bad_end]
        return (
            "LEXICAL_ERROR",
            f"{bad_id} -> Invalid format.",
            bad_end,
        )

    # Missing delimiter/space between adjacent word tokens
    if token_type in WORD_TOKENS and end < len(text) and is_word_char(text[end]):
        bad_end = end_of_word(text, end)
        return (
            "LEXICAL_ERROR",
            f"{text[pos:bad_end]} -> Invalid word token (missing delimiter/blank between words)",
            bad_end,
        )

    # Contextual check: 'to', 'formula', 'molecular_weight' are only keywords after '.'
    if token_type in ("KW_PROJECTION", "KW_MOL_ATTRIBUTE") and (
        pos == 0 or text[pos - 1] != "."
    ):
        return ("IDENTIFIER", lexeme, end)

    return (token_type, lexeme, end)


def tokenize(text, bracket_depth=0, parser_mode=False):
    text = text.replace("\r\n", "\n")
    tokens = []
    pos = 0

    while pos < len(text):
        ch = text[pos]

        # STEP 0A: Multi-line comment """ ... """
        if text.startswith('"""', pos):
            end = longest_match(MULTI_COMMENT_ACCEPT, MULTI_COMMENT_TABLE, text, pos)
            if end > pos:
                pos = end
            else:
                emit_token(
                    tokens,
                    "LEXICAL_ERROR",
                    f"{text[pos:]} -> Unterminated multi-line comment (missing closing '\"\"\"')",
                    text,
                    pos,
                    parser_mode
                )
                pos = len(text)
            continue

        # STEP 0B: F-strings f"..." / F'...'
        if ch in ("f", "F") and pos + 1 < len(text) and text[pos + 1] in ('"', "'"):
            pos = scan_fstring_tokens(text, pos, tokens, parser_mode)
            continue

        # STEP 0C: Standard strings "..." / '...'
        if ch in ('"', "'"):
            pos = scan_string_tokens(text, pos, tokens, parser_mode)
            continue

        # STEP 1: Whole-Operator Chunking
        if ch in OPERATOR_CHARS:
            end = pos
            while end < len(text) and text[end] in OPERATOR_CHARS:
                end += 1
            op_chunk = text[pos:end]

            if op_chunk in VALID_OPERATORS:
                emit_token(
                    tokens,
                    VALID_OPERATORS[op_chunk],
                    op_chunk,
                    text,
                    pos,
                    parser_mode
                )
            else:
                emit_token(
                    tokens,
                    "LEXICAL_ERROR",
                    f"{op_chunk} -> Invalid operator (not a recognized symbol)",
                    text,
                    pos,
                    parser_mode
                )
            pos = end
            continue

        # STEP 2: Table-driven DFA matching
        best_token, best_end = None, pos
        for token_type, accept, table in MACHINES:
            end = longest_match(accept, table, text, pos)
            if end > best_end:
                best_token, best_end = token_type, end

        # STEP 3: Unrecognized character
        if best_token is None:
            emit_token(
                tokens,
                "LEXICAL_ERROR",
                f"{ch} -> Unexpected character (not in Calx character set)",
                text,
                pos,
                parser_mode
            )
            pos += 1
            continue

        # STEP 4: Validate matched token
        resolved_type, lexeme, next_pos = validate_candidate(
            text, pos, best_token, best_end, bracket_depth, parser_mode=parser_mode
        )

        if resolved_type == "DELIM_LBRACKET":
            bracket_depth += 1
        elif resolved_type == "DELIM_RBRACKET" and bracket_depth > 0:
            bracket_depth -= 1

        # Raw newlines outside strings are ignored as whitespace
        if resolved_type not in ("BLANK", "COMMENT", "MULTI_COMMENT", "NEWLINE"):
            if resolved_type not in ("BLANK", "COMMENT", "MULTI_COMMENT", "NEWLINE"):
                emit_token(
                    tokens,
                    resolved_type,
                    lexeme,
                    text,
                    pos,
                    parser_mode
                )
        pos = next_pos

    return tokens


# =============================================================================
# TERMINAL
# =============================================================================

if __name__ == "__main__":
    print("=== Calx Lexical Analyzer ===")
    print("Enter Calx statements to inspect tokens. Type 'exit' to quit.\n")

    while True:
        try:
            line = input("calx> ")
            if line.strip().lower() in ("exit", "quit"):
                break
            if not line.strip():
                continue

            tokens = tokenize(line)

            print(f"{'TOKEN TYPE':<20} {'LEXEMES'}")
            print("-" * 55)
            for tok_type, tok_val in tokens:
                print(f"{tok_type:<20} {repr(tok_val)}")
            print()

        except (KeyboardInterrupt, EOFError):
            print("\nExiting.")
            break
