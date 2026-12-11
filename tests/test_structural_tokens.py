
from syntax_analyzer.tokens.token_preparation import prepare_tokens


test_cases = {
    "A - Simple statement":
        "x = 5 + 3",

    "B - Multiple statements":
        "x = 5\ny = 10",

    "C - Indented block":
        "if x > 5:\n    print(x)\nprint(0)",

    "D - Nested blocks":
        "if x > 5:\n"
        "    if y > 3:\n"
        "        print(y)\n"
        "    print(x)\n"
        "print(0)",

    "E - Multiline vector":
        "v = [\n    1,\n    2,\n    3\n]",

    "F - Escaped newline":
        r'print("Hello\nWorld")',

    "G - Blank lines":
        "x = 5\n\n\ny = 10\n",

    "H - Invalid indentation":
        "if x > 5:\n   print(x)",

    "I - Dedent at EOF":
        "if x > 5:\n    print(x)",

    "J - Empty source":
        ""
}


def structural_types(tokens):
    result = []

    for token in tokens:
        if token.type == "NEWLINE":
            if token.lexeme == "\n":
                result.append("NEWLINE")

        elif token.type in (
            "INDENT",
            "DEDENT",
            "EOF",
            "INDENTATION_ERROR"
        ):
            result.append(token.type)

    return result


expected = {
    "A": ["NEWLINE", "EOF"],
    "B": ["NEWLINE", "NEWLINE", "EOF"],
    "C": [
        "NEWLINE", "INDENT", "NEWLINE",
        "DEDENT", "NEWLINE", "EOF"
    ],
    "D": [
        "NEWLINE", "INDENT", "NEWLINE",
        "INDENT", "NEWLINE", "DEDENT",
        "NEWLINE", "DEDENT", "NEWLINE", "EOF"
    ],
    "E": ["NEWLINE", "EOF"],
    "F": ["NEWLINE", "EOF"],
    "G": ["NEWLINE", "NEWLINE", "EOF"],
    "H": ["NEWLINE", "INDENTATION_ERROR"],
    "I": [
        "NEWLINE", "INDENT", "NEWLINE",
        "DEDENT", "EOF"
    ],
    "J": ["EOF"]
}


for name, source in test_cases.items():
    print("\n" + "=" * 50)
    print(name)
    print("=" * 50)

    tokens = prepare_tokens(source)

    for token in tokens:
        print(token)

    actual = structural_types(tokens)
    target = expected[name[0]]

    assert actual == target, (
        f"\nExpected: {target}"
        f"\nActual:   {actual}"
    )

    print("\nPASSED")


print("\nAll structural token tests passed.")
