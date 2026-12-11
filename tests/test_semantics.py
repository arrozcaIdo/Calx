from semantic_analyzer.registry import ELEMENTS, COMPOUNDS, resolve_compound, parse_formula_string
from semantic_analyzer.semantics import (
    SemanticAnalyzer,
    CalxType,
    DIM_VECTORS,
    DimensionalError,
    StoichiometricError,
)


def run_tests():
    print("=== 1. Registry Completeness Check ===")
    assert len(ELEMENTS) == 118, f"Expected 118 elements, got {len(ELEMENTS)}"
    assert ELEMENTS["H"]["atomic_number"] == 1
    assert ELEMENTS["Og"]["atomic_number"] == 118
    print(f"PASS: Loaded all {len(ELEMENTS)} IUPAC elements and {len(COMPOUNDS)} compound aliases.")

    print("\n=== 2. Compound Resolution & Introspectors (.formula & .molecular_weight) ===")
    # Common name lookup (case-insensitive)
    aspirin = resolve_compound("aspirin")
    assert aspirin.formula == "C9H8O4", f"Expected C9H8O4, got {aspirin.formula}"
    assert aspirin.molecular_weight == 180.159, f"Unexpected MW: {aspirin.molecular_weight}"
    print(f"PASS: compound('aspirin') -> formula={aspirin.formula}, MW={aspirin.molecular_weight} g/mol")

    water = resolve_compound("water")
    assert water.formula == "H2O"
    assert water.molecular_weight == 18.015
    print(f"PASS: compound('water')   -> formula={water.formula}, MW={water.molecular_weight} g/mol")

    # Direct formula fallback (not explicitly in COMMON_COMPOUNDS, e.g., C8H18)
    octane = resolve_compound("C8H18")
    assert octane.formula == "C8H18"
    print(f"PASS: compound('C8H18')   -> formula={octane.formula}, MW={octane.molecular_weight} g/mol")

    # Hill-system ordering check (Carbon first, Hydrogen second, then alphabetical: O before S)
    non_hill = resolve_compound("O2H4C2S")
    assert non_hill.formula == "C2H4O2S", f"Hill ordering failed: {non_hill.formula}"
    print(f"PASS: Hill ordering ('O2H4C2S') -> {non_hill.formula}")

    print("\n=== 3. Invalid Formula / Unknown Element Rejection ===")
    for bad_input in ["H2Z", "123", "water!!"]:
        try:
            resolve_compound(bad_input)
            assert False, f"Should have failed for '{bad_input}'"
        except ValueError as e:
            print(f"PASS: Rejected '{bad_input}' -> {e}")

    print("\n=== 4. Semantic Integration (Dimensional Algebra & Stoichiometry) ===")
    sem = SemanticAnalyzer()

    # Mass = aspirin.molecular_weight (Mass / Amount) * 0.5 mol (Amount)
    mw_type, _ = sem.check_mol_attribute(aspirin, "molecular_weight")
    amount_type = CalxType("Float", dim=DIM_VECTORS["Amount"])
    total_mass_type = sem.check_binary_op("*", mw_type, amount_type)
    assert total_mass_type.dim == DIM_VECTORS["Mass"], f"Expected Mass dim, got {total_mass_type.dim}"
    print(f"PASS: [Mass/Amount] * [Amount] -> {total_mass_type.dim} (Mass)")

    # Valid balanced reaction: 2 H2 + 1 O2 => 2 H2O
    assert sem.validate_reaction([(2, "H2"), (1, "O2")], [(2, "H2O")]) is True
    print("PASS: Balanced reaction 2 H2 + 1 O2 => 2 H2O verified")

    # Unbalanced reaction: 2 H2 + 1 O2 => 1 H2O (must raise StoichiometricError)
    try:
        sem.validate_reaction([(2, "H2"), (1, "O2")], [(1, "H2O")])
        assert False, "Unbalanced reaction should have raised StoichiometricError"
    except StoichiometricError as e:
        print(f"PASS: Caught unbalanced reaction -> {e}")

    print("\nALL REGISTRY & SEMANTIC TESTS PASSED!")


if __name__ == "__main__":
    run_tests()