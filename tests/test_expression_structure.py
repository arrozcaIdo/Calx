
"""
Structural validation of Calx expression parse trees.

Checks operator precedence, grouping, recursive
operator chains, and postfix expression structure.
"""

import unittest

from syntax_analyzer.calx_parser import CalxParser


class TestExpressionStructure(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.parser = CalxParser()


    def parse_expression(self, expression):

        result = self.parser.parse_source(
            f"print({expression})"
        )

        self.assertTrue(
            result.accepted,
            str(result.error)
        )

        return result.tree.find("expression")


    # ==============================================
    # ARITHMETIC PRECEDENCE
    # ==============================================

    def test_multiplication_before_addition(self):

        tree = self.parse_expression("5 + 3 * 2")

        arithmetic = tree.find("arith_expr")
        tail = arithmetic.children[1]

        self.assertEqual(
            tail.children[0].symbol, "+"
        )

        right = tail.children[1]

        self.assertEqual(right.symbol, "term")
        self.assertEqual(right.text(), "3*2")
        self.assertIsNotNone(right.find("*"))


    def test_division_before_subtraction(self):

        tree = self.parse_expression("10 - 6 / 2")

        arithmetic = tree.find("arith_expr")
        tail = arithmetic.children[1]

        self.assertEqual(
            tail.children[0].symbol, "-"
        )

        self.assertEqual(
            tail.children[1].text(), "6/2"
        )


    def test_power_before_multiplication(self):

        tree = self.parse_expression("2 * 3 ^ 4")

        term = tree.find("term")
        tail = term.children[1]

        self.assertEqual(
            tail.children[0].symbol, "*"
        )

        right = tail.children[1]

        self.assertEqual(right.text(), "3^4")
        self.assertIsNotNone(right.find("^"))


    def test_matrix_before_multiplication(self):

        tree = self.parse_expression("a * b @ c")

        term = tree.find("term")
        tail = term.children[1]

        self.assertEqual(
            tail.children[1].text(), "b@c"
        )


    # ==============================================
    # PARENTHESES
    # ==============================================

    def test_parentheses_override_precedence(self):

        tree = self.parse_expression("(5 + 3) * 2")

        term = tree.find("term")
        left = term.children[0]

        self.assertEqual(left.text(), "(5+3)")

        self.assertEqual(
            left.find("expression").text(),
            "5+3"
        )

        self.assertEqual(
            term.children[1].children[0].symbol,
            "*"
        )


    def test_nested_parentheses(self):

        tree = self.parse_expression(
            "((5 + 3) * 2)"
        )

        expressions = tree.find_all("expression")

        self.assertEqual(
            [node.text() for node in expressions],
            ["((5+3)*2)", "(5+3)*2", "5+3"]
        )


    # ==============================================
    # OPERATOR CHAINS
    # ==============================================

    def test_subtraction_chain(self):

        tree = self.parse_expression("10 - 3 - 2")

        arithmetic = tree.find("arith_expr")

        first_tail = arithmetic.children[1]
        second_tail = first_tail.children[2]

        self.assertEqual(
            arithmetic.children[0].text(), "10"
        )

        self.assertEqual(
            first_tail.children[0].symbol, "-"
        )

        self.assertEqual(
            first_tail.children[1].text(), "3"
        )

        self.assertEqual(
            second_tail.children[0].symbol, "-"
        )

        self.assertEqual(
            second_tail.children[1].text(), "2"
        )


    def test_division_chain(self):

        tree = self.parse_expression("12 / 3 / 2")

        term = tree.find("term")

        first_tail = term.children[1]
        second_tail = first_tail.children[2]

        self.assertEqual(
            term.children[0].text(), "12"
        )

        self.assertEqual(
            first_tail.children[0].symbol, "/"
        )

        self.assertEqual(
            first_tail.children[1].text(), "3"
        )

        self.assertEqual(
            second_tail.children[0].symbol, "/"
        )

        self.assertEqual(
            second_tail.children[1].text(), "2"
        )


    def test_right_recursive_power(self):

        tree = self.parse_expression("2 ^ 3 ^ 2")

        powers = tree.find_all("power_expr")

        self.assertEqual(
            [node.text() for node in powers],
            ["2^3^2", "3^2", "2"]
        )


    # ==============================================
    # BOOLEAN AND RELATIONAL EXPRESSIONS
    # ==============================================

    def test_and_before_or(self):

        tree = self.parse_expression("x or y and z")

        tail = tree.children[1]

        self.assertEqual(
            tail.children[0].symbol, "or"
        )

        right = tail.children[1]

        self.assertEqual(right.symbol, "and_expr")
        self.assertEqual(right.text(), "yandz")
        self.assertIsNotNone(right.find("and"))


    def test_boolean_parentheses(self):

        tree = self.parse_expression(
            "(x or y) and z"
        )

        and_expr = tree.find("and_expr")

        self.assertEqual(
            and_expr.children[0].text(),
            "(xory)"
        )

        self.assertEqual(
            and_expr.children[1].children[0].symbol,
            "and"
        )


    def test_arithmetic_before_relational(self):

        tree = self.parse_expression(
            "x + 2 > y * 3"
        )

        relational = tree.find("rel_expr")

        arithmetic = relational.find_all(
            "arith_expr"
        )

        self.assertEqual(
            [node.text() for node in arithmetic],
            ["x+2", "y*3"]
        )

        self.assertIsNotNone(relational.find(">"))


    def test_nested_not(self):

        tree = self.parse_expression("not not x")

        nodes = tree.find_all("not_expr")

        self.assertEqual(
            [node.text() for node in nodes],
            ["notnotx", "notx", "x"]
        )


    # ==============================================
    # POSTFIX EXPRESSIONS
    # ==============================================

    def test_indexing_before_addition(self):

        tree = self.parse_expression(
            "values[0] + 2"
        )

        arithmetic = tree.find("arith_expr")

        self.assertEqual(
            arithmetic.children[0].text(),
            "values[0]"
        )

        self.assertIsNotNone(
            arithmetic.children[0].find("[")
        )


    def test_chained_indexing(self):

        tree = self.parse_expression(
            "matrix[0][1]"
        )

        postfix = tree.find("postfix_expr")

        self.assertEqual(
            len(postfix.find_all("[")), 2
        )

        self.assertEqual(
            [
                node.token.lexeme
                for node in postfix.find_all("INT_LIT")
            ],
            ["0", "1"]
        )


    def test_attribute_and_unit_projection(self):

        tree = self.parse_expression(
            "aspirin.molecular_weight.to(g / mol)"
        )

        postfix = tree.find("postfix_expr")

        self.assertIsNotNone(
            postfix.find("attribute")
        )

        self.assertIsNotNone(
            postfix.find("to")
        )

        self.assertEqual(
            postfix.find("unit_expr").text(),
            "g/mol"
        )


if __name__ == "__main__":

    unittest.main()
