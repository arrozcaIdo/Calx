
"""
Tests for Calx concrete syntax tree construction
and traversal utilities.
"""

import unittest

from syntax_analyzer.parse_tree import (
    ParseNode,
    format_tree
)

from syntax_analyzer.tokens.token_model import Token
from syntax_analyzer.tokens.token_preparation import prepare_tokens
from syntax_analyzer.tokens.terminals import get_bnf_terminal
from syntax_analyzer.calx_parser import CalxParser


# ==================================================
# PARSE NODE TESTS
# ==================================================

class TestParseNode(unittest.TestCase):

    def setUp(self):

        self.root = ParseNode("expression")

        self.left = ParseNode(
            "INT_LIT",
            token=Token("INT_LIT", "5", 1, 1)
        )

        self.operator = ParseNode(
            "+",
            token=Token("OP_PLUS", "+", 1, 3)
        )

        self.right = ParseNode(
            "INT_LIT",
            token=Token("INT_LIT", "3", 1, 5)
        )

        self.root.add_child(self.left)
        self.root.add_child(self.operator)
        self.root.add_child(self.right)


    def test_node_symbol(self):

        self.assertEqual(
            self.root.symbol,
            "expression"
        )


    def test_independent_children(self):

        first = ParseNode("A")
        second = ParseNode("B")

        first.add_child(ParseNode("C"))

        self.assertEqual(second.children, [])


    def test_child_order(self):

        self.assertEqual(
            self.root.children,
            [self.left, self.operator, self.right]
        )


    def test_walk_preorder(self):

        self.assertEqual(
            list(self.root.walk()),
            [
                self.root,
                self.left,
                self.operator,
                self.right
            ]
        )


    def test_find_first(self):

        self.assertIs(
            self.root.find("INT_LIT"),
            self.left
        )


    def test_find_missing(self):

        self.assertIsNone(
            self.root.find("missing")
        )


    def test_find_all(self):

        self.assertEqual(
            self.root.find_all("INT_LIT"),
            [self.left, self.right]
        )


    def test_tokens(self):

        self.assertEqual(
            self.root.tokens(),
            [
                self.left.token,
                self.operator.token,
                self.right.token
            ]
        )


    def test_text(self):

        self.assertEqual(
            self.root.text(),
            "5+3"
        )


    def test_leaf(self):

        self.assertTrue(self.left.is_leaf())
        self.assertFalse(self.root.is_leaf())


# ==================================================
# PDA TREE CONSTRUCTION TESTS
# ==================================================

class TestParserTree(unittest.TestCase):

    @classmethod
    def setUpClass(cls):

        cls.parser = CalxParser()


    def setUp(self):

        self.source = "print(5 + 3)"

        self.result = self.parser.parse_source(
            self.source,
            trace=True
        )

        self.tree = self.result.tree


    def test_accepted_tree(self):

        self.assertTrue(self.result.accepted)
        self.assertIsNotNone(self.tree)


    def test_root_symbol(self):

        self.assertEqual(
            self.tree.symbol,
            self.parser.grammar.start_symbol
        )


    def test_statement_node(self):

        self.assertIsNotNone(
            self.tree.find("statement")
        )


    def test_expression_node(self):

        self.assertIsNotNone(
            self.tree.find("expression")
        )


    def test_integer_literals(self):

        literals = self.tree.find_all("INT_LIT")

        self.assertEqual(
            [node.token.lexeme for node in literals],
            ["5", "3"]
        )


    def test_operator_node(self):

        operator = self.tree.find("+")

        self.assertIsNotNone(operator)
        self.assertEqual(operator.token.lexeme, "+")


    def test_token_order(self):

        expected = [
            (t.type, t.lexeme, t.line, t.column)
            for t in prepare_tokens(self.source)
            if t.type != "EOF"
        ]

        actual = [
            (t.type, t.lexeme, t.line, t.column)
            for t in self.tree.tokens()
        ]

        self.assertEqual(actual, expected)


    def test_original_token_identity(self):

        tokens = prepare_tokens(self.source)

        result = self.parser.parse(tokens)

        expected = [
            token
            for token in tokens
            if token.type != "EOF"
        ]

        actual = result.tree.tokens()

        self.assertEqual(len(actual), len(expected))

        for tree_token, original in zip(actual, expected):

            self.assertIs(tree_token, original)


    def test_terminal_symbols(self):

        for node in self.tree.walk():

            if node.token is not None:

                self.assertEqual(
                    node.symbol,
                    get_bnf_terminal(node.token)
                )

                self.assertTrue(node.is_leaf())


    def test_production_structure(self):

        grammar = self.parser.grammar

        for node in self.tree.walk():

            if grammar.is_nonterminal(node.symbol):

                production = tuple(
                    child.symbol
                    for child in node.children
                )

                self.assertIn(
                    production,
                    grammar.get_productions(node.symbol)
                )


    def test_epsilon_nodes(self):

        nullable_leaves = [
            node
            for node in self.tree.walk()
            if node.token is None
            and not node.children
        ]

        self.assertTrue(nullable_leaves)

        for node in nullable_leaves:

            self.assertIn(
                (),
                self.parser.grammar.get_productions(
                    node.symbol
                )
            )


    def test_eof_excluded(self):

        self.assertIsNone(
            self.tree.find("EOF")
        )


    def test_rejected_tree(self):

        result = self.parser.parse_source(
            "print(5 + )"
        )

        self.assertFalse(result.accepted)
        self.assertIsNone(result.tree)
        self.assertIsNotNone(result.error)


    def test_parser_reuse(self):

        first = self.parser.parse_source("print(5)")
        second = self.parser.parse_source("print(9)")

        self.assertTrue(first.accepted)
        self.assertTrue(second.accepted)

        self.assertIsNot(first.tree, second.tree)

        self.assertEqual(
            first.tree.find("INT_LIT").token.lexeme,
            "5"
        )

        self.assertEqual(
            second.tree.find("INT_LIT").token.lexeme,
            "9"
        )


    def test_tree_format(self):

        output = format_tree(self.tree)

        self.assertTrue(output.startswith("program"))
        self.assertIn("INT_LIT: '5'", output)
        self.assertIn("INT_LIT: '3'", output)


# ==================================================
# TEST ENTRY POINT
# ==================================================

if __name__ == "__main__":

    unittest.main()
