"""
LL(1) rules for Calx statements and domain blocks.

The original BNF stays in grammar_rules.py. This module
rewrites only the rules that a one-token lookahead parser
cannot choose between, then reuses the existing pipeline
(left recursion elimination and left factoring).
"""

from syntax_analyzer.grammar.grammar import Grammar
from syntax_analyzer.grammar.grammar_adaptation import (
    build_adapted_grammar,
    eliminate_direct_left_recursion,
    find_reachable_nonterminals,
    left_factor_grammar
)


# ==================================================
# STATEMENT RULES
# ==================================================

# Declarations, assignments, and inputs all begin with ID.
# The token after the ID decides which one it is:
#
#     ID :  or  ID ,              declaration
#     ID =  or  ID += -= *= /=    assignment or input

STATEMENT_RULES = {

    "simple_stmt": [
        ("identifier_stmt",),
        ("output_stmt",),
        ("run_stmt",),
        ("return_stmt",),
    ],

    "identifier_stmt": [
        ("ID", "identifier_rest")
    ],

    "identifier_rest": [
        ("declaration_rest",),
        ("assignment_rest",)
    ],

    "declaration_rest": [
        (":", "type_spec"),
        (":", "type_spec", "=", "initializer"),
        (":", "type_spec", "=", "initializer",
         ",", "init_decl_list"),
        (",", "id_list", ":", "type_spec")
    ],

    # initializer covers both expressions and read()

    "assignment_rest": [
        ("=", "initializer"),
        ("compound_assign_op", "expression")
    ],

    "compound_assign_op": [
        ("+=",),
        ("-=",),
        ("*=",),
        ("/=",)
    ]
}

# Reaction, theory, task, and run rules need no rewriting:
# left recursion elimination and left factoring already
# make the original BNF rules LL(1).


# ==================================================
# SHARED RULES (TEMPORARY)
# ==================================================

# type_spec, primary, and call belong to the types and
# expressions parts. Statements use them, so these LL(1)
# versions are needed to run. Delete them once the final
# versions are available.

SHARED_RULES = {

    "type_spec": [
        ("Float",),
        ("Float", "[", "dim_expr", "]"),
        ("Vector",),
        ("Vector", "[", "type_spec", "]"),
        ("Matrix",),
        ("Matrix", "[", "type_spec", "]"),
        ("Integer",),
        ("Boolean",),
        ("String",),
        ("mol",)
    ],

    "primary": [
        ("ID",),
        ("ID", "(", ")"),
        ("ID", "(", "expr_list", ")"),
        ("number",),
        ("unit",),
        ("number", "unit"),
        ("list_literal",),
        ("list_literal", "unit"),
        ("ordinary_string",),
        ("formatted_string",),
        ("call",),
        ("(", "expression", ")")
    ],

    "call": [
        ("compound", "(", "ordinary_string", ")"),
        ("contract", "(", "ordinary_string",
         ",", "expr_list", ")"),
        ("range", "(", "expression", ")"),
        ("range", "(", "expression",
         ",", "expression", ")")
    ]
}


# ==================================================
# GRAMMAR CONSTRUCTION
# ==================================================

def replace_rules(grammar, *rule_sets):
    """
    Return a new grammar with the given rules replacing
    the existing rules of the same nonterminals.
    """

    productions = dict(grammar.productions)

    for rules in rule_sets:
        productions.update(rules)

    replaced = Grammar(grammar.start_symbol)
    replaced.add_productions(productions)
    replaced.finalize()

    return replaced


def remove_unreachable(grammar):
    """
    Return a new grammar without unreachable rules.
    """

    reachable = find_reachable_nonterminals(grammar)

    cleaned = Grammar(grammar.start_symbol)

    for left, alternatives in grammar.productions.items():

        if left in reachable:
            cleaned.add_productions({left: alternatives})

    cleaned.finalize()

    return cleaned


def build_statement_grammar():
    """
    Build the LL(1) Calx grammar used to parse
    statements and domain blocks.
    """

    grammar = replace_rules(
        build_adapted_grammar(),
        STATEMENT_RULES,
        SHARED_RULES
    )

    grammar = eliminate_direct_left_recursion(grammar)
    grammar = left_factor_grammar(grammar)

    return remove_unreachable(grammar)
