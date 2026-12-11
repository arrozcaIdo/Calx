
"""
Concrete syntax tree structures for the Calx language.

Provides grammar nodes, token storage, and traversal
utilities for syntax and semantic analysis.
"""

from dataclasses import dataclass, field
from typing import Optional

from syntax_analyzer.tokens.token_model import Token


# ==================================================
# PARSE TREE NODE
# ==================================================

@dataclass
class ParseNode:

    symbol: str
    children: list = field(default_factory=list)
    token: Optional[Token] = None


    def add_child(self, child):
        """Append a child node."""

        self.children.append(child)


    def walk(self):
        """Visit nodes in depth-first preorder."""

        stack = [self]

        while stack:

            node = stack.pop()

            yield node

            stack.extend(reversed(node.children))


    def find(self, symbol):
        """Return the first matching node, or None."""

        for node in self.walk():

            if node.symbol == symbol:
                return node

        return None


    def find_all(self, symbol):
        """Return all nodes with the given symbol."""

        return [
            node
            for node in self.walk()
            if node.symbol == symbol
        ]


    def tokens(self):
        """Return matched tokens in source order."""

        return [
            node.token
            for node in self.walk()
            if node.token is not None
        ]


    def text(self):
        """Return the concatenated token lexemes."""

        return "".join(
            token.lexeme
            for token in self.tokens()
        )


    def is_leaf(self):
        """Check whether this node has no children."""

        return not self.children


# ==================================================
# PARSE TREE DISPLAY
# ==================================================

def format_tree(root):
    """Return an indented representation of a tree."""

    lines = []

    stack = [(root, 0)]

    while stack:

        node, depth = stack.pop()

        prefix = "    " * depth

        if node.token is not None:

            label = (
                f"{node.symbol}: "
                f"{node.token.lexeme!r}"
            )

        else:

            label = node.symbol

        lines.append(prefix + label)

        for child in reversed(node.children):

            stack.append((child, depth + 1))

    return "\n".join(lines)
