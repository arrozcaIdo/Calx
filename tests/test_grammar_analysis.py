"""
Regression tests for FIRST and FOLLOW analysis.
"""

import unittest

from syntax_analyzer.grammar.grammar import Grammar, EPSILON

from syntax_analyzer.grammar.grammar_analysis import (
    END_MARKER,
    first_of_sequence,
    compute_first_sets,
    compute_follow_sets
)

from syntax_analyzer.grammar.statement_rules import (
    build_statement_grammar
)


class TestGrammarAnalysis(unittest.TestCase):

    def setUp(self):

        self.grammar = Grammar("S")

        self.grammar.add_productions({
            "S": [("A", "B")],
            "A": [("a",), EPSILON],
            "B": [("b",), EPSILON]
        })

        self.grammar.finalize()

        self.first = compute_first_sets(self.grammar)

        self.follow = compute_follow_sets(
            self.grammar,
            self.first
        )

    # FIRST set tests

    def test_terminal_first(self):

        self.assertEqual(self.first["a"], {"a"})

    def test_nullable_first(self):

        self.assertEqual(
            self.first["A"],
            {"a", EPSILON}
        )

    def test_multiple_nullable_symbols(self):

        self.assertEqual(
            self.first["S"],
            {"a", "b", EPSILON}
        )

    # Sequence FIRST tests

    def test_empty_sequence(self):

        self.assertEqual(
            first_of_sequence((), self.first),
            {EPSILON}
        )

    def test_nullable_sequence(self):

        self.assertEqual(
            first_of_sequence(("A", "B"), self.first),
            {"a", "b", EPSILON}
        )

    def test_nonnullable_sequence(self):

        self.assertEqual(
            first_of_sequence(("a", "B"), self.first),
            {"a"}
        )

    # FOLLOW set tests

    def test_start_symbol_follow(self):

        self.assertEqual(
            self.follow["S"],
            {END_MARKER}
        )

    def test_nullable_suffix_follow(self):

        self.assertEqual(
            self.follow["A"],
            {"b", END_MARKER}
        )

    def test_last_symbol_follow(self):

        self.assertEqual(
            self.follow["B"],
            {END_MARKER}
        )

    def test_epsilon_excluded_from_follow(self):

        self.assertTrue(all(
            EPSILON not in symbols
            for symbols in self.follow.values()
        ))

    # Fixed-point iteration tests

    def test_indirect_first_propagation(self):

        grammar = Grammar("S")

        grammar.add_productions({
            "S": [("A",)],
            "A": [("B",)],
            "B": [("C",)],
            "C": [("x",)]
        })

        grammar.finalize()

        first = compute_first_sets(grammar)

        self.assertEqual(first["S"], {"x"})

    def test_indirect_follow_propagation(self):

        grammar = Grammar("S")

        grammar.add_productions({
            "C": [("x",)],
            "B": [("C",)],
            "A": [("B",)],
            "S": [("A", "z")]
        })

        grammar.finalize()

        first = compute_first_sets(grammar)

        follow = compute_follow_sets(grammar, first)

        self.assertEqual(follow["C"], {"z"})

    def test_nonnullable_suffix(self):

        grammar = Grammar("S")

        grammar.add_productions({
            "S": [("A", "B")],
            "A": [("a",), EPSILON],
            "B": [("b",)]
        })

        grammar.finalize()

        first = compute_first_sets(grammar)

        follow = compute_follow_sets(grammar, first)

        self.assertEqual(first["S"], {"a", "b"})

        self.assertEqual(follow["A"], {"b"})

    def test_recursive_first(self):

        grammar = Grammar("S")

        grammar.add_productions({
            "S": [("S", "a"), ("b",)]
        })

        grammar.finalize()

        first = compute_first_sets(grammar)

        self.assertEqual(first["S"], {"b"})


class TestCalxGrammarAnalysis(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.grammar = build_statement_grammar()

        cls.first = compute_first_sets(cls.grammar)

        cls.follow = compute_follow_sets(
            cls.grammar,
            cls.first
        )

    def test_first_coverage(self):

        self.assertEqual(
            set(self.first),
            self.grammar.terminals
            | self.grammar.nonterminals
        )

    def test_follow_coverage(self):

        self.assertEqual(
            set(self.follow),
            self.grammar.nonterminals
        )

    def test_nonempty_first_sets(self):

        self.assertTrue(all(
            self.first[symbol]
            for symbol in self.grammar.nonterminals
        ))

    def test_nonempty_follow_sets(self):

        self.assertTrue(all(
            self.follow[symbol]
            for symbol in self.grammar.nonterminals
        ))

    def test_first_contains_valid_symbols(self):

        allowed = self.grammar.terminals | {EPSILON}

        self.assertTrue(all(
            symbols <= allowed
            for symbols in self.first.values()
        ))

    def test_follow_contains_valid_symbols(self):

        allowed = self.grammar.terminals | {END_MARKER}

        self.assertTrue(all(
            symbols <= allowed
            for symbols in self.follow.values()
        ))

    def test_program_follow(self):

        self.assertEqual(
            self.follow[self.grammar.start_symbol],
            {END_MARKER}
        )

    def test_program_not_nullable(self):

        self.assertNotIn(
            EPSILON,
            self.first[self.grammar.start_symbol]
        )

    def test_statement_first(self):

        expected = {
            "ID",
            "print",
            "run",
            "if",
            "for",
            "reaction",
            "theory",
            "task",
            "def",
            "return",
        }

        self.assertEqual(
            self.first["statement"],
            expected
        )


if __name__ == "__main__":

    unittest.main()
