"""
FIRST and FOLLOW set analysis for the Calx grammar.

Provides the foundation for constructing the
LL(1) predictive parsing table.
"""

from syntax_analyzer.grammar.grammar import EPSILON


END_MARKER = "EOF"


# ==================================================
# FIRST SET OF A SYMBOL SEQUENCE
# ==================================================

def first_of_sequence(sequence, first_sets):
    """
    Compute the FIRST set of a sequence of
    grammar symbols.
    """

    result = set()

    for symbol in sequence:

        result.update(
            first_sets[symbol] - {EPSILON}
        )

        if EPSILON not in first_sets[symbol]:

            break

    else:

        result.add(EPSILON)

    return result


# ==================================================
# FIRST SET COMPUTATION
# ==================================================

def compute_first_sets(grammar):
    """
    Compute FIRST sets for all terminals and
    nonterminals in a finalized grammar.
    """

    first_sets = {
        terminal: {terminal}
        for terminal in grammar.terminals
    }

    for nonterminal in grammar.nonterminals:

        first_sets[nonterminal] = set()

    changed = True

    while changed:

        changed = False

        for left, alternatives in grammar.productions.items():

            for right in alternatives:

                previous_size = len(first_sets[left])

                first_sets[left].update(
                    first_of_sequence(right, first_sets)
                )

                if len(first_sets[left]) > previous_size:

                    changed = True

    return first_sets


# ==================================================
# FOLLOW SET COMPUTATION
# ==================================================

def compute_follow_sets(grammar, first_sets):
    """
    Compute FOLLOW sets for all nonterminals
    in a finalized grammar.
    """

    follow_sets = {
        nonterminal: set()
        for nonterminal in grammar.nonterminals
    }

    # The end marker follows the start symbol.

    follow_sets[grammar.start_symbol].add(END_MARKER)

    changed = True

    while changed:

        changed = False

        for left, alternatives in grammar.productions.items():

            for right in alternatives:

                for index, symbol in enumerate(right):

                    if symbol not in grammar.nonterminals:

                        continue

                    previous_size = len(follow_sets[symbol])

                    # Symbols appearing after the
                    # current nonterminal.

                    suffix = right[index + 1:]

                    suffix_first = first_of_sequence(
                        suffix,
                        first_sets
                    )

                    # Add FIRST(suffix), excluding epsilon.

                    follow_sets[symbol].update(
                        suffix_first - {EPSILON}
                    )

                    # If the suffix is nullable, propagate
                    # FOLLOW of the left-hand nonterminal.

                    if EPSILON in suffix_first:

                        follow_sets[symbol].update(
                            follow_sets[left]
                        )

                    if len(follow_sets[symbol]) > previous_size:

                        changed = True

    return follow_sets


# ==================================================
# ANALYSIS REPORT
# ==================================================

def format_symbol_set(symbols):
    """
    Format a grammar symbol set for display.
    """

    formatted = sorted(
        "ε" if symbol == EPSILON else symbol
        for symbol in symbols
    )

    return "{" + ", ".join(formatted) + "}"


def display_grammar_analysis(grammar, detailed=False):
    """
    Compute and display FIRST and FOLLOW analysis.

    Detailed mode displays every nonterminal.
    Default mode displays a summarized report.
    """

    first_sets = compute_first_sets(grammar)

    follow_sets = compute_follow_sets(
        grammar,
        first_sets
    )

    nullable = {
        symbol
        for symbol in grammar.nonterminals
        if EPSILON in first_sets[symbol]
    }

    empty_first = {
        symbol
        for symbol in grammar.nonterminals
        if not first_sets[symbol]
    }

    empty_follow = {
        symbol
        for symbol in grammar.nonterminals
        if not follow_sets[symbol]
    }

    print("=" * 65)
    print("CALX FIRST AND FOLLOW ANALYSIS")
    print("=" * 65)

    print("Start symbol:", grammar.start_symbol)
    print("Nonterminals:", len(grammar.nonterminals))
    print("Terminals:", len(grammar.terminals))

    print("Productions:", sum(
        len(alternatives)
        for alternatives in grammar.productions.values()
    ))

    print("FIRST sets:", len(first_sets))
    print("FOLLOW sets:", len(follow_sets))
    print("Nullable nonterminals:", len(nullable))
    print("Empty FIRST sets:", len(empty_first))
    print("Empty FOLLOW sets:", len(empty_follow))

    print("-" * 65)

    if detailed:

        selected = sorted(grammar.nonterminals)

    else:

        selected = [
            grammar.start_symbol,
            "statement",
            "simple_stmt",
            "compound_stmt",
            "expression",
            "arith_expr",
            "term",
            "primary",
            "type_spec"
        ]

    for symbol in dict.fromkeys(selected):

        if symbol not in grammar.nonterminals:

            continue

        print(f"\n{symbol}")

        print(
            "    FIRST: ",
            format_symbol_set(first_sets[symbol])
        )

        print(
            "    FOLLOW:",
            format_symbol_set(follow_sets[symbol])
        )

    print("=" * 65)

    return first_sets, follow_sets


# ==================================================
# STANDALONE EXECUTION
# ==================================================

if __name__ == "__main__":

    import sys

    from syntax_analyzer.grammar.statement_rules import (
        build_statement_grammar
    )

    grammar = build_statement_grammar()

    display_grammar_analysis(
        grammar,
        detailed="--detailed" in sys.argv
    )
