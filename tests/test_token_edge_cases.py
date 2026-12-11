
"""
Edge-case tests for the DFA-to-PDA token interface.
"""

from lexical_analyzer.calx_lexer import tokenize
from syntax_analyzer.tokens.token_model import Token
from syntax_analyzer.tokens.token_preparation import prepare_tokens


test_cases = {
    "A - Scientific quantity":
        "temperature: Float[Temp] = 298.15 Kelvin",

    "B - Unit projection":
        "energy.to(eV)",

    "C - Vector literal":
        "v = [-0.8, 0.4, 0.4]",

    "D - Matrix literal":
        "m = [[1.0, 2.0], [3.0, 4.0]]",

    "E - Chemical compound":
        'water: mol = compound("water")',

    "F - Formatted scientific output":
        'print(f"Energy: {energy.to(eV)}")',

    "G - Multiline expression":
        "x = (\n"
        "    5 + 3\n"
        ") * 2",

    "H - Multiline comment":
        'x = 5\n'
        '"""This is a\n'
        'multiline comment"""\n'
        'y = 10',

    "I - Multiple dedents":
        "if x > 5:\n"
        "    if y > 3:\n"
        "        print(y)\n"
        "print(0)",

    "J - Inconsistent dedent":
        "if x > 5:\n"
        "        print(x)\n"
        "    print(0)",

    "K - Missing closing delimiter":
        "x = (5 + 3",

    "L - Unexpected closing delimiter":
        "x = 5 + 3)",

    "M - Indentation jump":
        "if x > 5:\n"
        "        print(x)",

    "N - Tab indentation":
        "if x > 5:\n"
        "\tprint(x)",

    "O - Comment-only source":
        '"""This is a comment"""',

    "P - Unterminated formatted string":
        'print(f"Value: {x',
            
    "Q - Multiline matrix":
        "matrix = [\n"
        "    [1.0, 2.0],\n"
        "    [3.0, 4.0]\n"
        "]",

    "R - Comment inside block":
        "if x > 5:\n"
        '    """Comment inside block"""\n'
        "    print(x)\n"
        "print(0)",

    "S - Windows line endings":
        "x = 5\r\ny = 10\r\n",

    "T - Delimiters inside string":
        'print("[(Hello)]")',

    "U - Escaped newline in f-string":
        r'print(f"Value: {x}\n")',

    "V - Whitespace-only source":
        "    \n\n    ",

    "W - Missing indentation":
        "if x > 5:\nprint(x)"

}


def is_structural(token):
    if token.type == "NEWLINE":
        return token.lexeme == "\n"

    return token.type in (
        "INDENT",
        "DEDENT",
        "EOF",
        "INDENTATION_ERROR"
    )


for name, source in test_cases.items():

    print("\n" + "=" * 60)
    print(name)
    print("Source:", repr(source))
    print("=" * 60)

    original = [
    (token.type, token.lexeme)
    for token in tokenize(source, parser_mode=True)
    ]
    
    prepared = prepare_tokens(source)

    for token in prepared:
        print(token)

    assert all(
        isinstance(token, Token)
        for token in prepared
    ), "Mixed token formats detected."

    has_indentation_error = any(
        token.type == "INDENTATION_ERROR"
        for token in prepared
    )
    
    expected_indentation_errors = {"J", "M", "N"}

    assert has_indentation_error == (
        name[0] in expected_indentation_errors
    ), f"Unexpected indentation behavior in {name}"

    if not has_indentation_error:

        preserved = [
            (token.type, token.lexeme)
            for token in prepared
            if not is_structural(token)
        ]

        assert original == preserved, (
            "Original lexical tokens were modified or lost."
        )

        assert prepared[-1].type == "EOF", (
            "Missing EOF token."
        )

        print("\nToken preservation: PASSED")

    else:
        print("\nIndentation error detected.")

    structural = [
        token.type
        for token in prepared
        if is_structural(token)
    ]

    print("Structural sequence:", structural)


print("\nEdge-case testing completed.")
