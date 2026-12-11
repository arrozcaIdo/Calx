
"""
Tests for the complete original Calx CFG.
"""
from syntax_analyzer.grammar.grammar import Grammar, EPSILON

from syntax_analyzer.grammar.grammar_adaptation import (
    build_adapted_grammar,
    build_transformed_grammar,
    find_direct_left_recursion,
    eliminate_direct_left_recursion,
    find_nullable_nonterminals,
    find_left_recursive_nonterminals
)

from syntax_analyzer.grammar.grammar_adaptation import (
    longest_common_prefix,
    find_common_prefixes,
    left_factor_grammar,
    build_factored_grammar
)


from syntax_analyzer.grammar.grammar_rules import (
    GRAMMAR_SECTIONS,
    build_original_grammar
)


EXPECTED_COUNTS = {
    "Program Structure and Blocks": (7, 20),
    "Declaration Statements": (5, 9),
    "Types, Dimensions, and Units": (7, 58),
    "Assignment Statements": (2, 6),
    "Input/Output Statements": (4, 6),
    "Conditional Statements": (4, 8),
    "Looping Statements": (1, 1),
    "Domain-Specific Blocks": (23, 37),
    "Expressions": (13, 36),
    "Literals, Lists, and Calls": (7, 25),
    "Function Definitions and Returns": (2, 6)
}

from syntax_analyzer.grammar.grammar_adaptation import validate_final_grammar

grammar = build_original_grammar()


# ==================================================
# TEST A: SECTION COUNTS
# ==================================================

print("=" * 60)
print("A - Grammar section counts")
print("=" * 60)

assert len(GRAMMAR_SECTIONS) == 11

assert set(GRAMMAR_SECTIONS) == set(EXPECTED_COUNTS)

for name, rules in GRAMMAR_SECTIONS.items():

    nonterminal_count = len(rules)

    production_count = sum(
        len(alternatives)
        for alternatives in rules.values()
    )

    actual = (
        nonterminal_count,
        production_count
    )

    expected = EXPECTED_COUNTS[name]

    print(
        f"{name:<32}"
        f" NT: {nonterminal_count:<3}"
        f" P: {production_count}"
    )

    assert actual == expected, (
        f"{name}: expected {expected}, got {actual}"
    )

print("\nPASSED")


# ==================================================
# TEST B: START SYMBOL
# ==================================================

assert grammar.start_symbol == "program"

assert grammar.is_nonterminal("program")

print("\nB - Start symbol: PASSED")


# ==================================================
# TEST C: NONTERMINAL COUNT
# ==================================================

expected_nonterminals = sum(
    counts[0]
    for counts in EXPECTED_COUNTS.values()
)

assert len(grammar.nonterminals) == expected_nonterminals

print("C - Nonterminal count: PASSED")


# ==================================================
# TEST D: PRODUCTION COUNT
# ==================================================

expected_productions = sum(
    counts[1]
    for counts in EXPECTED_COUNTS.values()
)

actual_productions = sum(
    len(alternatives)
    for alternatives in grammar.productions.values()
)

assert actual_productions == expected_productions

print("D - Production count: PASSED")


# ==================================================
# TEST E: NO DUPLICATE NONTERMINAL DEFINITIONS
# ==================================================

registered = set()

for name, rules in GRAMMAR_SECTIONS.items():

    duplicates = registered.intersection(rules)

    assert not duplicates, (
        f"Duplicate definitions in {name}: "
        f"{duplicates}"
    )

    registered.update(rules)

print("E - Unique nonterminal definitions: PASSED")


# ==================================================
# TEST F: TERMINAL IDENTIFICATION
# ==================================================

expected_terminals = {
    "ID",
    "INT_LIT",
    "FLOAT_LIT",
    "STR_LIT",
    "FSTR_LIT",
    "NEWLINE",
    "INDENT",
    "DEDENT",
    "+",
    "-",
    "*",
    "/",
    "^",
    "@",
    "if",
    "for",
    "reaction",
    "theory",
    "task",
    "Kelvin",
    "mol"
}

assert expected_terminals.issubset(grammar.terminals)

print("F - Terminal identification: PASSED")


# ==================================================
# TEST G: DISJOINT SYMBOL SETS
# ==================================================

assert not grammar.terminals.intersection(
    grammar.nonterminals
)

print("G - Disjoint symbol sets: PASSED")


# ==================================================
# TEST H: PRESERVATION OF ORIGINAL PRODUCTIONS
# ==================================================

for rules in GRAMMAR_SECTIONS.values():

    for left, alternatives in rules.items():

        assert grammar.get_productions(left) == alternatives

print("H - Original production preservation: PASSED")


# ==================================================
# TEST I: REACHABILITY
# ==================================================

reachable = {grammar.start_symbol}

pending = [grammar.start_symbol]

while pending:

    current = pending.pop()

    for production in grammar.get_productions(current):

        for symbol in production:

            if (
                grammar.is_nonterminal(symbol)
                and symbol not in reachable
            ):

                reachable.add(symbol)

                pending.append(symbol)

unreachable = grammar.nonterminals - reachable

assert not unreachable, (
    f"Unreachable nonterminals: {unreachable}"
)

print("I - Nonterminal reachability: PASSED")


# ==================================================
# TEST J: PRODUCTIVITY
# ==================================================

productive = set()

changed = True

while changed:

    changed = False

    for left, alternatives in grammar.productions.items():

        if left in productive:
            continue

        for production in alternatives:

            if all(
                grammar.is_terminal(symbol)
                or symbol in productive
                for symbol in production
            ):

                productive.add(left)

                changed = True

                break

unproductive = grammar.nonterminals - productive

assert not unproductive, (
    f"Unproductive nonterminals: {unproductive}"
)

print("J - Nonterminal productivity: PASSED")


# ==================================================
# SUMMARY
# ==================================================

print("\n" + "=" * 60)
print("COMPLETE ORIGINAL GRAMMAR SUMMARY")
print("=" * 60)

print("Sections:", len(GRAMMAR_SECTIONS))

print("Start symbol:", grammar.start_symbol)

print("Nonterminals:", len(grammar.nonterminals))

print("Terminals:", len(grammar.terminals))

print("Productions:", actual_productions)

print("Reachable nonterminals:", len(reachable))

print("Productive nonterminals:", len(productive))

print("\nAll complete grammar tests passed.")



# ==================================================
# GRAMMAR TRANSFORMATION TESTS
# ==================================================

adapted = build_adapted_grammar()

# Save the original production structure.

original_snapshot = {
    left: alternatives.copy()
    for left, alternatives in adapted.productions.items()
}

transformed = eliminate_direct_left_recursion(adapted)


# Test 1: Start symbol preservation

assert transformed.start_symbol == adapted.start_symbol

print("T1 - Start symbol preservation: PASSED")


# Test 2: Original grammar remains unchanged

assert adapted.productions == original_snapshot

assert transformed is not adapted

print("T2 - Original grammar preservation: PASSED")


# Test 3: Terminal preservation

assert transformed.terminals == adapted.terminals

assert len(transformed.terminals) == 126

print("T3 - Terminal preservation: PASSED")


# Test 4: Nonterminal count

assert len(transformed.nonterminals) == 97

assert adapted.nonterminals <= transformed.nonterminals

print("T4 - Nonterminal preservation: PASSED")


# Test 5: Production count

production_count = sum(
    len(alternatives)
    for alternatives in transformed.productions.values()
)

assert production_count == 241

print("T5 - Production count: PASSED")


# Test 6: Direct left recursion elimination

assert not find_direct_left_recursion(transformed)

print("T6 - Direct left recursion elimination: PASSED")


# Test 7: General left recursion elimination

assert not find_left_recursive_nonterminals(transformed)

print("T7 - General left recursion audit: PASSED")


# Test 8: Nullable nonterminal verification

nullable = find_nullable_nonterminals(transformed)

assert len(nullable) == 20

assert "program" not in nullable

print("T8 - Nullable nonterminals: PASSED")


# Test 9: Generated helper nonterminals

recursive_rules = find_direct_left_recursion(adapted)

expected_helpers = {
    f"{left}_tail"
    for left in recursive_rules
}

actual_helpers = (
    transformed.nonterminals - adapted.nonterminals
)

assert actual_helpers == expected_helpers

assert len(actual_helpers) == 18

print("T9 - Generated helper nonterminals: PASSED")


# Test 10: Epsilon production in every helper

for helper in actual_helpers:

    assert EPSILON in transformed.get_productions(helper)

print("T10 - Helper epsilon productions: PASSED")


# Test 11: Unaffected production preservation

for left, alternatives in adapted.productions.items():

    if left not in recursive_rules:

        assert (
            transformed.get_productions(left)
            == alternatives
        )

print("T11 - Unaffected productions: PASSED")


# Test 12: Transformed production verification

for left, alternatives in adapted.productions.items():

    if left not in recursive_rules:
        continue

    helper = f"{left}_tail"

    expected_main = []
    expected_tail = []

    for right in alternatives:

        if right and right[0] == left:

            expected_tail.append(
                right[1:] + (helper,)
            )

        else:

            expected_main.append(
                right + (helper,)
            )

    expected_tail.append(EPSILON)

    assert (
        transformed.get_productions(left)
        == expected_main
    )

    assert (
        transformed.get_productions(helper)
        == expected_tail
    )

print("T12 - Transformed production verification: PASSED")


# ==================================================
# INDEPENDENT ALGORITHM TESTS
# ==================================================

def create_test_grammar(start, productions):

    grammar = Grammar(start)

    grammar.add_productions(productions)

    grammar.finalize()

    return grammar


# Test 13: Direct left recursion detection
#
# A -> A x | y

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("A", "x"),
            ("y",)
        ]
    }
)

assert find_direct_left_recursion(grammar) == {
    "A": [("A", "x")]
}

assert find_left_recursive_nonterminals(grammar) == {
    "A"
}

print("T13 - Direct recursion detection: PASSED")


# Test 14: Indirect left recursion
#
# A -> B x | y
# B -> A z | w

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("B", "x"),
            ("y",)
        ],
        "B": [
            ("A", "z"),
            ("w",)
        ]
    }
)

assert not find_direct_left_recursion(grammar)

assert find_left_recursive_nonterminals(grammar) == {
    "A", "B"
}

print("T14 - Indirect recursion detection: PASSED")


# Test 15: Nullable-prefix left recursion
#
# A -> B A x | y
# B -> epsilon

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("B", "A", "x"),
            ("y",)
        ],
        "B": [
            EPSILON
        ]
    }
)

assert find_nullable_nonterminals(grammar) == {
    "B"
}

assert find_left_recursive_nonterminals(grammar) == {
    "A"
}

print("T15 - Nullable-prefix recursion: PASSED")


# Test 16: Transitive nullable detection
#
# A -> B C
# B -> epsilon
# C -> D
# D -> epsilon

grammar = create_test_grammar(
    "A",
    {
        "A": [("B", "C")],
        "B": [EPSILON],
        "C": [("D",)],
        "D": [EPSILON]
    }
)

assert find_nullable_nonterminals(grammar) == {
    "A", "B", "C", "D"
}

print("T16 - Transitive nullable detection: PASSED")


# Test 17: Valid right recursion
#
# A -> x A | y

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("x", "A"),
            ("y",)
        ]
    }
)

assert not find_left_recursive_nonterminals(grammar)

print("T17 - Right recursion preservation: PASSED")


# Test 18: Direct recursion transformation
#
# A -> A x | y

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("A", "x"),
            ("y",)
        ]
    }
)

result = eliminate_direct_left_recursion(grammar)

assert result.get_productions("A") == [
    ("y", "A_tail")
]

assert result.get_productions("A_tail") == [
    ("x", "A_tail"),
    EPSILON
]

assert not find_left_recursive_nonterminals(result)

print("T18 - Independent transformation: PASSED")


# Test 19: Nullable base alternative
#
# A -> A x | epsilon

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("A", "x"),
            EPSILON
        ]
    }
)

result = eliminate_direct_left_recursion(grammar)

assert result.get_productions("A") == [
    ("A_tail",)
]

assert result.get_productions("A_tail") == [
    ("x", "A_tail"),
    EPSILON
]

assert find_nullable_nonterminals(result) == {
    "A", "A_tail"
}

print("T19 - Nullable base transformation: PASSED")


# Test 20: Helper naming collision

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("A", "x"),
            ("A_tail",)
        ],
        "A_tail": [
            ("y",)
        ]
    }
)

result = eliminate_direct_left_recursion(grammar)

assert "A_tail_" in result.nonterminals

assert result.get_productions("A_tail") == [
    ("y",)
]

assert result.get_productions("A") == [
    ("A_tail", "A_tail_")
]

print("T20 - Helper naming collision: PASSED")


print("\n" + "=" * 60)

print("GRAMMAR TRANSFORMATION TEST SUMMARY")

print("=" * 60)

print("Calx transformation tests: 12")
print("Independent algorithm tests: 8")
print("Total transformation tests: 20")

print("\nAll grammar transformation tests passed.")


# ==================================================
# LEFT FACTORING TESTS
# ==================================================

transformed = build_transformed_grammar()

snapshot = {
    left: alternatives.copy()
    for left, alternatives in transformed.productions.items()
}

factored = left_factor_grammar(transformed)


# F1 - Longest common prefix

assert longest_common_prefix(
    ("read", "(", ")"),
    ("read", "(", "ordinary_string", ")")
) == ("read", "(")

print("F1 - Longest common prefix: PASSED")


# F2 - No common prefix

assert longest_common_prefix(
    ("x",),
    ("y",)
) == EPSILON

print("F2 - No common prefix: PASSED")


# F3 - Empty production

assert longest_common_prefix(
    EPSILON,
    ("x",)
) == EPSILON

print("F3 - Empty production: PASSED")


# F4 - Original common prefix audit

conflicts = find_common_prefixes(transformed)

assert len(conflicts) == 18

assert sum(
    len(prefixes)
    for prefixes in conflicts.values()
) == 22

print("F4 - Original common prefix audit: PASSED")


# F5 - Original grammar preservation

assert transformed.productions == snapshot

assert factored is not transformed

print("F5 - Original grammar preservation: PASSED")


# F6 - Start symbol preservation

assert factored.start_symbol == transformed.start_symbol

print("F6 - Start symbol preservation: PASSED")


# F7 - Terminal preservation

assert factored.terminals == transformed.terminals

assert len(factored.terminals) == 126

print("F7 - Terminal preservation: PASSED")


# F8 - Nonterminal preservation

assert transformed.nonterminals <= factored.nonterminals

print("F8 - Nonterminal preservation: PASSED")


# F9 - Common prefix elimination

assert not find_common_prefixes(factored)

print("F9 - Common prefix elimination: PASSED")


# F10 - Left recursion audit

assert not find_left_recursive_nonterminals(factored)

print("F10 - Left recursion audit: PASSED")


# F11 - Unaffected production preservation

for left, alternatives in transformed.productions.items():

    if left not in conflicts:

        assert (
            factored.get_productions(left)
            == alternatives
        )

print("F11 - Unaffected productions: PASSED")


# F12 - Independent factoring test
#
# A -> x y | x z

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("x", "y"),
            ("x", "z")
        ]
    }
)

result = left_factor_grammar(grammar)

assert result.get_productions("A") == [
    ("x", "A_factor")
]

assert result.get_productions("A_factor") == [
    ("y",),
    ("z",)
]

print("F12 - Independent factoring: PASSED")


# F13 - Epsilon suffix
#
# A -> x | x y

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("x",),
            ("x", "y")
        ]
    }
)

result = left_factor_grammar(grammar)

assert result.get_productions("A") == [
    ("x", "A_factor")
]

assert result.get_productions("A_factor") == [
    EPSILON,
    ("y",)
]

print("F13 - Epsilon suffix: PASSED")


# F14 - Multiple factoring levels
#
# A -> x y a | x y b | x z

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("x", "y", "a"),
            ("x", "y", "b"),
            ("x", "z")
        ]
    }
)

result = left_factor_grammar(grammar)

assert not find_common_prefixes(result)

assert len(result.nonterminals) == 3

assert result.terminals == grammar.terminals

print("F14 - Multiple factoring levels: PASSED")


# F15 - Unaffected grammar
#
# A -> x | y

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("x",),
            ("y",)
        ]
    }
)

result = left_factor_grammar(grammar)

assert result.productions == grammar.productions

print("F15 - Unaffected grammar: PASSED")


# F16 - Helper naming collision

grammar = create_test_grammar(
    "A",
    {
        "A": [
            ("x", "y"),
            ("x", "z")
        ],
        "A_factor": [
            ("w",)
        ]
    }
)

result = left_factor_grammar(grammar)

assert "A_factor_2" in result.nonterminals

assert result.get_productions("A_factor") == [
    ("w",)
]

print("F16 - Helper naming collision: PASSED")


# F17 - Idempotence
#
# Factoring an already factored grammar
# should not change it.

refactored = left_factor_grammar(factored)

assert refactored.productions == factored.productions

print("F17 - Idempotence: PASSED")


# F18 - Factored grammar builder

built = build_factored_grammar()

assert built.productions == factored.productions

print("F18 - Factored grammar builder: PASSED")


print("\n" + "=" * 60)
print("LEFT FACTORING TEST SUMMARY")
print("=" * 60)

print("Nonterminals:", len(factored.nonterminals))
print("Terminals:", len(factored.terminals))

print(
    "Productions:",
    sum(
        len(alternatives)
        for alternatives in factored.productions.values()
    )
)

print("Total left factoring tests: 18")

print("\nAll left factoring tests passed.")

assert validate_final_grammar(), "Final grammar validation failed."