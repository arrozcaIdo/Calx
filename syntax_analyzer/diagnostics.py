
"""
User-facing syntax diagnostics for the Calx language.

Converts raw PDA errors into readable messages
without modifying the parser's recognition logic.
"""

from dataclasses import dataclass
from typing import Optional

from syntax_analyzer.tokens.terminals import get_bnf_terminal
from syntax_analyzer.grammar.grammar_rules import TYPE_RULES

# ==================================================
# HUMAN-READABLE TERMINAL DESCRIPTIONS
# ==================================================

TERMINAL_DESCRIPTIONS = {

    "ID": "identifier",

    "INT_LIT": "integer literal",
    "FLOAT_LIT": "floating-point literal",
    "DURATION_LIT": "duration literal",

    "STRING_DEL": "string delimiter",
    "FSTRING_START": "formatted string",
    "FSTRING_END": "end of formatted string",

    "ESCAPED_NEWLINE": "escaped newline",
    "ESCAPED_TAB": "escaped tab",

    "NEWLINE": "end of statement",
    "INDENT": "indented block",
    "DEDENT": "end of indented block",

    "EOF": "end of input"
}


def describe_terminal(terminal):
    """Convert a grammar terminal into readable text."""

    return TERMINAL_DESCRIPTIONS.get(
        terminal,
        repr(terminal)
    )


def describe_expected(terminals):
    """Convert expected terminals into descriptions."""

    descriptions = []

    for terminal in terminals:

        description = describe_terminal(terminal)

        if description not in descriptions:

            descriptions.append(description)

    return tuple(descriptions)


# ==================================================
# STRUCTURED DIAGNOSTIC
# ==================================================

@dataclass
class SyntaxDiagnostic:

    code: str
    message: str

    line: Optional[int] = None
    column: Optional[int] = None

    found: Optional[str] = None
    expected: tuple = ()

    source_line: Optional[str] = None

    raw_message: str = ""


# ==================================================
# SOURCE LOCATION
# ==================================================

def get_source_line(source, line):
    """Retrieve the source line at a 1-based position."""

    if source is None or line is None or line < 1:
        return None

    lines = source.replace(
        "\r\n", "\n"
    ).split("\n")

    if line > len(lines):
        return None

    return lines[line - 1]


# ==================================================
# DIAGNOSTIC CLASSIFICATION
# ==================================================

UNIT_STARTERS = {
    production[0]
    for production in TYPE_RULES["unit"]
}

EXPRESSION_STARTERS = {

    "ID",
    "INT_LIT",
    "FLOAT_LIT",
    "STRING_DEL",
    "FSTRING_START",

    "(",
    "[",
    "-",

    "compound",
    "contract",
    "range",
    "not"

} | UNIT_STARTERS

def expects_expression(expected):
    """Identify expression-starting terminal sets."""

    expected = set(expected)

    return (
        {"ID", "INT_LIT", "FLOAT_LIT"}
        .issubset(expected)

        and expected.issubset(
            EXPRESSION_STARTERS
        )
    )


def classify_error(error):
    """
    Return a diagnostic code and readable message.

    Uses the original parser error and expected
    terminals without changing parsing decisions.
    """

    token = error.token
    expected = set(error.expected)

    if (
        token is not None
        and token.type == "INDENTATION_ERROR"
    ):

        return (
            "INVALID_INDENTATION",
            error.message
        )

    if error.message.startswith(
        "Token stream must end"
    ):

        return (
            "INVALID_TOKEN_STREAM",
            error.message
        )

    if token is None:

        return (
            "PARSER_ERROR",
            error.message
        )

    terminal = get_bnf_terminal(token)

    if terminal == "EOF":

        if expects_expression(expected):

            return (
                "EXPECTED_EXPRESSION",
                "Expected an expression before "
                "the end of input."
            )

        if len(expected) == 1:

            required = describe_terminal(
                next(iter(expected))
            )

            return (
                "UNEXPECTED_EOF",
                f"Unexpected end of input. "
                f"Expected {required}."
            )

        return (
            "UNEXPECTED_EOF",
            "Unexpected end of input."
        )

    if terminal == "INDENT":

        return (
            "UNEXPECTED_INDENT",
            "Unexpected indentation."
        )

    if terminal == "DEDENT":

        return (
            "UNEXPECTED_DEDENT",
            "Unexpected end of indented block."
        )

    if expected == {"INDENT"}:

        return (
            "EXPECTED_INDENT",
            "Expected an indented block."
        )

    if expected == {"EOF"}:

        return (
            "UNEXPECTED_INPUT",
            "Unexpected input after the program."
        )

    if terminal == "NEWLINE":

        found = "end of statement"

    else:

        found = repr(token.lexeme)

    if expects_expression(expected):

        return (
            "EXPECTED_EXPRESSION",
            f"Expected an expression before {found}."
        )

    if len(expected) == 1:

        required = describe_terminal(
            next(iter(expected))
        )

        return (
            "EXPECTED_TERMINAL",
            f"Expected {required}, but found {found}."
        )

    return (
        "UNEXPECTED_TOKEN",
        f"Unexpected {found}."
    )


# ==================================================
# DIAGNOSTIC CONSTRUCTION
# ==================================================

def build_diagnostic(error, source=None):
    """Build a structured diagnostic from ParseError."""

    if error is None:
        return None

    code, message = classify_error(error)

    token = error.token

    line = token.line if token else None
    column = token.column if token else None

    found = None

    if token is not None:

        terminal = get_bnf_terminal(token)

        if terminal in {
            "EOF",
            "NEWLINE",
            "INDENT",
            "DEDENT",
            "INDENTATION_ERROR"
        }:

            found = describe_terminal(terminal)

        else:

            found = token.lexeme

    return SyntaxDiagnostic(

        code=code,
        message=message,

        line=line,
        column=column,

        found=found,

        expected=describe_expected(
            error.expected
        ),

        source_line=get_source_line(
            source, line
        ),

        raw_message=error.message
    )


# ==================================================
# DIAGNOSTIC DISPLAY
# ==================================================

def format_diagnostic(diagnostic, debug=False):
    """Return a formatted diagnostic for display."""

    if diagnostic is None:
        return ""

    lines = [
        f"SyntaxError: {diagnostic.message}"
    ]

    if diagnostic.line is not None:

        location = f"Line {diagnostic.line}"

        if diagnostic.column is not None:

            location += (
                f", Column {diagnostic.column}"
            )

        lines.append(location)

    if diagnostic.source_line is not None:

        line_number = str(diagnostic.line)

        gutter = f"{line_number} | "

        source_line = diagnostic.source_line

        lines.append(
            gutter + source_line.expandtabs(4)
        )

        if diagnostic.column is not None:

            prefix = source_line[
                :max(0, diagnostic.column - 1)
            ]

            pointer_offset = len(
                prefix.expandtabs(4)
            )

            pointer = (
                " " * len(line_number)
                + " | "
                + " " * pointer_offset
                + "^"
            )

            lines.append(pointer)

    if diagnostic.expected:
        expected = diagnostic.expected

        if not debug and len(expected) > 8:

            visible = expected[:8]

            remaining = len(expected) - len(visible)

            expected_text = (
                ", ".join(visible)
                + f", ... (and {remaining} more)"
            )

        else:

            expected_text = ", ".join(expected)

        lines.append(
            "Expected: " + expected_text
        )

    if debug:

        lines.append(
            f"Diagnostic code: {diagnostic.code}"
        )

        lines.append(
            f"Raw parser error: "
            f"{diagnostic.raw_message}"
        )

    return "\n".join(lines)
