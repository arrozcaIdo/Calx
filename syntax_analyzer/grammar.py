
"""
Context-free grammar representation for Calx.

Stores grammar symbols and production rules for
the table-driven PDA syntax analyzer.
"""


EPSILON = ()


class Grammar:

    def __init__(self, start_symbol):

        self.start_symbol = start_symbol

        self.nonterminals = set()
        self.terminals = set()
        self.productions = {}

    def add_production(self, left, right=EPSILON):
        """
        Register a production rule.

        Example:
            Expression -> Term ExpressionTail
        """

        if not isinstance(left, str) or not left:
            raise ValueError(
                "Production left side must be a nonempty string."
            )

        if not isinstance(right, (tuple, list)):
            raise TypeError(
                "Production right side must be a tuple or list."
            )

        if any(
            not isinstance(symbol, str) or not symbol
            for symbol in right
        ):
            raise ValueError(
                "Grammar symbols must be nonempty strings."
            )

        right = tuple(right)

        self.nonterminals.add(left)

        if left not in self.productions:
            self.productions[left] = []

        if right not in self.productions[left]:
            self.productions[left].append(right)

    def add_productions(self, productions):
        """
        Register multiple production rules.
        """

        for left, alternatives in productions.items():

            for right in alternatives:
                self.add_production(left, right)

    def finalize(self):
        """
        Identify terminal symbols after all
        productions have been registered.
        """

        if self.start_symbol not in self.nonterminals:
            raise ValueError(
                f"Undefined start symbol: {self.start_symbol}"
            )

        self.terminals.clear()

        for alternatives in self.productions.values():

            for production in alternatives:

                for symbol in production:

                    if symbol not in self.nonterminals:
                        self.terminals.add(symbol)

    def get_productions(self, nonterminal):
        """
        Return all productions of a nonterminal.
        """

        return self.productions.get(nonterminal, [])

    def is_terminal(self, symbol):
        return symbol in self.terminals

    def is_nonterminal(self, symbol):
        return symbol in self.nonterminals

    def display(self):
        """
        Display the grammar in readable notation.
        """

        print("Start symbol:", self.start_symbol)

        print(
            "Nonterminals:",
            sorted(self.nonterminals)
        )

        print(
            "Terminals:",
            sorted(self.terminals)
        )

        print("\nProduction rules:")

        for left, alternatives in self.productions.items():

            formatted = [
                " ".join(right) if right else "ε"
                for right in alternatives
            ]

            print(
                f"{left} -> {' | '.join(formatted)}"
            )
