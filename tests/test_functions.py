import unittest

from syntax_analyzer.calx_parser import CalxParser


class TestFunctionSyntax(unittest.TestCase):

    @classmethod
    def setUpClass(cls):
        cls.parser = CalxParser()

    def assertAccepted(self, source):
        result = self.parser.parse_source(source)

        self.assertTrue(
            result.accepted,
            msg=f"{source!r}: {result.error}"
        )

    def assertRejected(self, source):
        result = self.parser.parse_source(source)

        self.assertFalse(
            result.accepted,
            msg=f"Unexpectedly accepted: {source!r}"
        )

    # ==============================================
    # VALID FUNCTION DEFINITIONS
    # ==============================================

    def test_function_without_parameters(self):
        self.assertAccepted(
            "def calculate():\n"
            "    return 5"
        )

    def test_function_with_parameter(self):
        self.assertAccepted(
            "def calculate(x: Integer):\n"
            "    return x"
        )

    def test_function_with_return_type(self):
        self.assertAccepted(
            "def calculate() -> Integer:\n"
            "    return 5"
        )

    def test_function_with_parameters_and_return_type(self):
        self.assertAccepted(
            "def calculate(x: Integer, y: Integer) -> Integer:\n"
            "    return x + y"
        )

    def test_return_without_expression(self):
        self.assertAccepted(
            "def calculate():\n"
            "    return"
        )

    def test_return_arithmetic_expression(self):
        self.assertAccepted(
            "def calculate():\n"
            "    return 5 + 3 * 2"
        )

    def test_return_parenthesized_expression(self):
        self.assertAccepted(
            "def calculate():\n"
            "    return (5 + 3) * 2"
        )

    def test_multiple_functions(self):
        self.assertAccepted(
            "def first():\n"
            "    return 1\n"
            "def second():\n"
            "    return 2"
        )

    # ==============================================
    # INVALID FUNCTION DEFINITIONS
    # ==============================================

    def test_missing_function_name(self):
        self.assertRejected(
            "def ():\n"
            "    return 5"
        )

    def test_missing_colon(self):
        self.assertRejected(
            "def calculate()\n"
            "    return 5"
        )

    def test_missing_closing_parenthesis(self):
        self.assertRejected(
            "def calculate(:\n"
            "    return 5"
        )

    def test_missing_indentation(self):
        self.assertRejected(
            "def calculate():\n"
            "return 5"
        )

    def test_missing_function_body(self):
        self.assertRejected(
            "def calculate():"
        )

    def test_incomplete_return_expression(self):
        self.assertRejected(
            "def calculate():\n"
            "    return 5 +"
        )

    def test_missing_return_type(self):
        self.assertRejected(
            "def calculate() -> :\n"
            "    return 5"
        )

    # ==============================================
    # STANDALONE UNIT EXPRESSIONS
    # ==============================================

    def test_standalone_mass_unit(self):
        self.assertAccepted("print(kg)")

    def test_standalone_temperature_unit(self):
        self.assertAccepted("print(Kelvin)")

    def test_standalone_energy_unit(self):
        self.assertAccepted("print(Joule)")

    def test_unit_expression(self):
        self.assertAccepted("print(kg / mol)")

    # ==============================================
    # DIAGNOSTIC REGRESSION
    # ==============================================

    def test_missing_operand_diagnostic(self):
        result = self.parser.parse_source(
            "print(5 + )"
        )

        self.assertFalse(result.accepted)
        self.assertIsNotNone(result.diagnostic)

        self.assertEqual(
            result.diagnostic.code,
            "EXPECTED_EXPRESSION"
        )


if __name__ == "__main__":
    unittest.main()