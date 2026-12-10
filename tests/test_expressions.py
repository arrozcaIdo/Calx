"""
Expression validation for the Calx predictive PDA.

Phases 6 and 7:
Arithmetic, Boolean, relational, and Calx-specific
expression recognition.
"""

from syntax_analyzer.calx_parser import CalxParser


# ==================================================
# PHASE 6: ARITHMETIC EXPRESSIONS
# ==================================================

ARITHMETIC_CASES = [

    # Numeric literals
    ("Integer", "5", True),
    ("Float", "3.14", True),
    ("Negative integer", "-5", True),
    ("Negative float", "-3.14", True),

    # Arithmetic operators
    ("Addition", "5 + 3", True),
    ("Subtraction", "5 - 3", True),
    ("Multiplication", "5 * 3", True),
    ("Division", "5 / 3", True),
    ("Modulo", "5 % 3", True),
    ("Exponentiation", "2 ^ 3", True),

    # Combined expressions
    ("Mixed operators", "5 + 3 * 2", True),
    ("Grouping", "(5 + 3) * 2", True),
    ("Nested grouping", "((5 + 3) * 2)", True),
    ("Repeated addition", "1 + 2 + 3", True),
    ("Repeated subtraction", "10 - 3 - 2", True),
    ("Repeated division", "12 / 3 / 2", True),
    ("Repeated exponentiation", "2 ^ 3 ^ 2", True),

    # Identifiers
    ("Identifier", "x", True),
    ("Identifier arithmetic", "x + y", True),
    ("Mixed operands", "x * 5 + y", True),

    # Invalid arithmetic
    ("Missing right operand", "5 +", False),
    ("Missing left operand", "+ 5", False),
    ("Repeated operator", "5 * * 3", False),
    ("Adjacent operands", "5 3", False),
    ("Unclosed grouping", "(5 + 3", False),
    ("Extra closing parenthesis", "5 + 3)", False),
    ("Empty expression", "", False),
]


# ==================================================
# PHASE 6: RELATIONAL AND BOOLEAN EXPRESSIONS
# ==================================================

BOOLEAN_CASES = [

    # Relational operators
    ("Less than", "x < 5", True),
    ("Greater than", "x > 5", True),
    ("Less than or equal", "x <= 5", True),
    ("Greater than or equal", "x >= 5", True),

    # Equality operators
    ("Equality", "x == 5", True),
    ("Inequality", "x != 5", True),

    # Logical operators
    ("Logical AND", "x and y", True),
    ("Logical OR", "x or y", True),
    ("Logical NOT", "not x", True),

    # Combined expressions
    ("Combined comparisons",
     "x > 0 and x < 10", True),

    ("Combined logical operators",
     "x or y and z", True),

    ("Grouped logical expression",
     "(x or y) and z", True),

    ("Negated comparison",
     "not (x == 5)", True),

    ("Arithmetic comparison",
     "x + 2 > y * 3", True),

    # Invalid expressions
    ("Missing comparison operand", "x >", False),
    ("Missing AND operand", "x and", False),
    ("Missing OR operand", "or x", False),
    ("Missing NOT operand", "not", False),
    ("Repeated comparison operator",
     "x > > 5", False),
]


# ==================================================
# PHASE 7: SCIENTIFIC QUANTITIES
# ==================================================

QUANTITY_CASES = [

    ("Integer quantity", "5 g", True),
    ("Float quantity", "2.5 bar", True),
    ("Negative quantity", "-5 g", True),
    ("Molar quantity", "2 mol", True),

    ("Quantity addition",
     "5 g + 3 g", True),

    ("Quantity multiplication",
     "5 g * 2", True),

    ("Unit conversion",
     "mass.to(g)", True),

    ("Compound unit conversion",
     "aspirin.molecular_weight.to(g / mol)", True),

    ("Missing conversion unit",
     "mass.to()", False),

    ("Malformed compound unit",
     "mass.to(g /)", False),
]


# ==================================================
# PHASE 7: COLLECTION EXPRESSIONS
# ==================================================

COLLECTION_CASES = [

    ("Single-element list", "[1]", True),

    ("Numeric list",
     "[1, 2, 3]", True),

    ("Float list",
     "[1.5, 2.5, 3.5]", True),

    ("Expression list",
     "[1 + 2, 3 * 4]", True),

    ("Identifier list",
     "[x, y, z]", True),

    ("Matrix candidate",
     "[[1, 2], [3, 4]]", True),

    ("List with unit",
     "[1, 2, 3] g", True),

    ("Matrix multiplication",
     "a @ b", True),

    ("Missing list element",
     "[1, , 3]", False),

    ("Unclosed list",
     "[1, 2", False),

    ("Missing separator",
     "[1 2 3]", False),
]


# ==================================================
# PHASE 7: CALLS AND POSTFIX EXPRESSIONS
# ==================================================

POSTFIX_CASES = [

    ("Range call",
     "range(0, 5)", True),

    ("Compound call",
     'compound("H2O")', True),

    ("Identifier-based call",
     "calculate(5)", True),

    ("Multiple arguments",
     "calculate(5, 3)", True),

    ("Expression argument",
     "calculate(5 + 3)", True),

    ("Attribute access",
     "aspirin.formula", True),

    ("Index access",
     "values[0]", True),

    ("Expression index",
     "values[1 + 2]", True),

    ("Chained indexing",
     "matrix[0][1]", True),

    ("Chained postfix expression",
     "aspirin.molecular_weight.to(g / mol)", True),

    ("Missing attribute",
     "aspirin.", False),

    ("Missing index",
     "values[]", False),

    ("Unclosed call",
     "calculate(5", False),

    ("Missing argument separator",
     "calculate(5 3)", False),
]


# ==================================================
# PHASE 7: STRING EXPRESSIONS
# ==================================================

STRING_CASES = [

    ("Ordinary string",
     '"Hello"', True),

    ("Empty string",
     '""', True),

    ("String with spaces",
     '"Hello World"', True),

    ("Formatted string",
     'f"Value: {x}"', True),

    ("Formatted arithmetic expression",
     'f"Result: {5 + 3}"', True),

    ("Multiple interpolations",
     'f"{x} and {y}"', True),

    ("Unclosed string",
     '"Hello', False),

    ("Empty interpolation",
     'f"Value: {}"', False),

    ("Invalid interpolation",
     'f"Value: {5 + }"', False),
]


# ==================================================
# TEST SUITE REGISTRY
# ==================================================

EXPRESSION_SUITES = {

    "Arithmetic": ARITHMETIC_CASES,

    "Boolean and relational": BOOLEAN_CASES,

    "Scientific quantities": QUANTITY_CASES,

    "Collections": COLLECTION_CASES,

    "Calls and postfix": POSTFIX_CASES,

    "Strings": STRING_CASES,
}


# ==================================================
# EXPRESSION TEST EXECUTION
# ==================================================

def run_expression_tests(detailed=False):

    parser = CalxParser()

    total = 0
    passed = 0

    failures = []

    print("=" * 65)
    print("CALX EXPRESSION VALIDATION")
    print("=" * 65)

    for category, cases in EXPRESSION_SUITES.items():

        category_passed = 0

        for name, expression, expected in cases:

            source = f"print({expression})"

            result = parser.parse_source(source)

            actual = result.accepted

            total += 1

            if actual == expected:

                passed += 1

                category_passed += 1

                if detailed:

                    print(f"PASS | {name}")

            else:

                failures.append({
                    "category": category,
                    "name": name,
                    "source": source,
                    "expected": expected,
                    "actual": actual,
                    "error": result.error
                })

        print(
            f"{category:<30} "
            f"{category_passed}/{len(cases)} passed"
        )

    print("=" * 65)

    print(f"Passed: {passed}/{total}")

    print(f"Failed: {len(failures)}")

    if failures:

        print("-" * 65)
        print("EXPRESSION DISCREPANCIES")
        print("-" * 65)

        for index, failure in enumerate(failures, 1):

            print(
                f"\n{index}. "
                f"{failure['category']} / "
                f"{failure['name']}"
            )

            print("Source:", failure["source"])

            print("Expected:", failure["expected"])

            print("Actual:", failure["actual"])

            if failure["error"]:

                print("Error:", failure["error"])

    print("=" * 65)

    return not failures


# ==================================================
# STANDALONE EXECUTION
# ==================================================

if __name__ == "__main__":

    import sys

    success = run_expression_tests(
        detailed="--detailed" in sys.argv
    )

    sys.exit(0 if success else 1)
