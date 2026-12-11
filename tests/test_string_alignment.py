
"""
Tests for ordinary and formatted string alignment.
"""

from syntax_analyzer.grammar.grammar_alignment import (
    prepare_parser_input,
    find_unaligned_tokens
)

from syntax_analyzer.grammar.grammar_rules import (
    build_original_grammar
)

from syntax_analyzer.grammar.grammar_adaptation import (
    build_adapted_grammar,
    adapt_string_grammar,
    STRING_RULES
)


# ==================================================
# GRAMMAR ADAPTATION TESTS
# ==================================================

original = build_original_grammar()

adapted = adapt_string_grammar(original)


# Test A: Original grammar preservation

assert "STR_LIT" in original.terminals
assert "FSTR_LIT" in original.terminals

assert len(original.nonterminals) == 75

print("A - Original grammar preservation: PASSED")


# Test B: Abstract terminal replacement

assert "STR_LIT" not in adapted.terminals
assert "FSTR_LIT" not in adapted.terminals

print("B - Abstract terminal replacement: PASSED")


# Test C: New string nonterminals

assert set(STRING_RULES).issubset(
    adapted.nonterminals
)

print("C - String nonterminals: PASSED")


# Test D: Grammar counts

production_count = sum(
    len(rules)
    for rules in adapted.productions.values()
)

assert len(adapted.nonterminals) == 79

assert production_count == 223

assert len(adapted.terminals) == 126

print("D - Adapted grammar counts: PASSED")


# Test E: String production preservation

for left, alternatives in STRING_RULES.items():

    assert adapted.get_productions(left) == alternatives

print("E - String productions: PASSED")


# Test F: Embedded expression support

assert (
    "{",
    "expression",
    "}",
    "fstring_content"
) in adapted.get_productions("fstring_content")

print("F - Embedded expression support: PASSED")


# ==================================================
# TOKEN ALIGNMENT TESTS
# ==================================================

TEST_CASES = [

    (
        "G - Ordinary string",
        '"Hello"',
        [
            "STRING_DEL",
            "STRING_LIT",
            "STRING_DEL",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "H - Empty string",
        '""',
        [
            "STRING_DEL",
            "STRING_DEL",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "I - Escaped newline",
        '"Hello\\nWorld"',
        [
            "STRING_DEL",
            "STRING_LIT",
            "ESCAPED_NEWLINE",
            "STRING_LIT",
            "STRING_DEL",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "J - Escaped tab",
        '"Hello\\tWorld"',
        [
            "STRING_DEL",
            "STRING_LIT",
            "ESCAPED_TAB",
            "STRING_LIT",
            "STRING_DEL",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "K - Formatted string",
        'f"Result: {2 + 3}"',
        [
            "FSTRING_START",
            "FSTRING_MID",
            "{",
            "INT_LIT",
            "+",
            "INT_LIT",
            "}",
            "FSTRING_END",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "L - Empty formatted string",
        'f""',
        [
            "FSTRING_START",
            "FSTRING_END",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "M - Multiple interpolations",
        'f"{x} and {y}"',
        [
            "FSTRING_START",
            "{",
            "ID",
            "}",
            "FSTRING_MID",
            "{",
            "ID",
            "}",
            "FSTRING_END",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "N - Unit projection in formatted string",
        'f"Energy: {energy.to(eV)}"',
        [
            "FSTRING_START",
            "FSTRING_MID",
            "{",
            "ID",
            ".",
            "to",
            "(",
            "eV",
            ")",
            "}",
            "FSTRING_END",
            "NEWLINE",
            "EOF"
        ]
    ),

    (
        "O - Escaped newline in formatted string",
        'f"Result:\\n{x}"',
        [
            "FSTRING_START",
            "FSTRING_MID",
            "ESCAPED_NEWLINE",
            "{",
            "ID",
            "}",
            "FSTRING_END",
            "NEWLINE",
            "EOF"
        ]
    )
]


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

    assert not find_unaligned_tokens(tokens)

    print(f"{name}: PASSED")


# ==================================================
# MALFORMED STRING TOKEN PRESERVATION
# ==================================================

# These tests verify that malformed input is preserved
# for the future syntax analyzer.
#
# They do not perform syntax validation yet.


# Test P: Missing ordinary closing quote

tokens = prepare_parser_input('"Hello')

terminals = [
    token.terminal
    for token in tokens
]

assert terminals.count("STRING_DEL") == 1

assert terminals[-1] == "EOF"

print("P - Missing ordinary closing quote: PASSED")


# Test Q: Missing formatted closing quote

tokens = prepare_parser_input('f"Result: {x}')

terminals = [
    token.terminal
    for token in tokens
]

assert "FSTRING_START" in terminals

assert "FSTRING_END" not in terminals

assert terminals[-1] == "EOF"

print("Q - Missing formatted closing quote: PASSED")


# Test R: Missing interpolation closing brace

tokens = prepare_parser_input('f"Result: {x')

terminals = [
    token.terminal
    for token in tokens
]

assert "{" in terminals

assert "}" not in terminals

assert terminals[-1] == "EOF"

print("R - Missing interpolation brace: PASSED")


# Test S: Incomplete embedded expression

tokens = prepare_parser_input('f"{2 + }"')

terminals = [
    token.terminal
    for token in tokens
]

assert terminals == [
    "FSTRING_START",
    "{",
    "INT_LIT",
    "+",
    "}",
    "FSTRING_END",
    "NEWLINE",
    "EOF"
]

print("S - Incomplete embedded expression: PASSED")


# Test T: Empty interpolation

tokens = prepare_parser_input('f"{}"')

terminals = [
    token.terminal
    for token in tokens
]

assert terminals == [
    "FSTRING_START",
    "{",
    "}",
    "FSTRING_END",
    "NEWLINE",
    "EOF"
]

print("T - Empty interpolation: PASSED")


# ==================================================
# SUMMARY
# ==================================================

print("\nAdapted grammar summary:")

print("Nonterminals:", len(adapted.nonterminals))

print("Terminals:", len(adapted.terminals))

print("Productions:", production_count)

print("\nAll string alignment tests passed.")
