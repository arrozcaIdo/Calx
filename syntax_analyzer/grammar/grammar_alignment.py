
"""
Interface between Calx lexical tokens and
the original BNF grammar terminals.
"""

from syntax_analyzer.tokens.token_preparation import prepare_tokens
from syntax_analyzer.tokens.terminals import get_bnf_terminal
from syntax_analyzer.grammar.grammar_adaptation import build_adapted_grammar


class AlignedToken:

    def __init__(self, terminal, token):

        self.terminal = terminal
        self.token = token

    @property
    def type(self):
        return self.token.type

    @property
    def lexeme(self):
        return self.token.lexeme

    @property
    def line(self):
        return self.token.line

    @property
    def column(self):
        return self.token.column

    def __repr__(self):

        return (
            f"AlignedToken("
            f"terminal={self.terminal!r}, "
            f"type={self.type!r}, "
            f"lexeme={self.lexeme!r}, "
            f"line={self.line}, "
            f"column={self.column})"
        )


def align_tokens(tokens):
    """
    Align prepared lexical tokens with BNF terminals.
    """

    aligned = []

    for token in tokens:

        terminal = get_bnf_terminal(token)

        aligned.append(
            AlignedToken(terminal, token)
        )

    return aligned


def prepare_parser_input(source):
    """
    Convert Calx source code into aligned parser input.
    """

    tokens = prepare_tokens(source)

    return align_tokens(tokens)


def find_unaligned_tokens(tokens):
    """
    Identify terminals not recognized by the
    internally adapted grammar.

    EOF is allowed as a parser end marker.
    """

    grammar = build_adapted_grammar()

    allowed = grammar.terminals | {"EOF"}

    unaligned = []

    for token in tokens:

        if token.terminal not in allowed:

            unaligned.append(token)

    return unaligned
