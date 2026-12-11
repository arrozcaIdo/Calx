
"""
Tests for the Calx CFG representation.
"""

from syntax_analyzer.grammar.grammar import Grammar, EPSILON


grammar = Grammar("Expression")


grammar.add_productions({

    "Expression": [
        ("Term", "ExpressionTail")
    ],

    "ExpressionTail": [
        ("PLUS", "Term", "ExpressionTail"),
        EPSILON
    ],

    "Term": [
        ("INT_LIT",)
    ]

})


grammar.finalize()

grammar.display()


# Test A: Start symbol
assert grammar.start_symbol == "Expression"
print("\nA - Start symbol: PASSED")


# Test B: Nonterminals
assert grammar.nonterminals == {
    "Expression",
    "ExpressionTail",
    "Term"
}
print("B - Nonterminals: PASSED")


# Test C: Terminals
assert grammar.terminals == {
    "PLUS",
    "INT_LIT"
}
print("C - Terminals: PASSED")


# Test D: Production retrieval
assert grammar.get_productions("Expression") == [
    ("Term", "ExpressionTail")
]
print("D - Production retrieval: PASSED")


# Test E: Epsilon production
assert EPSILON in grammar.get_productions(
    "ExpressionTail"
)
print("E - Epsilon production: PASSED")


# Test F: Terminal identification
assert grammar.is_terminal("PLUS")
assert not grammar.is_terminal("Expression")
print("F - Terminal identification: PASSED")


# Test G: Nonterminal identification
assert grammar.is_nonterminal("Term")
assert not grammar.is_nonterminal("INT_LIT")
print("G - Nonterminal identification: PASSED")


# Test H: Duplicate production prevention
grammar.add_production("Term", ("INT_LIT",))

assert len(grammar.get_productions("Term")) == 1
print("H - Duplicate prevention: PASSED")


# Test I: Undefined start symbol
invalid_grammar = Grammar("Undefined")

invalid_grammar.add_production(
    "Expression",
    ("INT_LIT",)
)

try:
    invalid_grammar.finalize()

except ValueError:
    print("I - Undefined start symbol: PASSED")

else:
    raise AssertionError(
        "Undefined start symbol was accepted."
    )


# Test J: Invalid production format
try:
    grammar.add_production("Term", "INT_LIT")

except TypeError:
    print("J - Invalid production format: PASSED")

else:
    raise AssertionError(
        "Invalid production format was accepted."
    )


print("\nAll grammar representation tests passed.")
