"""
Read parsed statements and domain blocks.

The domain block readers return the values that
SemanticAnalyzer.validate_reaction(), validate_theory(),
and validate_task() accept. Use them on trees that were
parsed without syntax errors.
"""


def string_value(node):
    """Return the contents of a string literal node."""

    return "".join(
        child.lexeme
        for child in node.tokens()
        if child.type != "STRING_DEL"
    )


def child_named(node, symbol):
    """Return the direct child with this symbol, or None."""

    for child in node.children:

        if child.symbol == symbol:
            return child

    return None


# ==================================================
# STATEMENTS
# ==================================================

def statement_kind(node):
    """
    Return the kind of a statement node, such as
    'declaration', 'assignment', 'input', or 'reaction'.
    """

    inner = node.children[0].children[0]

    if inner.symbol != "identifier_stmt":
        return inner.symbol.removesuffix("_stmt").removesuffix("_block")

    rest = inner.children[1].children[0]

    if rest.symbol == "declaration_rest":
        return "declaration"

    value = child_named(rest, "initializer")

    if value and value.children[0].symbol == "input_expr":
        return "input"

    return "assignment"


def summarize(tree):
    """Return one line for each top-level or nested statement."""

    return [
        f"line {node.tokens()[0].line}: {statement_kind(node)}"
        for node in tree.find_all("statement")
    ]


# ==================================================
# DOMAIN BLOCKS
# ==================================================

def read_reaction(node):
    """
    Return {name, arrow, reactants, products}.

    Each side is a list of (coefficient, compound name).
    """

    equation = node.find("equation_dir")

    sides = []

    for child in equation.children:

        if child.symbol != "reaction_side":
            continue

        terms = []

        for term in child.find_all("reaction_term"):

            coefficient = child_named(term, "INT_LIT")

            terms.append((
                int(coefficient.token.lexeme) if coefficient else 1,
                string_value(term.find("ordinary_string"))
            ))

        sides.append(terms)

    return {
        "name": child_named(node, "ID").token.lexeme,
        "arrow": equation.find("reaction_arrow").text(),
        "reactants": sides[0],
        "products": sides[1]
    }


def read_directives(node, names):
    """Return {directive: value} for the directives in a block."""

    directives = {}

    for name in names:

        directive = node.find(f"{name}_dir")

        if directive is None:
            continue

        text = directive.find("ordinary_string")

        if text:
            directives[name] = string_value(text)
        else:
            # Skip the keyword, the colon, and the NEWLINE.
            directives[name] = " ".join(
                token.lexeme for token in directive.tokens()[2:-1]
            )

    return directives


def read_theory(node):
    """Return {name, directives}."""

    return {
        "name": child_named(node, "ID").token.lexeme,
        "directives": read_directives(
            node, ("method", "basis", "solvent")
        )
    }


def read_task(node):
    """
    Return {name, params, directives, hooks}.

    walltime is absent when omitted; the semantic phase
    applies the default of 01:00:00.
    """

    directives = read_directives(
        node.find("task_dirs"),
        ("scheduler", "cpus", "memory", "walltime")
    )

    directives["cpus"] = int(directives["cpus"])

    return {
        "name": node.find("ID").token.lexeme,

        "params": [
            (param.find("ID").token.lexeme,
             " ".join(t.lexeme for t in param.tokens()[2:]))
            for param in node.find_all("param")
        ],

        "directives": directives,

        # Pairs of (hook name, statement_list node), because
        # the grammar allows a hook to appear more than once.
        "hooks": [
            (hook.children[0].symbol, hook.find("statement_list"))
            for hook in node.find_all("lifecycle_block")
        ]
    }
