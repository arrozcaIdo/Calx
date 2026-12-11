
"""
Original context-free grammar of the Calx language.

Source: BNF-CFG.pdf

Production rules are preserved in their original form
before terminal alignment and grammar transformation.
"""

START_SYMBOL = "program"

# ==================================================
# 1. PROGRAM STRUCTURE AND BLOCKS
# ==================================================

PROGRAM_RULES = {

    "program": [
        ("statement_list",)
    ],

    "statement_list": [
        ("statement_list", "statement"),
        ("statement",)
    ],

    "statement": [
        ("simple_stmt", "NEWLINE"),
        ("compound_stmt",)
    ],

    "simple_stmt": [
        ("declaration_stmt",),
        ("assignment_stmt",),
        ("input_stmt",),
        ("output_stmt",),
        ("run_stmt",),
        ("return_stmt",),
    ],

    "compound_stmt": [
        ("if_stmt",),
        ("for_stmt",),
        ("reaction_block",),
        ("theory_block",),
        ("task_block",),
        ("func_def",),
    ],

    "suite": [
        ("simple_stmt", "NEWLINE"),
        ("block",)
    ],

    "block": [
        ("NEWLINE", "INDENT",
         "statement_list", "DEDENT")
    ]

    
}

# ==================================================
# 2. DECLARATION STATEMENTS
# ==================================================

DECLARATION_RULES = {

    "declaration_stmt": [
        ("id_list", ":", "type_spec"),
        ("init_decl_list",)
    ],

    "id_list": [
        ("id_list", ",", "ID"),
        ("ID",)
    ],

    "init_decl_list": [
        ("init_decl_list", ",", "init_decl"),
        ("init_decl",)
    ],

    "init_decl": [
        ("ID", ":", "type_spec", "=", "initializer")
    ],

    "initializer": [
        ("expression",),
        ("input_expr",)
    ]
}

# ==================================================
# 3. TYPES, DIMENSIONS, AND UNITS
# ==================================================

TYPE_RULES = {

    "type_spec": [
        ("base_type",),
        ("Float", "[", "dim_expr", "]"),
        ("Vector", "[", "type_spec", "]"),
        ("Matrix", "[", "type_spec", "]")
    ],

    "base_type": [
        ("Float",),
        ("Integer",),
        ("Boolean",),
        ("String",),
        ("mol",),
        ("Vector",),
        ("Matrix",)
    ],

    "dim_expr": [
        ("dim_expr", "*", "dimension"),
        ("dim_expr", "/", "dimension"),
        ("dimension",)
    ],

    "dimension": [
        ("Length",),
        ("Mass",),
        ("Time",),
        ("Temp",),
        ("Pressure",),
        ("Energy",),
        ("Amount",),
        ("Volume",),
        ("Dipole",),
        ("Data",)
    ],

    "unit_expr": [
        ("unit_expr", "*", "unit_factor"),
        ("unit_expr", "/", "unit_factor"),
        ("unit_factor",)
    ],

    "unit_factor": [
        ("unit",),
        ("unit", "^", "INT_LIT")
    ],

    "unit": [
        ("Kelvin",),
        ("Celsius",),
        ("kg",),
        ("g",),
        ("mg",),
        ("m",),
        ("cm",),
        ("nm",),
        ("Angstrom",),
        ("mol",),
        ("mmol",),
        ("L",),
        ("mL",),
        ("Joule",),
        ("Debye",),
        ("kJ",),
        ("kcal/mol",),
        ("kJ/mol",),
        ("Hartree",),
        ("eV",),
        ("s",),
        ("fs",),
        ("ps",),
        ("ns",),
        ("bar",),
        ("atm",),
        ("Pa",),
        ("GB",),
        ("MB",)
    ]
}

# ==================================================
# 4. ASSIGNMENT STATEMENTS
# ==================================================

ASSIGNMENT_RULES = {

    "assignment_stmt": [
        ("ID", "assign_op", "expression")
    ],

    "assign_op": [
        ("=",),
        ("+=",),
        ("-=",),
        ("*=",),
        ("/=",)
    ]
}

# ==================================================
# 5. INPUT/OUTPUT STATEMENTS
# ==================================================

IO_RULES = {

    "input_stmt": [
        ("ID", "=", "input_expr")
    ],

    "input_expr": [
        ("read_call",),
        ("read_call", "unit")
    ],

    "read_call": [
        ("read", "(", ")"),
        ("read", "(", "STR_LIT", ")")
    ],

    "output_stmt": [
        ("print", "(", "expression", ")")
    ]
}

# ==================================================
# 6. CONDITIONAL STATEMENTS
# ==================================================

CONDITIONAL_RULES = {

    "if_stmt": [
        ("if", "expression", ":", "suite"),

        ("if", "expression", ":", "suite",
         "else_clause"),

        ("if", "expression", ":", "suite",
         "elif_list"),

        ("if", "expression", ":", "suite",
         "elif_list", "else_clause")
    ],

    "elif_list": [
        ("elif_list", "elif_clause"),
        ("elif_clause",)
    ],

    "elif_clause": [
        ("elif", "expression", ":", "suite")
    ],

    "else_clause": [
        ("else", ":", "suite")
    ]
}

# ==================================================
# 7. LOOPING STATEMENTS
# ==================================================

LOOP_RULES = {

    "for_stmt": [
        ("for", "ID", "in", "expression",
         ":", "suite")
    ]
}

# ==================================================
# 8. DOMAIN-SPECIFIC BLOCKS
# ==================================================

DOMAIN_RULES = {

    # Reaction blocks

    "reaction_block": [
        ("reaction", "ID", ":", "NEWLINE",
         "INDENT", "equation_dir", "DEDENT")
    ],

    "equation_dir": [
        ("equation", ":", "reaction_side",
         "reaction_arrow", "reaction_side",
         "NEWLINE")
    ],

    "reaction_side": [
        ("reaction_side", "+", "reaction_term"),
        ("reaction_term",)
    ],

    "reaction_term": [
        ("INT_LIT", "compound", "(",
         "STR_LIT", ")"),

        ("compound", "(", "STR_LIT", ")")
    ],

    "reaction_arrow": [
        ("=>",),
        ("<=>",)
    ],

    # Theory blocks

    "theory_block": [
        ("theory", "ID", ":", "NEWLINE",
         "INDENT", "theory_dirs", "DEDENT")
    ],

    "theory_dirs": [
        ("method_dir", "basis_dir"),

        ("method_dir", "basis_dir",
         "solvent_dir")
    ],

    "method_dir": [
        ("method", ":", "STR_LIT", "NEWLINE")
    ],

    "basis_dir": [
        ("basis", ":", "STR_LIT", "NEWLINE")
    ],

    "solvent_dir": [
        ("solvent", ":", "STR_LIT", "NEWLINE")
    ],

    # Task blocks

    "task_block": [
        ("task", "ID", ":", "NEWLINE",
         "INDENT", "task_body", "DEDENT"),

        ("task", "ID", "(", "param_list", ")",
         ":", "NEWLINE", "INDENT",
         "task_body", "DEDENT")
    ],

    "param_list": [
        ("param_list", ",", "param"),
        ("param",)
    ],

    "param": [
        ("ID", ":", "type_spec"),
        ("ID", ":", "theory")
    ],

    "task_body": [
        ("task_dirs",),
        ("task_dirs", "lifecycle_list")
    ],

    "task_dirs": [
        ("scheduler_dir", "cpus_dir",
         "memory_dir"),

        ("scheduler_dir", "cpus_dir",
         "memory_dir", "walltime_dir")
    ],

    "scheduler_dir": [
        ("scheduler", ":", "STR_LIT", "NEWLINE")
    ],

    "cpus_dir": [
        ("cpus", ":", "INT_LIT", "NEWLINE")
    ],

    "memory_dir": [
        ("memory", ":", "quantity", "NEWLINE")
    ],

    "walltime_dir": [
        ("walltime", ":", "DURATION_LIT", "NEWLINE"),
        ("walltime", ":", "quantity", "NEWLINE")
    ],

    # Lifecycle blocks

    "lifecycle_list": [
        ("lifecycle_list", "lifecycle_block"),
        ("lifecycle_block",)
    ],

    "lifecycle_block": [
        ("on_success", ":", "block"),
        ("on_failure", ":", "block")
    ],

    # Run statements

    "run_stmt": [
        ("run", "the", "job_ref"),
        ("run", "job_ref")
    ],

    "job_ref": [
        ("ID",),
        ("ID", "(", "expr_list", ")")
    ]
}


# ==================================================
# 9. EXPRESSIONS
# ==================================================

EXPRESSION_RULES = {

    "expression": [
        ("expression", "or", "and_expr"),
        ("and_expr",)
    ],

    "and_expr": [
        ("and_expr", "and", "eq_expr"),
        ("eq_expr",)
    ],

    "eq_expr": [
        ("eq_expr", "==", "rel_expr"),
        ("eq_expr", "!=", "rel_expr"),
        ("eq_expr", "is", "state_flag"),
        ("rel_expr",)
    ],

    "rel_expr": [
        ("rel_expr", "rel_op", "not_expr"),
        ("not_expr",)
    ],

    "rel_op": [
        ("<",),
        ("<=",),
        (">",),
        (">=",)
    ],

    "not_expr": [
        ("not", "not_expr"),
        ("arith_expr",)
    ],

    "arith_expr": [
        ("arith_expr", "+", "term"),
        ("arith_expr", "-", "term"),
        ("term",)
    ],

    "term": [
        ("term", "*", "matmul_expr"),
        ("term", "/", "matmul_expr"),
        ("term", "%", "matmul_expr"),
        ("matmul_expr",)
    ],

    "matmul_expr": [
        ("matmul_expr", "@", "power_expr"),
        ("power_expr",)
    ],

    "power_expr": [
        ("postfix_expr", "^", "power_expr"),
        ("postfix_expr",)
    ],

    "postfix_expr": [
        ("postfix_expr", ".", "to",
         "(", "unit_expr", ")"),

        ("postfix_expr", ".", "attribute"),

        ("postfix_expr", "[", "expr_list", "]"),

        ("primary",)
    ],

    "attribute": [
        ("formula",),
        ("molecular_weight",)
    ],

    "state_flag": [
        ("converged",),
        ("stationary",),
        ("radical",)
    ]
}

# ==================================================
# 10. LITERALS, LISTS, AND CALLS
# ==================================================

LITERAL_RULES = {

    "primary": [
        ("ID",),
        ("number",),
        ("quantity",),
        ("STR_LIT",),
        ("unit",),
        ("FSTR_LIT",),
        ("list_literal",),
        ("unit_list_literal",),
        ("call",),
        ("(", "expression", ")")
    ],

    "number": [
        ("INT_LIT",),
        ("FLOAT_LIT",),
        ("-", "INT_LIT"),
        ("-", "FLOAT_LIT")
    ],

    "quantity": [
        ("number", "unit")
    ],

    "list_literal": [
        ("[", "expr_list", "]")
    ],

    "unit_list_literal": [
        ("list_literal", "unit")
    ],

    "expr_list": [
        ("expr_list", ",", "expression"),
        ("expression",)
    ],

    "call": [
        ("compound", "(", "STR_LIT", ")"),

        ("contract", "(", "STR_LIT",
         ",", "expr_list", ")"),

        ("range", "(", "expression", ")"),

        ("range", "(", "expression",
         ",", "expression", ")"),

        ("ID", "(", ")"),

        ("ID", "(", "expr_list", ")")
    ]
}

# ==================================================
# 11. FUNCTION DEFINITIONS AND RETURNS
# ==================================================

FUNCTION_RULES = {

    "func_def": [
        ("def", "ID", "(", ")", ":", "block"),
        ("def", "ID", "(", "param_list", ")", ":", "block"),
        ("def", "ID", "(", ")", "->", "type_spec", ":", "block"),
        ("def", "ID", "(", "param_list", ")", "->", "type_spec", ":", "block"),
    ],

    "return_stmt": [
        ("return",),
        ("return", "expression"),
    ]
}

# ==================================================
# COMPLETE ORIGINAL GRAMMAR
# ==================================================

GRAMMAR_SECTIONS = {

    "Program Structure and Blocks": PROGRAM_RULES,

    "Declaration Statements": DECLARATION_RULES,

    "Types, Dimensions, and Units": TYPE_RULES,

    "Assignment Statements": ASSIGNMENT_RULES,

    "Input/Output Statements": IO_RULES,

    "Conditional Statements": CONDITIONAL_RULES,

    "Looping Statements": LOOP_RULES,

    "Domain-Specific Blocks": DOMAIN_RULES,

    "Expressions": EXPRESSION_RULES,

    "Literals, Lists, and Calls": LITERAL_RULES,

    "Function Definitions and Returns": FUNCTION_RULES

}


def build_original_grammar():
    """
    Assemble the complete original Calx CFG.

    No grammar transformations are applied.
    """

    from syntax_analyzer.grammar.grammar import Grammar

    grammar = Grammar(START_SYMBOL)

    for rules in GRAMMAR_SECTIONS.values():

        grammar.add_productions(rules)

    grammar.finalize()

    return grammar