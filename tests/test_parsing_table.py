"""
Tests for predictive parsing table construction,
production selection, and LL(1) conflict detection.
"""

import unittest

from syntax_analyzer.grammar.grammar import Grammar, EPSILON

from syntax_analyzer.grammar.grammar_analysis import (
    END_MARKER,
    compute_first_sets,
    compute_follow_sets
)

from syntax_analyzer.grammar.parsing_table import (
    compute_select_set,
    build_parsing_table,
    find_table_conflicts,
    classify_conflict,
    is_ll1,
    get_production,
    get_expected_terminals
)

from syntax_analyzer.grammar.statement_rules import (
    build_statement_grammar
)


def make_grammar(rules, start="S"):

    grammar = Grammar(start)

    grammar.add_productions(rules)

    grammar.finalize()

    return grammar


# ==================================================
# GENERAL PARSING TABLE TESTS
# ==================================================

class TestParsingTable(unittest.TestCase):

    def setUp(self):

        self.grammar = make_grammar({
            "S": [("A", "b")],
            "A": [("a",), EPSILON]
        })

        self.first = compute_first_sets(self.grammar)

        self.follow = compute_follow_sets(
            self.grammar,
            self.first
        )

        self.table = build_parsing_table(self.grammar)

    def test_terminal_select(self):

        self.assertEqual(
            compute_select_set(
                "A", ("a",),
                self.first, self.follow
            ),
            {"a"}
        )

    def test_epsilon_select(self):

        self.assertEqual(
            compute_select_set(
                "A", EPSILON,
                self.first, self.follow
            ),
            {"b"}
        )

    def test_start_production(self):

        self.assertEqual(
            get_production(self.table, "S", "a"),
            ("A", "b")
        )

    def test_terminal_production(self):

        self.assertEqual(
            get_production(self.table, "A", "a"),
            ("a",)
        )

    def test_epsilon_production(self):

        self.assertEqual(
            get_production(self.table, "A", "b"),
            EPSILON
        )

    def test_missing_entry(self):

        self.assertIsNone(
            get_production(self.table, "A", END_MARKER)
        )

    def test_expected_terminals(self):

        self.assertEqual(
            get_expected_terminals(self.table, "A"),
            {"a", "b"}
        )

    def test_valid_ll1_grammar(self):

        self.assertTrue(is_ll1(self.table))

    def test_eof_selection(self):

        grammar = make_grammar({
            "S": [("a",), EPSILON]
        })

        table = build_parsing_table(grammar)

        self.assertEqual(
            get_production(table, "S", END_MARKER),
            EPSILON
        )

    def test_first_first_conflict(self):

        grammar = make_grammar({
            "S": [("a",), ("a", "b")]
        })

        table = build_parsing_table(grammar)

        conflicts = find_table_conflicts(table)

        self.assertIn(("S", "a"), conflicts)

        self.assertFalse(is_ll1(table))

        first = compute_first_sets(grammar)

        follow = compute_follow_sets(grammar, first)

        result = classify_conflict(
            "S",
            "a",
            grammar.get_productions("S"),
            first,
            follow
        )

        self.assertEqual(result, {"FIRST/FIRST"})

    def test_first_follow_conflict(self):

        grammar = make_grammar({
            "S": [("A", "a")],
            "A": [("a",), EPSILON]
        })

        table = build_parsing_table(grammar)

        conflicts = find_table_conflicts(table)

        self.assertIn(("A", "a"), conflicts)

    def test_conflicting_lookup(self):

        grammar = make_grammar({
            "S": [("a",), ("a", "b")]
        })

        table = build_parsing_table(grammar)

        with self.assertRaises(ValueError):

            get_production(table, "S", "a")

    def test_conflict_classification(self):

        grammar = make_grammar({
            "S": [("A", "a")],
            "A": [("a",), EPSILON]
        })

        first = compute_first_sets(grammar)

        follow = compute_follow_sets(grammar, first)

        result = classify_conflict(
            "A",
            "a",
            grammar.get_productions("A"),
            first,
            follow
        )

        self.assertEqual(
            result,
            {"FIRST/FOLLOW"}
        )

    def test_follow_follow_conflict(self):

        grammar = make_grammar({
            "S": [("A",)],
            "A": [("B",), ("C",)],
            "B": [EPSILON],
            "C": [EPSILON]
        })

        first = compute_first_sets(grammar)

        follow = compute_follow_sets(grammar, first)

        table = build_parsing_table(grammar)

        self.assertIn(
            ("A", END_MARKER),
            find_table_conflicts(table)
        )

        result = classify_conflict(
            "A",
            END_MARKER,
            grammar.get_productions("A"),
            first,
            follow
        )

        self.assertEqual(
            result,
            {"FOLLOW/FOLLOW"}
        )


# ==================================================
# COMPLETE CALX GRAMMAR TESTS
# ==================================================

class TestCalxParsingTable(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.grammar = build_statement_grammar()

        cls.table = build_parsing_table(cls.grammar)

    def test_nonempty_table(self):

        self.assertTrue(self.table)

    def test_valid_nonterminals(self):

        self.assertTrue(all(
            left in self.grammar.nonterminals
            for left, lookahead in self.table
        ))

    def test_valid_lookahead(self):

        allowed = self.grammar.terminals | {END_MARKER}

        self.assertTrue(all(
            lookahead in allowed
            for left, lookahead in self.table
        ))

    def test_valid_productions(self):

        for (left, lookahead), candidates in self.table.items():

            for right in candidates:

                self.assertIn(
                    right,
                    self.grammar.get_productions(left)
                )

    def test_no_epsilon_lookahead(self):

        self.assertTrue(all(
            lookahead != EPSILON
            for left, lookahead in self.table
        ))

    def test_program_entry(self):

        self.assertEqual(
            get_production(self.table, "program", "ID"),
            ("statement_list",)
        )

    def test_program_expected_terminals(self):

        expected = {
            "ID", "print", "run", "if",
            "for", "reaction", "theory", "task",
            "def", "return",
        }

        self.assertEqual(
            get_expected_terminals(self.table, "program"),
            expected
        )


if __name__ == "__main__":

    unittest.main()
