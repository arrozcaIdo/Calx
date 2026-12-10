
"""
Calx parser token representation.

Stores lexical tokens together with their source positions
for use by the PDA-based syntax analyzer.
"""


class Token:
    def __init__(self, token_type, lexeme, line, column):
        self.type = token_type
        self.lexeme = lexeme
        self.line = line
        self.column = column

    def __repr__(self):
        return (
            f"Token({self.type!r}, {self.lexeme!r}, "
            f"line={self.line}, column={self.column})"
        )
