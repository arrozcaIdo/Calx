
"""
Tests for basic BNF terminal alignment.
"""
from syntax_analyzer.grammar.grammar_adaptation import build_adapted_grammar

from syntax_analyzer.grammar.grammar_alignment import (
    prepare_parser_input,
    align_tokens,
    find_unaligned_tokens
)

from syntax_analyzer.tokens.token_preparation import prepare_tokens


TEST_CASES = [

    (
        "A - Basic assignment",
        "x = 5 + 3",
        [
            "ID", "=", "INT_LIT", "+", "INT_LIT",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "B - Arithmetic precedence",
        "2 + 3 * 4 ^ 2",
        [
            "INT_LIT", "+", "INT_LIT",
            "*", "INT_LIT", "^", "INT_LIT",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "C - Grouped expression",
        "x = (5 + 3) * 2",
        [
            "ID", "=", "(", "INT_LIT",
            "+", "INT_LIT", ")", "*",
            "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    (
        "D - Typed declaration",
        "x: Integer = 10",
        [
            "ID", ":", "Integer", "=",
            "INT_LIT", "NEWLINE", "EOF"
        ]
    ),

    (
        "E - Scientific quantity",
        "temperature: Float[Temp] = 298.15 Kelvin",
        [
            "ID", ":", "Float", "[", "Temp",
            "]", "=", "FLOAT_LIT", "Kelvin",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "F - Unit projection",
        "energy.to(eV)",
        [
            "ID", ".", "to", "(", "eV", ")",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "G - Conditional block",
        "if x > 5:\n    print(x)",
        [
            "if", "ID", ">", "INT_LIT", ":",
            "NEWLINE", "INDENT",
            "print", "(", "ID", ")",
            "NEWLINE", "DEDENT", "EOF"
        ]
    ),

    (
        "H - Boolean expression",
        "x > 5 and not y == 2",
        [
            "ID", ">", "INT_LIT", "and",
            "not", "ID", "==", "INT_LIT",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "I - Vector literal",
        "[-0.8, 0.4, 0.4]",
        [
            "[", "-", "FLOAT_LIT", ",",
            "FLOAT_LIT", ",", "FLOAT_LIT", "]",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "J - Compound assignment",
        "x += 5",
        [
            "ID", "+=", "INT_LIT",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "K - Matrix multiplication operator",
        "x @ y",
        [
            "ID", "@", "ID",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "L - Molecular attribute",
        "water.molecular_weight",
        [
            "ID", ".", "molecular_weight",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "M - State flag",
        "result is converged",
        [
            "ID", "is", "converged",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "N - Duration literal",
        "01:30:00",
        [
            "DURATION_LIT", "NEWLINE", "EOF"
        ]
    ),

    (
        "O - Run statement",
        "run the simulation",
        [
            "run", "the", "ID",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "P - Compound unit expression",
        "energy.to(g / mol)",
        [
            "ID", ".", "to", "(",
            "g", "/", "mol", ")",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "Q - Molecular type",
        "water: mol",
        [
            "ID", ":", "mol",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "R - Empty input",
        "",
        ["EOF"]
    )
]


# ==================================================
# BASIC TERMINAL ALIGNMENT TESTS
# ==================================================

for name, source, expected in TEST_CASES:

    tokens = prepare_parser_input(source)

    actual = [
        token.terminal
        for token in tokens
    ]

    assert actual == expected, (
        f"\n{name}"
        f"\nExpected: {expected}"
        f"\nActual:   {actual}"
    )

    unaligned = find_unaligned_tokens(tokens)

    assert not unaligned, (
        f"{name}: Unexpected unaligned tokens: "
        f"{unaligned}"
    )

    print(f"{name}: PASSED")


# ==================================================
# TEST S: ORIGINAL TOKEN PRESERVATION
# ==================================================

original = prepare_tokens("x = 5 + 3")

aligned = align_tokens(original)

assert len(original) == len(aligned)

for old, new in zip(original, aligned):

    assert new.token is old

    assert new.type == old.type
    assert new.lexeme == old.lexeme
    assert new.line == old.line
    assert new.column == old.column

print("S - Original token preservation: PASSED")


# ==================================================
# TEST T: UNSUPPORTED GRAMMAR TERMINALS
# ==================================================

tokens = prepare_parser_input("while")

unaligned = find_unaligned_tokens(tokens)

assert len(unaligned) == 1

assert unaligned[0].terminal == "while"

print("T - Unsupported grammar terminal: PASSED")


# ==================================================
# TEST U: LEXICAL ERROR PRESERVATION
# ==================================================

tokens = prepare_parser_input("$")

unaligned = find_unaligned_tokens(tokens)

assert any(
    token.type == "LEXICAL_ERROR"
    for token in unaligned
)

print("U - Lexical error preservation: PASSED")


# ==================================================
# TEST V: DEFERRED STRING ALIGNMENT
# ==================================================

# ==================================================
# TEST V: STRING TERMINAL ALIGNMENT
# ==================================================

tokens = prepare_parser_input('print("Hello")')

actual = [
    token.terminal
    for token in tokens
]

assert actual == [
    "print",
    "(",
    "STRING_DEL",
    "STRING_LIT",
    "STRING_DEL",
    ")",
    "NEWLINE",
    "EOF"
]

assert not find_unaligned_tokens(tokens)

print("V - String terminal alignment: PASSED")


# ==================================================
# MATRIX ALIGNMENT TESTS
# ==================================================

MATRIX_TEST_CASES = [

    (
        "W - Integer matrix",
        "matrix = [[1, 2], [3, 4]]",
        [
            "ID", "=",
            "[", "[", "INT_LIT", ",", "INT_LIT", "]",
            ",",
            "[", "INT_LIT", ",", "INT_LIT", "]", "]",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "X - Negative matrix elements",
        "matrix = [[-1, 2]]",
        [
            "ID", "=",
            "[", "[", "-", "INT_LIT", ",", "INT_LIT",
            "]", "]", "NEWLINE", "EOF"
        ]
    ),

    (
        "Y - Multiline matrix",
        "matrix = [\n    [1, 2],\n    [3, 4]\n]",
        [
            "ID", "=",
            "[", "[", "INT_LIT", ",", "INT_LIT", "]",
            ",",
            "[", "INT_LIT", ",", "INT_LIT", "]", "]",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "Z - Missing comma",
        "matrix = [[1 2]]",
        [
            "ID", "=",
            "[", "[", "INT_LIT", "INT_LIT", "]", "]",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "AA - Trailing comma",
        "matrix = [[1,]]",
        [
            "ID", "=",
            "[", "[", "INT_LIT", ",", "]", "]",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "AB - Empty matrix row",
        "matrix = [[]]",
        [
            "ID", "=",
            "[", "[", "]", "]",
            "NEWLINE", "EOF"
        ]
    ),

    (
        "AC - Missing closing bracket",
        "matrix = [[1, 2]",
        [
            "ID", "=",
            "[", "[", "INT_LIT", ",", "INT_LIT", "]",
            "EOF"
        ]
    )
]


for name, source, expected in MATRIX_TEST_CASES:

    tokens = prepare_parser_input(source)

    actual = [
        token.terminal
        for token in tokens
    ]

    assert actual == expected, (
        f"\n{name}"
        f"\nExpected: {expected}"
        f"\nActual:   {actual}"
    )

    assert not find_unaligned_tokens(tokens)

    assert all(
        token.type != "MATRIX_LIT"
        for token in tokens
    )

    print(f"{name}: PASSED")


# Test AD: Lexical error inside matrix

tokens = prepare_parser_input(
    "matrix = [[1, $]]"
)

assert any(
    token.type == "LEXICAL_ERROR"
    for token in tokens
)

assert any(
    token.type == "LEXICAL_ERROR"
    for token in find_unaligned_tokens(tokens)
)

print("AD - Matrix lexical error preservation: PASSED")



# ==================================================
# TERMINAL COVERAGE AUDIT
# ==================================================

grammar = build_adapted_grammar()

# Terminals that require representative source
# samples rather than their literal names.

TERMINAL_SAMPLES = {

    "ID": "variable",

    "INT_LIT": "123",

    "FLOAT_LIT": "1.25",

    "DURATION_LIT": "01:30:00",

    "STRING_DEL": '"Hello"',

    "STRING_LIT": '"Hello"',

    "ESCAPED_NEWLINE": '"Hello\\nWorld"',

    "ESCAPED_TAB": '"Hello\\tWorld"',

    "FSTRING_START": 'f"Value: {x}"',

    "FSTRING_MID": 'f"Value: {x}"',

    "FSTRING_END": 'f"Value: {x}"',

    "NEWLINE": "x = 5",

    "INDENT": "if x > 5:\n    print(x)",

    "DEDENT": "if x > 5:\n    print(x)\nprint(0)",

    "to": "energy.to(eV)",

    "formula": "water.formula",

    "molecular_weight": "water.molecular_weight",

    "{": 'f"{x}"',

    "}": 'f"{x}"'
}


covered = set()

uncovered = {}


for terminal in sorted(grammar.terminals):

    # Most terminals can be tested directly using
    # their literal representation.

    source = TERMINAL_SAMPLES.get(
        terminal,
        terminal
    )

    tokens = prepare_parser_input(source)

    actual = [
        token.terminal
        for token in tokens
    ]

    if terminal in actual:

        covered.add(terminal)

    else:

        uncovered[terminal] = {
            "source": source,
            "actual": actual
        }


# ==================================================
# AUDIT RESULTS
# ==================================================

print("\n" + "=" * 60)

print("TERMINAL COVERAGE AUDIT")

print("=" * 60)

print("Required terminals:", len(grammar.terminals))

print("Covered terminals:", len(covered))

print("Uncovered terminals:", len(uncovered))

coverage = (
    len(covered) / len(grammar.terminals)
) * 100

print(f"Terminal coverage: {coverage:.2f}%")


if uncovered:

    print("\nUncovered terminals:")

    for terminal, details in uncovered.items():

        print(f"\nTerminal: {terminal!r}")

        print(f"Source:   {details['source']!r}")

        print(f"Actual:   {details['actual']}")

else:

    print("\nAll required grammar terminals are covered.")

assert not uncovered, (
    f"Uncovered grammar terminals: {sorted(uncovered)}"
)

# ==================================================
# SUMMARY
# ==================================================

print("\nBasic alignment tests: 18")
print("Additional interface tests: 4")
print("Matrix alignment tests:", len(MATRIX_TEST_CASES) + 1)

print("Total tests:", 22 + len(MATRIX_TEST_CASES) + 1)

print("\nAll grammar alignment tests passed.")