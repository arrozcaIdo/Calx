"""
Predictive parsing table construction for Calx.

Uses FIRST and FOLLOW sets to determine production
selection and detect LL(1) grammar conflicts.
"""

from syntax_analyzer.grammar.grammar import EPSILON

from syntax_analyzer.grammar.grammar_analysis import (
    END_MARKER,
    first_of_sequence,
    compute_first_sets,
    compute_follow_sets,
    format_symbol_set
)


# ==================================================
# SELECT SET COMPUTATION
# ==================================================

def compute_select_set(left, right, first_sets, follow_sets):
    """
    Determine the lookahead terminals that select
    a particular production.
    """

    production_first = first_of_sequence(
        right,
        first_sets
    )

    select = production_first - {EPSILON}

    if EPSILON in production_first:
        select.update(follow_sets[left])

    return select


# ==================================================
# PREDICTIVE PARSING TABLE
# ==================================================

def build_parsing_table(grammar):
    """
    Construct a predictive parsing table.

    Key:
        (nonterminal, lookahead)

    Value:
        List of candidate production right-hand sides.
    """

    first_sets = compute_first_sets(grammar)

    follow_sets = compute_follow_sets(
        grammar,
        first_sets
    )

    table = {}

    for left, alternatives in grammar.productions.items():

        for right in alternatives:

            select = compute_select_set(
                left,
                right,
                first_sets,
                follow_sets
            )

            for lookahead in sorted(select):

                key = (left, lookahead)

                if key not in table:
                    table[key] = []

                if right not in table[key]:
                    table[key].append(right)

    return table


# ==================================================
# LL(1) CONFLICT DETECTION
# ==================================================

def find_table_conflicts(table):
    """
    Return table cells containing multiple productions.
    """

    return {
        key: productions
        for key, productions in table.items()
        if len(productions) > 1
    }


def is_ll1(table):
    """
    Determine whether the parsing table is conflict-free.
    """

    return not find_table_conflicts(table)


# ==================================================
# CONFLICT CLASSIFICATION
# ==================================================

def classify_conflict(
    left,
    lookahead,
    productions,
    first_sets,
    follow_sets
):
    """
    Classify conflicts according to the sources
    of their competing lookahead terminals.
    """

    sources = []

    for right in productions:

        production_first = first_of_sequence(
            right,
            first_sets
        )

        source = set()

        if lookahead in production_first:
            source.add("FIRST")

        if (
            EPSILON in production_first
            and lookahead in follow_sets[left]
        ):
            source.add("FOLLOW")

        sources.append(source)

    conflict_types = set()

    for i in range(len(sources)):

        for j in range(i + 1, len(sources)):

            first = sources[i]
            second = sources[j]

            if "FIRST" in first and "FIRST" in second:
                conflict_types.add("FIRST/FIRST")

            if (
                ("FIRST" in first and "FOLLOW" in second)
                or
                ("FOLLOW" in first and "FIRST" in second)
            ):
                conflict_types.add("FIRST/FOLLOW")

            if "FOLLOW" in first and "FOLLOW" in second:
                conflict_types.add("FOLLOW/FOLLOW")

    return conflict_types


# ==================================================
# PRODUCTION LOOKUP
# ==================================================

def get_production(table, nonterminal, lookahead):
    """
    Retrieve the uniquely selected production.

    Returns:
        tuple: Selected production.
        None: No valid production.

    Raises:
        ValueError: Multiple competing productions.
    """

    candidates = table.get(
        (nonterminal, lookahead),
        []
    )

    if not candidates:
        return None

    if len(candidates) > 1:

        raise ValueError(
            f"LL(1) conflict at "
            f"({nonterminal}, {lookahead})"
        )

    return candidates[0]


def get_expected_terminals(table, nonterminal):
    """
    Return lookahead terminals with populated table
    entries for the given nonterminal.
    """

    return {
        lookahead
        for (left, lookahead), productions in table.items()
        if left == nonterminal and productions
    }


# ==================================================
# PARSING TABLE REPORT
# ==================================================

def display_parsing_table_report(grammar):
    """
    Display parsing table statistics and conflicts.
    """

    first_sets = compute_first_sets(grammar)

    follow_sets = compute_follow_sets(
        grammar,
        first_sets
    )

    table = build_parsing_table(grammar)

    conflicts = find_table_conflicts(table)

    columns = grammar.terminals | {END_MARKER}

    total_cells = (
        len(grammar.nonterminals)
        * len(columns)
    )

    conflicting_nonterminals = {
        left
        for left, lookahead in conflicts
    }

    print("=" * 65)
    print("CALX PREDICTIVE PARSING TABLE")
    print("=" * 65)

    print("Nonterminals:", len(grammar.nonterminals))
    print("Lookahead terminals:", len(columns))
    print("Possible table cells:", total_cells)
    print("Populated cells:", len(table))
    print("Empty cells:", total_cells - len(table))
    print("Conflicting cells:", len(conflicts))

    print(
        "Conflicting nonterminals:",
        len(conflicting_nonterminals)
    )

    print(
        "LL(1) status:",
        "PASSED" if not conflicts else "FAILED"
    )

    if conflicts:

        print("-" * 65)
        print("LL(1) CONFLICT DETAILS")
        print("-" * 65)

        for (left, lookahead), productions in sorted(
            conflicts.items()
        ):

            conflict_types = classify_conflict(
                left,
                lookahead,
                productions,
                first_sets,
                follow_sets
            )

            print(f"\nNonterminal: {left}")
            print(f"Lookahead: {lookahead}")

            print(
                "Conflict type:",
                ", ".join(sorted(conflict_types))
            )

            for right in productions:

                formatted = (
                    " ".join(right)
                    if right else "ε"
                )

                select = compute_select_set(
                    left,
                    right,
                    first_sets,
                    follow_sets
                )

                print(f"    {left} -> {formatted}")

                print(
                    "        SELECT:",
                    format_symbol_set(select)
                )

    print("=" * 65)

    return table, conflicts


# ==================================================
# STANDALONE EXECUTION
# ==================================================

if __name__ == "__main__":

    from syntax_analyzer.grammar.statement_rules import (
        build_statement_grammar
    )

    grammar = build_statement_grammar()

    display_parsing_table_report(grammar)
