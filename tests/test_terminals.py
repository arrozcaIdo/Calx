
"""
Tests for the DFA-to-CFG terminal mapping.
"""

from syntax_analyzer.tokens.token_preparation import prepare_tokens
from syntax_analyzer.tokens.terminals import get_terminal


test_cases = {
    "A - Addition and multiplication": (
        "2 + 3 * 4",
        [
            "INT_LIT", "PLUS", "INT_LIT",
            "MULTIPLY", "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    "B - Grouped expression": (
        "(2 + 3) * 4",
        [
            "LPAREN", "INT_LIT", "PLUS",
            "INT_LIT", "RPAREN", "MULTIPLY",
            "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    "C - Exponentiation": (
        "2 ^ 3 ^ 2",
        [
            "INT_LIT", "POWER", "INT_LIT",
            "POWER", "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    "D - Unary minus": (
        "-5 + 2",
        [
            "MINUS", "INT_LIT", "PLUS",
            "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    "E - Division and modulo": (
        "10 / 2 % 3",
        [
            "INT_LIT", "DIVIDE", "INT_LIT",
            "MODULO", "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    "F - Scientific quantity": (
        "298.15 Kelvin",
        ["FLOAT_LIT", "UNIT", "NEWLINE", "EOF"]
    ),

    "G - Escaped newline": (
        r'"Hello\nWorld"',
        [
            "STRING_DEL", "STRING_LIT",
            "ESCAPED_NEWLINE", "STRING_LIT",
            "STRING_DEL", "NEWLINE", "EOF"
        ]
    ),

    "H - Identifier": (
        "energy",
        ["IDENTIFIER", "NEWLINE", "EOF"]
    ),

    "I - Empty source": (
        "",
        ["EOF"]
    )
}


for name, (source, expected) in test_cases.items():

    print("\n" + "=" * 60)
    print(name)
    print("Source:", repr(source))
    print("=" * 60)

    tokens = prepare_tokens(source)

    original = [
        (t.type, t.lexeme, t.line, t.column)
        for t in tokens
    ]

    actual = []

    for token in tokens:
        terminal = get_terminal(token)
        actual.append(terminal)

        print(
            f"{token.type:<20}"
            f"{repr(token.lexeme):<20}"
            f"-> {terminal}"
        )

    assert actual == expected, (
        f"\nExpected: {expected}"
        f"\nActual:   {actual}"
    )

    assert original == [
        (t.type, t.lexeme, t.line, t.column)
        for t in tokens
    ], "Original tokens were modified."

    print("\nPASSED")


print("\nAll terminal mapping tests passed.")
