
from lexical_analyzer.calx_lexer import tokenize
from syntax_analyzer.tokens.token_model import Token


test_cases = {
    "A - Ordinary string": 'print("Hello")',

    "B - Escaped characters": r'print("Hello\nWorld\tCalx")',

    "C - Formatted string": 'print(f"Result: {x + 5}")',

    "D - Multiple lines": 'x = 5\nprint(f"Value: {x}")',

    "E - Unterminated string": 'print("Hello',

    "F - Unterminated comment": '"""Unclosed comment',

    "G - Multiple expressions": 'print(f"{x} + {y}")'
}


for name, source in test_cases.items():
    print("\n" + "=" * 50)
    print(name)
    print("Source:", repr(source))
    print("=" * 50)

    original_tokens = tokenize(source)
    parser_tokens = tokenize(source, parser_mode=True)

    for token in parser_tokens:
        print(token)

    assert all(
        isinstance(token, Token)
        for token in parser_tokens
    ), "Mixed token formats detected."

    assert original_tokens == [
        (token.type, token.lexeme)
        for token in parser_tokens
    ], "Original lexer behavior changed."

    print("\nPASSED")


print("\nAll tests passed.")
