
import re

def test_regex(pattern, test_cases):
    print(f"Testing pattern: {pattern}")
    for case in test_cases:
        match = bool(re.search(pattern, case.upper()))
        print(f"  {case}: {'MATCH' if match else 'NO MATCH'}")

if __name__ == "__main__":
    new_pattern = r'[A-Z]{4}[A-X]\d{1,3}'
    tests = ["PETR4", "VALE3", "SANB11", "BOVA11", "BOVAO4", "PETRA300", "PETRA30", "BOVAC182W2"]
    test_regex(new_pattern, tests)
