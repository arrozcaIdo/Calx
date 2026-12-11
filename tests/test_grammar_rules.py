
"""
Tests for the original Calx BNF production rules.
"""

from syntax_analyzer.grammar.grammar import Grammar

from syntax_analyzer.grammar.grammar_rules import (
    START_SYMBOL,
    PROGRAM_RULES,
    EXPRESSION_RULES
)


grammar = Grammar(START_SYMBOL)

grammar.add_productions(PROGRAM_RULES)
grammar.add_productions(EXPRESSION_RULES)


# Test A: Start symbol
assert grammar.start_symbol == "program"
print("A - Start symbol: PASSED")


# Test B: Program structure
assert grammar.get_productions("program") == [
    ("statement_list",)
]
print("B - Program structure: PASSED")


# Test C: Statement list
assert grammar.get_productions("statement_list") == [
    ("statement_list", "statement"),
    ("statement",)
]
print("C - Statement list: PASSED")


# Test D: Indentation-based blocks
assert grammar.get_productions("block") == [
    ("NEWLINE", "INDENT", "statement_list", "DEDENT")
]
print("D - Indentation-based blocks: PASSED")


# Test E: Arithmetic expressions
assert grammar.get_productions("arith_expr") == [
    ("arith_expr", "+", "term"),
    ("arith_expr", "-", "term"),
    ("term",)
]
print("E - Arithmetic expressions: PASSED")


# Test F: Multiplicative expressions
assert grammar.get_productions("term") == [
    ("term", "*", "matmul_expr"),
    ("term", "/", "matmul_expr"),
    ("term", "%", "matmul_expr"),
    ("matmul_expr",)
]
print("F - Multiplicative expressions: PASSED")


# Test G: Right-recursive exponentiation
assert grammar.get_productions("power_expr") == [
    ("postfix_expr", "^", "power_expr"),
    ("postfix_expr",)
]
print("G - Exponentiation: PASSED")


# Test H: Boolean expressions
assert grammar.get_productions("expression") == [
    ("expression", "or", "and_expr"),
    ("and_expr",)
]
print("H - Boolean expressions: PASSED")


# Test I: Number of registered nonterminals
assert len(grammar.nonterminals) == 20
print("I - Nonterminal count: PASSED")


# Test J: Number of registered productions
production_count = sum(
    len(alternatives)
    for alternatives in grammar.productions.values()
)

assert production_count == 56, (
    f"Expected 56 productions, got {production_count}"
)
print("J - Production count: PASSED")

assert sum(
    len(rules) for rules in PROGRAM_RULES.values()
) == 20

assert sum(
    len(rules) for rules in EXPRESSION_RULES.values()
) == 36

print("K - Individual section counts: PASSED")

print("\nGrammar summary:")
print("Start symbol:", grammar.start_symbol)
print("Nonterminals:", len(grammar.nonterminals))
print("Productions:", production_count)

print("\nAll original grammar tests passed.")
