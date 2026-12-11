"""
Table-driven predictive PDA for the Calx language.

Recognizes prepared token streams using an LL(1)
grammar and predictive parsing table.
"""

from dataclasses import dataclass, field
from typing import Optional

from syntax_analyzer.tokens.token_model import Token
from syntax_analyzer.parse_tree import ParseNode

from syntax_analyzer.diagnostics import (
    SyntaxDiagnostic,
    build_diagnostic,
    format_diagnostic
)

from syntax_analyzer.tokens.token_preparation import (
    prepare_tokens
)

from syntax_analyzer.tokens.terminals import (
    get_bnf_terminal
)

from syntax_analyzer.grammar.grammar import EPSILON

from syntax_analyzer.grammar.grammar_analysis import (
    END_MARKER
)

from syntax_analyzer.grammar.statement_rules import (
    build_statement_grammar
)

from syntax_analyzer.grammar.parsing_table import (
    build_parsing_table,
    find_table_conflicts,
    get_production,
    get_expected_terminals
)


# ==================================================
# PARSER DATA STRUCTURES
# ==================================================

@dataclass
class ParseError:

    message: str
    token: Optional[Token]
    expected: tuple = ()


@dataclass
class ParseStep:

    step: int
    stack: tuple
    position: int
    lookahead: str
    action: str
    production: Optional[tuple] = None


@dataclass
class ParseResult:

    accepted: bool
    consumed: int
    error: Optional[ParseError] = None
    trace: list = field(default_factory=list)
    tree: Optional[ParseNode] = None
    diagnostic: Optional[SyntaxDiagnostic] = None


# ==================================================
# PREDICTIVE PDA
# ==================================================

class CalxParser:

    def __init__(self, grammar=None):

        if grammar is None:
            grammar = build_statement_grammar()

        self.grammar = grammar

        self.table = build_parsing_table(grammar)

        conflicts = find_table_conflicts(self.table)

        if conflicts:
            raise ValueError(
                "Cannot initialize PDA with "
                "an unresolved LL(1) grammar."
            )

        if END_MARKER in grammar.terminals:
            raise ValueError(
                "EOF is reserved as the PDA end marker."
            )


    # ==============================================
    # SOURCE CODE ENTRY POINT
    # ==============================================

    def parse_source(self, source, trace=False):
        """
        Prepare source tokens, execute the PDA,
        and generate syntax diagnostics.
        """

        tokens = prepare_tokens(source)

        result = self.parse(
            tokens,
            trace=trace
        )

        if result.error is not None:

            result.diagnostic = build_diagnostic(
                result.error,
                source
            )

        return result


    # ==============================================
    # CORE PDA EXECUTION
    # ==============================================

    def parse(self, tokens, trace=False):
        """
        Recognize a prepared token stream.

        Stack top is the last element of the list.
        """

        tokens = list(tokens)

        terminals = [
            get_bnf_terminal(token)
            for token in tokens
        ]

        history = []

        # Validate the prepared input stream.

        for token in tokens:

            if token.type == "INDENTATION_ERROR":

                return ParseResult(
                    accepted=False,
                    consumed=0,
                    error=ParseError(
                        message=token.lexeme,
                        token=token
                    )
                )

        if (
            not terminals
            or terminals[-1] != END_MARKER
            or terminals.count(END_MARKER) != 1
        ):

            return ParseResult(
                accepted=False,
                consumed=0,
                error=ParseError(
                    message=(
                        "Token stream must end with "
                        "exactly one EOF marker."
                    ),
                    token=tokens[-1] if tokens else None,
                    expected=(END_MARKER,)
                )
            )

        # Initialize the PDA configuration.

        stack = [
            END_MARKER,
            self.grammar.start_symbol
        ]

        root = ParseNode(self.grammar.start_symbol)

        node_stack = [
            None,
            root
        ]

        position = 0
        step = 0

        # Record the configuration before each operation.

        def record(action, production=None):

            nonlocal step

            step += 1

            if trace:

                history.append(
                    ParseStep(
                        step=step,
                        stack=tuple(stack),
                        position=position,
                        lookahead=terminals[position],
                        action=action,
                        production=production
                    )
                )

        # Construct a rejected parsing result.

        def reject(message, expected=()):

            record("REJECT")

            return ParseResult(
                accepted=False,
                consumed=position,
                error=ParseError(
                    message=message,
                    token=tokens[position],
                    expected=tuple(sorted(expected))
                ),
                trace=history
            )


        # ==========================================
        # PDA TRANSITION LOOP
        # ==========================================

        while stack:

            top = stack[-1]

            current_node = node_stack[-1]

            lookahead = terminals[position]


            # --------------------------------------
            # CASE 1: END MARKER
            # --------------------------------------

            if top == END_MARKER:

                if lookahead == END_MARKER:

                    record("ACCEPT")

                    stack.pop()
                    node_stack.pop()

                    position += 1

                    return ParseResult(
                        accepted=True,
                        consumed=position,
                        trace=history,
                        tree=root
                    )

                return reject(
                    "Unexpected input after program.",
                    expected=(END_MARKER,)
                )


            # --------------------------------------
            # CASE 2: NONTERMINAL EXPANSION
            # --------------------------------------

            if self.grammar.is_nonterminal(top):

                production = get_production(
                    self.table,
                    top,
                    lookahead
                )

                if production is None:

                    expected = get_expected_terminals(
                        self.table,
                        top
                    )

                    return reject(
                        f"No production for {top!r} "
                        f"with lookahead {lookahead!r}.",
                        expected=expected
                    )


                # Epsilon transition.

                if production == EPSILON:

                    record(
                        "EPSILON",
                        production
                    )

                    stack.pop()
                    node_stack.pop()

                    continue

                # Normal production expansion.

                record(
                    "EXPAND",
                    production
                )

                stack.pop()
                node_stack.pop()

                children = [
                    ParseNode(symbol)
                    for symbol in production
                ]

                current_node.children.extend(children)

                stack.extend(
                    reversed(production)
                )

                node_stack.extend(
                    reversed(children)
                )

                continue


            # --------------------------------------
            # CASE 3: TERMINAL MATCHING
            # --------------------------------------

            if top == lookahead:

                record("MATCH")

                current_node.token = tokens[position]

                stack.pop()
                node_stack.pop()

                position += 1

                continue


            # --------------------------------------
            # CASE 4: TERMINAL MISMATCH
            # --------------------------------------

            return reject(
                f"Expected {top!r}, "
                f"but found {lookahead!r}.",
                expected=(top,)
            )


        # Defensive fallback for invalid configurations.

        return ParseResult(
            accepted=False,
            consumed=position,
            error=ParseError(
                message="Unexpected empty parser stack.",
                token=None
            ),
            trace=history
        )


# ==================================================
# PARSER RESULT DISPLAY
# ==================================================

def display_parse_result(result, detailed=False):

    print("=" * 65)
    print("CALX PDA SYNTAX ANALYSIS")
    print("=" * 65)

    print(
        "Status:",
        "ACCEPTED" if result.accepted else "REJECTED"
    )

    print("Consumed tokens:", result.consumed)

    if result.trace:
        print("PDA operations:", len(result.trace))

    if result.error:

        diagnostic = result.diagnostic

        if diagnostic is None:

            diagnostic = build_diagnostic(
                result.error
            )

        print("-" * 65)

        print(
            format_diagnostic(
                diagnostic,
                debug=detailed
            )
        )

    if detailed and result.trace:

        print("-" * 65)
        print("PDA EXECUTION TRACE")
        print("-" * 65)

        for entry in result.trace:

            print(
                f"{entry.step:03} | "
                f"{entry.action:<8} | "
                f"Top: {entry.stack[-1]:<24} | "
                f"Input: {entry.lookahead}"
            )

            if entry.production is not None:

                right = (
                    " ".join(entry.production)
                    if entry.production
                    else "ε"
                )

                print(
                    f"      {entry.stack[-1]} -> {right}"
                )

    print("=" * 65)


# ==================================================
# STANDALONE DEMONSTRATION
# ==================================================

if __name__ == "__main__":

    import sys

    parser = CalxParser()

    source = "print(5 + 3)"

    print("Source:", source)

    result = parser.parse_source(
        source,
        trace=True
    )

    display_parse_result(
        result,
        detailed="--trace" in sys.argv
    )

