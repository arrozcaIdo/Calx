
"""
Adapt the original Calx CFG to the actual
token structure produced by the lexical analyzer.

The original grammar remains unchanged.
"""

from syntax_analyzer.grammar.grammar import Grammar, EPSILON
from syntax_analyzer.grammar.grammar_rules import build_original_grammar


# ==================================================
# TERMINAL REPLACEMENTS
# ==================================================

STRING_REPLACEMENTS = {
    "STR_LIT": "ordinary_string",
    "FSTR_LIT": "formatted_string"
}


# ==================================================
# STRING PRODUCTION RULES
# ==================================================

STRING_RULES = {

    "ordinary_string": [
        (
            "STRING_DEL",
            "string_content",
            "STRING_DEL"
        )
    ],

    "string_content": [
        ("STRING_LIT", "string_content"),

        ("ESCAPED_NEWLINE", "string_content"),

        ("ESCAPED_TAB", "string_content"),

        EPSILON
    ],

    "formatted_string": [
        (
            "FSTRING_START",
            "fstring_content",
            "FSTRING_END"
        )
    ],

    "fstring_content": [
        ("FSTRING_MID", "fstring_content"),

        ("ESCAPED_NEWLINE", "fstring_content"),

        ("ESCAPED_TAB", "fstring_content"),

        (
            "{",
            "expression",
            "}",
            "fstring_content"
        ),

        EPSILON
    ]
}


# ==================================================
# GRAMMAR ADAPTATION
# ==================================================

def adapt_string_grammar(original_grammar):
    """
    Create a new grammar with support for segmented
    ordinary and formatted string tokens.
    """

    adapted = Grammar(original_grammar.start_symbol)

    # Prevent accidental nonterminal name collisions.

    collisions = (
        original_grammar.nonterminals
        & set(STRING_RULES)
    )

    if collisions:
        raise ValueError(
            f"String nonterminal collision: {collisions}"
        )

    # Copy original productions while replacing
    # abstract string terminals.

    for left, alternatives in original_grammar.productions.items():

        for right in alternatives:

            replacement = tuple(
                STRING_REPLACEMENTS.get(symbol, symbol)
                for symbol in right
            )

            adapted.add_production(left, replacement)

    # Register the new string productions.

    adapted.add_productions(STRING_RULES)

    adapted.finalize()

    return adapted


def build_adapted_grammar():
    """
    Build the internally adapted Calx grammar.
    """

    original = build_original_grammar()

    return adapt_string_grammar(original)


# ==================================================
# LEFT RECURSION DETECTION
# ==================================================

def find_direct_left_recursion(grammar):
    """
    Identify directly left-recursive productions
    in a context-free grammar.

    A production is directly left-recursive if
    its first symbol is its own nonterminal.

    Example:
        A -> A alpha
    """

    recursive_rules = {}

    for left, alternatives in grammar.productions.items():

        for right in alternatives:

            if right and right[0] == left:

                if left not in recursive_rules:

                    recursive_rules[left] = []

                recursive_rules[left].append(right)

    return recursive_rules


def display_direct_left_recursion(grammar):
    """
    Display all directly left-recursive
    nonterminals and their productions.
    """

    recursive_rules = find_direct_left_recursion(
        grammar
    )

    print("=" * 60)
    print("DIRECT LEFT RECURSION AUDIT")
    print("=" * 60)

    for left, alternatives in recursive_rules.items():

        print(f"\n{left}:")

        for right in alternatives:

            print(
                f"    {left} -> {' '.join(right)}"
            )

    total_productions = sum(
        len(alternatives)
        for alternatives in recursive_rules.values()
    )

    print("\n" + "=" * 60)

    print(
        "Left-recursive nonterminals:",
        len(recursive_rules)
    )

    print(
        "Left-recursive productions:",
        total_productions
    )

    return recursive_rules


# ==================================================
# DIRECT LEFT RECURSION ELIMINATION
# ==================================================

def eliminate_direct_left_recursion(grammar):
    """
    Eliminate direct left recursion from a CFG.

    Original:
        A -> A alpha | beta

    Transformed:
        A      -> beta A_tail
        A_tail -> alpha A_tail | epsilon

    Returns a new Grammar object without
    modifying the supplied grammar.
    """

    transformed = Grammar(grammar.start_symbol)

    used_symbols = (
        grammar.nonterminals | grammar.terminals
    ).copy()

    for left, alternatives in grammar.productions.items():

        recursive = []
        non_recursive = []

        # Separate production alternatives.

        for right in alternatives:

            if right and right[0] == left:

                recursive.append(right[1:])

            else:

                non_recursive.append(right)

        # Preserve unaffected productions.

        if not recursive:

            for right in alternatives:

                transformed.add_production(left, right)

            continue

        # Validate recursive productions.

        if any(not alpha for alpha in recursive):

            raise ValueError(
                f"Unsupported self-recursive production: "
                f"{left} -> {left}"
            )

        if not non_recursive:

            raise ValueError(
                f"No non-recursive alternative for {left}"
            )

        # Generate a unique helper nonterminal.

        tail = f"{left}_tail"

        while tail in used_symbols:

            tail += "_"

        used_symbols.add(tail)

        # A -> beta A_tail

        for beta in non_recursive:

            transformed.add_production(
                left,
                beta + (tail,)
            )

        # A_tail -> alpha A_tail

        for alpha in recursive:

            transformed.add_production(
                tail,
                alpha + (tail,)
            )

        # A_tail -> epsilon

        transformed.add_production(tail, EPSILON)

    transformed.finalize()

    return transformed



def build_transformed_grammar():
    """
    Build the internal parser grammar.

    Current transformations:
        1. Lexer and string adaptation
        2. Direct left recursion elimination
    """

    adapted = build_adapted_grammar()

    transformed = eliminate_direct_left_recursion(
        adapted
    )

    return transformed



# ==================================================
# NULLABLE NONTERMINAL DETECTION
# ==================================================

def find_nullable_nonterminals(grammar):
    """
    Find nonterminals that can derive epsilon.
    """

    nullable = set()

    changed = True

    while changed:

        changed = False

        for left, alternatives in grammar.productions.items():

            if left in nullable:
                continue

            for right in alternatives:

                if all(
                    symbol in nullable
                    for symbol in right
                ):

                    nullable.add(left)

                    changed = True

                    break

    return nullable


# ==================================================
# LEFT-CORNER GRAPH
# ==================================================

def build_left_corner_graph(grammar):
    """
    Build a graph of possible leftmost
    nonterminal derivations.
    """

    nullable = find_nullable_nonterminals(
        grammar
    )

    graph = {
        nonterminal: set()
        for nonterminal in grammar.nonterminals
    }

    for left, alternatives in grammar.productions.items():

        for right in alternatives:

            for symbol in right:

                # A terminal prevents further
                # leftmost nonterminal expansion.

                if symbol not in grammar.nonterminals:
                    break

                graph[left].add(symbol)

                # Continue only if the current
                # nonterminal can derive epsilon.

                if symbol not in nullable:
                    break

    return graph


# ==================================================
# GENERAL LEFT RECURSION DETECTION
# ==================================================

def find_left_recursive_nonterminals(grammar):
    """
    Detect direct and indirect left recursion,
    including recursion through nullable symbols.
    """

    graph = build_left_corner_graph(grammar)

    recursive = set()

    for start in sorted(graph):

        visited = set()

        stack = list(graph[start])

        while stack:

            current = stack.pop()

            # A path returning to its starting
            # nonterminal indicates left recursion.

            if current == start:

                recursive.add(start)

                break

            if current in visited:
                continue

            visited.add(current)

            for neighbor in graph[current]:

                if neighbor not in visited:

                    stack.append(neighbor)

    return recursive


# ==================================================
# COMMON PREFIX DETECTION
# ==================================================

def longest_common_prefix(first, second):
    """
    Return the longest common prefix shared
    by two production alternatives.
    """

    prefix = []

    for left_symbol, right_symbol in zip(first, second):

        if left_symbol != right_symbol:

            break

        prefix.append(left_symbol)

    return tuple(prefix)


def find_common_prefixes(grammar):
    """
    Identify production alternatives that share
    a nonempty sequence of initial symbols.
    """

    conflicts = {}

    for left, alternatives in grammar.productions.items():

        prefixes = set()

        # Compare each unique pair of alternatives.

        for i in range(len(alternatives)):

            for j in range(i + 1, len(alternatives)):

                prefix = longest_common_prefix(
                    alternatives[i],
                    alternatives[j]
                )

                if prefix:

                    prefixes.add(prefix)

        if prefixes:

            conflicts[left] = sorted(
                prefixes,
                key=lambda prefix: (
                    -len(prefix),
                    prefix
                )
            )

    return conflicts


# ==================================================
# COMMON PREFIX AUDIT
# ==================================================

def display_common_prefixes(grammar):
    """
    Display nonterminals with production
    alternatives that share common prefixes.
    """

    conflicts = find_common_prefixes(grammar)

    print("=" * 60)
    print("COMMON PREFIX AUDIT")
    print("=" * 60)

    for left, prefixes in conflicts.items():

        print(f"\n{left}:")

        for prefix in prefixes:

            print(
                f"    Common prefix: {' '.join(prefix)}"
            )

            for right in grammar.get_productions(left):

                if right[:len(prefix)] == prefix:

                    print(
                        f"        {left} -> {' '.join(right)}"
                    )

    total_prefixes = sum(
        len(prefixes)
        for prefixes in conflicts.values()
    )

    print("\n" + "=" * 60)

    print(
        "Nonterminals with common prefixes:",
        len(conflicts)
    )

    print(
        "Distinct common prefixes:",
        total_prefixes
    )

    return conflicts


# ==================================================
# AUTOMATIC LEFT FACTORING
# ==================================================

def left_factor_grammar(grammar):
    """
    Eliminate explicit common prefixes from a CFG.

    Returns a new Grammar object without modifying
    the supplied grammar.
    """

    productions = {
        left: alternatives.copy()
        for left, alternatives in grammar.productions.items()
    }

    used_symbols = (
        grammar.nonterminals | grammar.terminals
    ).copy()

    while True:

        changed = False

        for left in list(productions):

            alternatives = productions[left]

            prefixes = set()

            # Identify common prefixes.

            for i in range(len(alternatives)):

                for j in range(i + 1, len(alternatives)):

                    prefix = longest_common_prefix(
                        alternatives[i],
                        alternatives[j]
                    )

                    if prefix:
                        prefixes.add(prefix)

            if not prefixes:
                continue

            # Select the longest common prefix.

            prefix = sorted(
                prefixes,
                key=lambda item: (-len(item), item)
            )[0]

            # Separate affected and unaffected rules.

            matching = []
            remaining = []

            for right in alternatives:

                if right[:len(prefix)] == prefix:

                    matching.append(right)

                else:

                    remaining.append(right)

            # Generate a unique helper nonterminal.

            helper = f"{left}_factor"

            counter = 2

            while helper in used_symbols:

                helper = f"{left}_factor_{counter}"

                counter += 1

            used_symbols.add(helper)

            # Replace matching alternatives with
            # the common prefix and helper.

            remaining.append(
                prefix + (helper,)
            )

            productions[left] = remaining

            # Store the remaining suffixes.

            productions[helper] = [
                right[len(prefix):]
                for right in matching
            ]

            changed = True

            # Restart the scan after modification.

            break

        if not changed:
            break

    # Construct the resulting grammar.

    factored = Grammar(grammar.start_symbol)

    factored.add_productions(productions)

    factored.finalize()

    return factored


def build_factored_grammar():
    """
    Build the factored internal grammar.

    Transformations:
        1. Lexer and string adaptation
        2. Direct left recursion elimination
        3. Automatic left factoring
    """

    transformed = build_transformed_grammar()

    factored = left_factor_grammar(transformed)

    return factored


# ==================================================
# FINAL GRAMMAR VALIDATION
# ==================================================

def find_reachable_nonterminals(grammar):
    """Find nonterminals reachable from the start symbol."""

    reachable = {grammar.start_symbol}
    stack = [grammar.start_symbol]

    while stack:
        current = stack.pop()

        for right in grammar.get_productions(current):
            for symbol in right:

                if (
                    symbol in grammar.nonterminals
                    and symbol not in reachable
                ):
                    reachable.add(symbol)
                    stack.append(symbol)

    return reachable


def find_productive_nonterminals(grammar):
    """Find nonterminals capable of deriving terminal strings."""

    productive = set()
    changed = True

    while changed:
        changed = False

        for left, alternatives in grammar.productions.items():

            if left in productive:
                continue

            for right in alternatives:

                if all(
                    symbol in grammar.terminals
                    or symbol in productive
                    for symbol in right
                ):
                    productive.add(left)
                    changed = True
                    break

    return productive



def validate_final_grammar():
    """Validate the internal factored Calx grammar."""

    original = build_original_grammar()
    adapted = build_adapted_grammar()
    grammar = build_factored_grammar()

    reachable = find_reachable_nonterminals(grammar)
    productive = find_productive_nonterminals(grammar)

    unreachable = grammar.nonterminals - reachable
    unproductive = grammar.nonterminals - productive

    checks = {
        "Start symbol preservation":
            grammar.start_symbol == original.start_symbol,

        "Terminal preservation":
            grammar.terminals == adapted.terminals,

        "Nonterminal preservation":
            original.nonterminals <= grammar.nonterminals,

        "Disjoint grammar symbols":
            not (grammar.terminals & grammar.nonterminals),

        "Production integrity":
            all(
                grammar.get_productions(symbol)
                for symbol in grammar.nonterminals
            ),

        "Nonterminal reachability":
            not unreachable,

        "Nonterminal productivity":
            not unproductive,

        "Left recursion elimination":
            not find_left_recursive_nonterminals(grammar),

        "Common prefix elimination":
            not find_common_prefixes(grammar),

        "Nonempty program requirement":
            grammar.start_symbol not in
            find_nullable_nonterminals(grammar)
    }

    print("=" * 60)
    print("FINAL CALX GRAMMAR VALIDATION")
    print("=" * 60)

    for name, passed in checks.items():
        status = "PASSED" if passed else "FAILED"
        print(f"{name:<35} {status}")

    print("-" * 60)
    print("Nonterminals:", len(grammar.nonterminals))
    print("Terminals:", len(grammar.terminals))
    print("Productions:", sum(
        len(p) for p in grammar.productions.values()
    ))
    print("Reachable:", len(reachable))
    print("Productive:", len(productive))

    if unreachable:
        print("Unreachable:", sorted(unreachable))

    if unproductive:
        print("Unproductive:", sorted(unproductive))

    print("-" * 60)
    print(f"Validation checks: {sum(checks.values())}/{len(checks)}")
    print("=" * 60)

    return all(checks.values())
