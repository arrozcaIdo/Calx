
"""
Regression tests for Calx syntax diagnostics.
"""

import unittest

from syntax_analyzer.calx_parser import (
    CalxParser,
    ParseError
)

from syntax_analyzer.tokens.token_model import Token

from syntax_analyzer.diagnostics import (
    describe_terminal,
    describe_expected,
    get_source_line,
    build_diagnostic,
    format_diagnostic
)


# ==================================================
# TERMINAL DESCRIPTION TESTS
# ==================================================

class TestTerminalDescriptions(unittest.TestCase):

    def test_identifier_description(self):

        self.assertEqual(
            describe_terminal("ID"),
            "identifier"
        )


    def test_literal_description(self):

        self.assertEqual(
            describe_terminal("INT_LIT"),
            "integer literal"
        )


    def test_symbol_description(self):

        self.assertEqual(
            describe_terminal(")"),
            "')'"
        )


    def test_expected_deduplication(self):

        self.assertEqual(
            describe_expected(
                ("ID", "ID", "INT_LIT")
            ),
            ("identifier", "integer literal")
        )


# ==================================================
# SOURCE LOCATION TESTS
# ==================================================

class TestSourceLocation(unittest.TestCase):

    def test_first_line(self):

        self.assertEqual(
            get_source_line("print(5)", 1),
            "print(5)"
        )


    def test_multiple_lines(self):

        self.assertEqual(
            get_source_line(
                "print(5)\nprint(3)", 2
            ),
            "print(3)"
        )


    def test_windows_line_endings(self):

        self.assertEqual(
            get_source_line(
                "print(5)\r\nprint(3)", 2
            ),
            "print(3)"
        )


    def test_invalid_line(self):

        self.assertIsNone(
            get_source_line("print(5)", 0)
        )

        self.assertIsNone(
            get_source_line("print(5)", 2)
        )


    def test_missing_source(self):

        self.assertIsNone(
            get_source_line(None, 1)
        )


# ==================================================
# DIAGNOSTIC CLASSIFICATION TESTS
# ==================================================

class TestDiagnosticClassification(unittest.TestCase):

    def test_expected_expression(self):

        error = ParseError(
            "Missing operand",
            Token("DELIM_RPAREN", ")", 1, 11),
            ("ID", "INT_LIT", "FLOAT_LIT")
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "EXPECTED_EXPRESSION"
        )


    def test_expected_terminal(self):

        error = ParseError(
            "Terminal mismatch",
            Token("INT_LIT", "5", 1, 7),
            ("(",)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "EXPECTED_TERMINAL"
        )


    def test_unexpected_eof(self):

        error = ParseError(
            "Unexpected EOF",
            Token("EOF", "", 1, 8),
            (")",)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "UNEXPECTED_EOF"
        )


    def test_invalid_indentation(self):

        error = ParseError(
            "Invalid indentation",
            Token(
                "INDENTATION_ERROR",
                "Invalid indentation",
                2, 1
            )
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "INVALID_INDENTATION"
        )


    def test_unexpected_indent(self):

        error = ParseError(
            "Unexpected indentation",
            Token("INDENT", "    ", 1, 1)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "UNEXPECTED_INDENT"
        )


    def test_unexpected_dedent(self):

        error = ParseError(
            "Unexpected dedent",
            Token("DEDENT", "", 2, 1)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "UNEXPECTED_DEDENT"
        )


    def test_expected_indent(self):

        error = ParseError(
            "Missing block",
            Token("IDENTIFIER", "x", 2, 1),
            ("INDENT",)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "EXPECTED_INDENT"
        )


    def test_unexpected_input(self):

        error = ParseError(
            "Unexpected input after program.",
            Token("IDENTIFIER", "x", 2, 1),
            ("EOF",)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "UNEXPECTED_INPUT"
        )


    def test_invalid_token_stream(self):

        error = ParseError(
            "Token stream must end with "
            "exactly one EOF marker.",
            None,
            ("EOF",)
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "INVALID_TOKEN_STREAM"
        )


    def test_parser_fallback(self):

        error = ParseError(
            "Unexpected empty parser stack.",
            None
        )

        diagnostic = build_diagnostic(error)

        self.assertEqual(
            diagnostic.code,
            "PARSER_ERROR"
        )


# ==================================================
# DIAGNOSTIC FORMATTING TESTS
# ==================================================

class TestDiagnosticFormatting(unittest.TestCase):

    def setUp(self):

        self.error = ParseError(
            "Raw parser error",
            Token("DELIM_RPAREN", ")", 1, 11),
            ("ID", "INT_LIT", "FLOAT_LIT")
        )

        self.diagnostic = build_diagnostic(
            self.error,
            "print(5 + )"
        )


    def test_source_highlighting(self):

        output = format_diagnostic(
            self.diagnostic
        )

        self.assertIn(
            "1 | print(5 + )",
            output
        )

        self.assertIn(
            "  | " + " " * 10 + "^",
            output
        )


    def test_location_display(self):

        output = format_diagnostic(
            self.diagnostic
        )

        self.assertIn(
            "Line 1, Column 11",
            output
        )


    def test_debug_information(self):

        output = format_diagnostic(
            self.diagnostic,
            debug=True
        )

        self.assertIn(
            "Diagnostic code: EXPECTED_EXPRESSION",
            output
        )

        self.assertIn(
            "Raw parser error: Raw parser error",
            output
        )


    def test_normal_mode_hides_raw_error(self):

        output = format_diagnostic(
            self.diagnostic
        )

        self.assertNotIn(
            "Raw parser error",
            output
        )


    def test_expected_terminal_limit(self):

        error = ParseError(
            "Unexpected token",
            Token("IDENTIFIER", "x", 1, 1),
            tuple(str(i) for i in range(12))
        )

        diagnostic = build_diagnostic(error)

        normal = format_diagnostic(
            diagnostic
        )

        debug = format_diagnostic(
            diagnostic,
            debug=True
        )

        self.assertIn(
            "(and 4 more)",
            normal
        )

        self.assertNotIn(
            "(and 4 more)",
            debug
        )

        self.assertEqual(
            len(diagnostic.expected),
            12
        )


# ==================================================
# PARSER INTEGRATION TESTS
# ==================================================

class TestParserDiagnostics(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.parser = CalxParser()


    def test_valid_program(self):

        result = self.parser.parse_source(
            "print(5 + 3)"
        )

        self.assertTrue(result.accepted)
        self.assertIsNone(result.diagnostic)
        self.assertIsNone(result.error)
        self.assertIsNotNone(result.tree)


    def test_missing_operand(self):

        result = self.parser.parse_source(
            "print(5 + )"
        )

        self.assertFalse(result.accepted)

        self.assertEqual(
            result.diagnostic.code,
            "EXPECTED_EXPRESSION"
        )

        self.assertEqual(
            result.diagnostic.column,
            11
        )


    def test_missing_parenthesis(self):

        result = self.parser.parse_source(
            "print(5 + 3"
        )

        self.assertFalse(result.accepted)

        self.assertEqual(
            result.diagnostic.code,
            "UNEXPECTED_EOF"
        )

        self.assertEqual(
            result.diagnostic.column,
            12
        )


    def test_indentation_error(self):

        result = self.parser.parse_source(
            "  print(5)"
        )

        self.assertFalse(result.accepted)

        self.assertEqual(
            result.diagnostic.code,
            "INVALID_INDENTATION"
        )


    def test_multiline_error_location(self):

        result = self.parser.parse_source(
            "print(5)\nprint(3 + )"
        )

        self.assertFalse(result.accepted)

        self.assertEqual(
            result.diagnostic.line,
            2
        )

        self.assertEqual(
            result.diagnostic.column,
            11
        )

        self.assertEqual(
            result.diagnostic.source_line,
            "print(3 + )"
        )


    def test_raw_error_preserved(self):

        result = self.parser.parse_source(
            "print(5 + )"
        )

        self.assertIsNotNone(result.error)

        self.assertEqual(
            result.diagnostic.raw_message,
            result.error.message
        )

        self.assertIsNone(result.tree)


if __name__ == "__main__":

    unittest.main()
