
import subprocess
import sys

TEST_SUITES = {
    "test_token_preparation": 7,
    "test_structural_tokens": 10,
    "test_token_edge_cases": 23,
    "test_terminals": 9,
    "test_grammar": 10,
    "test_grammar_rules": 11,
    "test_complete_grammar": 58,
    "test_grammar_alignment": 30,
    "test_string_alignment": 20,
    "test_grammar_analysis": 23,
    "test_parsing_table": 21,
    "test_calx_parser": 28,
    "test_expressions": 90,
    "test_parse_tree": 25,
    "test_expression_structure": 16,
    "test_diagnostics": 30,
    "test_functions": 20,
}

passed = 0
failed = 0
confirmed_tests = 0

print("=" * 65)
print("CALX REGRESSION TEST SUMMARY")
print("=" * 65)

for suite, count in TEST_SUITES.items():

    result = subprocess.run(
        [sys.executable, "-X", "utf8", "-m", f"tests.{suite}"],
        capture_output=True,
        text=True,
        encoding="utf-8"
    )

    if result.returncode == 0:
        passed += 1
        confirmed_tests += count

        print(f"{suite:<35} PASSED ({count} tests)")

    else:
        failed += 1

        print(f"{suite:<35} FAILED")
        print(result.stdout)
        print(result.stderr)

print("=" * 65)
print(f"Suites passed: {passed}/{len(TEST_SUITES)}")
print(f"Suites failed: {failed}")
print(f"Confirmed tests: {confirmed_tests}/{sum(TEST_SUITES.values())}")
print("=" * 65)

sys.exit(1 if failed else 0)
