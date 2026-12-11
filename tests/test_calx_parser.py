"""
Tests for the Calx table-driven predictive PDA.
"""

import unittest

from syntax_analyzer.grammar.grammar import Grammar, EPSILON

from syntax_analyzer.tokens.token_model import Token

from syntax_analyzer.calx_parser import CalxParser


# ==================================================
# TEST HELPERS
# ==================================================

def make_grammar(rules, start="S"):

    grammar = Grammar(start)

    grammar.add_productions(rules)

    grammar.finalize()

    return grammar


def make_tokens(*symbols):

    return [
        Token(symbol, symbol, 1, index + 1)
        for index, symbol in enumerate(symbols)
    ]


# ==================================================
# GENERAL PDA TESTS
# ==================================================

class TestPredictivePDA(unittest.TestCase):

    def setUp(self):

        grammar = make_grammar({
            "S": [("A", "b")],
            "A": [("a",), EPSILON]
        })

        self.parser = CalxParser(grammar)


    def test_valid_input(self):

        result = self.parser.parse(
            make_tokens("a", "b", "EOF")
        )

        self.assertTrue(result.accepted)


    def test_valid_epsilon_input(self):

        result = self.parser.parse(
            make_tokens("b", "EOF")
        )

        self.assertTrue(result.accepted)


    def test_missing_production(self):

        result = self.parser.parse(
            make_tokens("c", "EOF")
        )

        self.assertFalse(result.accepted)

        self.assertIsNotNone(result.error)

        self.assertEqual(
            set(result.error.expected),
            {"a", "b"}
        )


    def test_terminal_mismatch(self):

        result = self.parser.parse(
            make_tokens("a", "c", "EOF")
        )

        self.assertFalse(result.accepted)

        self.assertEqual(
            result.error.expected,
            ("b",)
        )


    def test_unexpected_eof(self):

        result = self.parser.parse(
            make_tokens("a", "EOF")
        )

        self.assertFalse(result.accepted)


    def test_extra_input(self):

        result = self.parser.parse(
            make_tokens("a", "b", "c", "EOF")
        )

        self.assertFalse(result.accepted)

        self.assertEqual(
            result.error.expected,
            ("EOF",)
        )


    def test_missing_eof(self):

        result = self.parser.parse(
            make_tokens("a", "b")
        )

        self.assertFalse(result.accepted)


    def test_multiple_eof_markers(self):

        result = self.parser.parse(
            make_tokens("b", "EOF", "EOF")
        )

        self.assertFalse(result.accepted)


    def test_empty_token_stream(self):

        result = self.parser.parse([])

        self.assertFalse(result.accepted)


    def test_consumed_tokens(self):

        result = self.parser.parse(
            make_tokens("a", "b", "EOF")
        )

        self.assertEqual(result.consumed, 3)


    def test_trace_actions(self):

        result = self.parser.parse(
            make_tokens("a", "b", "EOF"),
            trace=True
        )

        actions = [
            entry.action
            for entry in result.trace
        ]

        self.assertEqual(
            actions,
            [
                "EXPAND",
                "EXPAND",
                "MATCH",
                "MATCH",
                "ACCEPT"
            ]
        )


    def test_epsilon_trace(self):

        result = self.parser.parse(
            make_tokens("b", "EOF"),
            trace=True
        )

        actions = [
            entry.action
            for entry in result.trace
        ]

        self.assertEqual(
            actions,
            [
                "EXPAND",
                "EPSILON",
                "MATCH",
                "ACCEPT"
            ]
        )


    def test_epsilon_does_not_consume(self):

        result = self.parser.parse(
            make_tokens("b", "EOF"),
            trace=True
        )

        epsilon_step = result.trace[1]

        next_step = result.trace[2]

        self.assertEqual(
            epsilon_step.position,
            next_step.position
        )


    def test_trace_disabled(self):

        result = self.parser.parse(
            make_tokens("a", "b", "EOF")
        )

        self.assertEqual(result.trace, [])


    def test_parser_reuse(self):

        first = self.parser.parse(
            make_tokens("a", "b", "EOF")
        )

        second = self.parser.parse(
            make_tokens("b", "EOF")
        )

        self.assertTrue(first.accepted)

        self.assertTrue(second.accepted)


    def test_conflicting_grammar_rejected(self):

        grammar = make_grammar({
            "S": [("a",), ("a", "b")]
        })

        with self.assertRaises(ValueError):

            CalxParser(grammar)


    def test_nullable_start_symbol(self):

        grammar = make_grammar({
            "S": [EPSILON]
        })

        parser = CalxParser(grammar)

        result = parser.parse(
            make_tokens("EOF")
        )

        self.assertTrue(result.accepted)


# ==================================================
# ACTUAL CALX INTEGRATION TESTS
# ==================================================

class TestCalxParser(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.parser = CalxParser()


    def test_print_integer(self):

        result = self.parser.parse_source(
            "print(5)"
        )

        self.assertTrue(
            result.accepted,
            result.error
        )


    def test_print_addition(self):

        result = self.parser.parse_source(
            "print(5 + 3)"
        )

        self.assertTrue(
            result.accepted,
            result.error
        )


    def test_print_multiplication(self):

        result = self.parser.parse_source(
            "print(5 * 3)"
        )

        self.assertTrue(
            result.accepted,
            result.error
        )


    def test_multiple_statements(self):

        result = self.parser.parse_source(
            "print(5)\nprint(3)"
        )

        self.assertTrue(
            result.accepted,
            result.error
        )


    def test_missing_operand(self):

        result = self.parser.parse_source(
            "print(5 + )"
        )

        self.assertFalse(result.accepted)


    def test_missing_closing_parenthesis(self):

        result = self.parser.parse_source(
            "print(5 + 3"
        )

        self.assertFalse(result.accepted)


    def test_missing_opening_parenthesis(self):

        result = self.parser.parse_source(
            "print 5)"
        )

        self.assertFalse(result.accepted)


    def test_empty_program(self):

        result = self.parser.parse_source("")

        self.assertFalse(result.accepted)


    def test_invalid_indentation(self):

        result = self.parser.parse_source(
            "  print(5)"
        )

        self.assertFalse(result.accepted)

        self.assertIn(
            "Indentation",
            result.error.message
        )


    def test_error_position(self):

        result = self.parser.parse_source(
            "print(5 + )"
        )

        self.assertFalse(result.accepted)

        self.assertIsNotNone(result.error.token)

        self.assertEqual(
            result.error.token.line,
            1
        )


    def test_actual_execution_trace(self):

        result = self.parser.parse_source(
            "print(5 + 3)",
            trace=True
        )

        self.assertTrue(
            result.accepted,
            result.error
        )

        self.assertEqual(
            result.trace[0].stack,
            ("EOF", "program")
        )

        self.assertEqual(
            result.trace[-1].action,
            "ACCEPT"
        )


if __name__ == "__main__":

    unittest.main()
