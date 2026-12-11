
"""
Structural token preparation for the Calx syntax analyzer.

Converts position-aware DFA tokens into a token stream
containing statement and indentation boundaries.
"""

from lexical_analyzer.calx_lexer import tokenize
from syntax_analyzer.tokens.token_model import Token


OPEN_DELIMITERS = {
    "DELIM_LPAREN": "DELIM_RPAREN",
    "DELIM_LBRACKET": "DELIM_RBRACKET",
    "DELIM_LBRACE": "DELIM_RBRACE"
}

CLOSE_DELIMITERS = set(OPEN_DELIMITERS.values())


def prepare_tokens(source):
    source = source.replace("\r\n", "\n")
    lexical_tokens = tokenize(source, parser_mode=True)

    lines = source.split("\n")
    prepared = []

    indent_stack = [0]
    delimiter_stack = []

    # Group existing lexical tokens by source line.
    tokens_by_line = {}

    for token in lexical_tokens:
        if token.line not in tokens_by_line:
            tokens_by_line[token.line] = []

        tokens_by_line[token.line].append(token)

    for line_number, line_text in enumerate(lines, start=1):

        line_tokens = tokens_by_line.get(line_number, [])

        # Ignore blank lines and comment-only lines.
        if not line_tokens:
            continue

        # Indentation is significant only outside
        # multiline delimiter-enclosed expressions.
        if not delimiter_stack:

            prefix = line_text[
                :len(line_text) - len(line_text.lstrip(" \t"))
            ]

            indentation = len(prefix)

            if "\t" in prefix or indentation % 4 != 0:
                prepared.append(
                    Token(
                        "INDENTATION_ERROR",
                        "Indentation must use groups of four spaces",
                        line_number,
                        1
                    )
                )

                return prepared

            current_indent = indent_stack[-1]

            if indentation > current_indent:

                if indentation != current_indent + 4:
                    prepared.append(
                        Token(
                            "INDENTATION_ERROR",
                            "Indentation must increase by exactly four spaces",
                            line_number,
                            1
                        )
                    )

                    return prepared

                indent_stack.append(indentation)

                prepared.append(
                    Token(
                        "INDENT",
                        prefix,
                        line_number,
                        1
                    )
                )

            elif indentation < current_indent:

                while indentation < indent_stack[-1]:
                    indent_stack.pop()

                    prepared.append(
                        Token(
                            "DEDENT",
                            "",
                            line_number,
                            1
                        )
                    )

                if indentation != indent_stack[-1]:
                    prepared.append(
                        Token(
                            "INDENTATION_ERROR",
                            "Indentation does not match an earlier level",
                            line_number,
                            1
                        )
                    )

                    return prepared

        # Preserve the original lexical tokens.
        for token in line_tokens:
            prepared.append(token)

            if token.type in OPEN_DELIMITERS:
                delimiter_stack.append(
                    OPEN_DELIMITERS[token.type]
                )

            elif token.type in CLOSE_DELIMITERS:
                if (
                    delimiter_stack
                    and delimiter_stack[-1] == token.type
                ):
                    delimiter_stack.pop()

        # End a logical statement only when no
        # delimiter-enclosed expression remains open.
        if not delimiter_stack:
            prepared.append(
                Token(
                    "NEWLINE",
                    "\n",
                    line_number,
                    len(line_text) + 1
                )
            )

    eof_line = len(lines)
    eof_column = len(lines[-1]) + 1

    # Close any remaining indentation levels.
    while len(indent_stack) > 1:
        indent_stack.pop()

        prepared.append(
            Token(
                "DEDENT",
                "",
                eof_line,
                eof_column
            )
        )

    prepared.append(
        Token(
            "EOF",
            "",
            eof_line,
            eof_column
        )
    )

    return prepared
