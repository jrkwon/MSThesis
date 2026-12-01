"""Regression tests: run each build variant on the original .RCK inputs.

Each case in cases.json has "expected" (the original variant) and, where the
fixes change the result, "expected_fixed" (the fixed variant). Without
"expected_fixed", both variants must produce "expected". The value "<error>"
means the generator is expected to exit without a result.
"""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rock  # noqa: E402

CASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.json")
ERROR = "<error>"


def expected_for(case, variant):
    if variant == "fixed":
        return case.get("expected_fixed", case["expected"])
    return case["expected"]


def main():
    with open(CASES, encoding="utf-8") as f:
        cases = json.load(f)
    total = failures = 0
    for variant in rock.VARIANTS:
        print(f"[{variant}]")
        for case in cases:
            total += 1
            want = expected_for(case, variant)
            source = rock.read_original(case["input"])
            try:
                got, _ = rock.generate(source, variant=variant)
                # Verbose mode must not change the result.
                got_verbose, trace = rock.generate(source, verbose=True,
                                                   variant=variant)
            except rock.GenerationError:
                got = got_verbose = ERROR
                trace = ""
            if want == ERROR:
                ok = got == ERROR
            else:
                ok = got == want and got_verbose == got and trace
            failures += not ok
            print(f"{'PASS' if ok else 'FAIL'}  {case['input']:13} {got}")
            if not ok:
                print(f"      expected: {want}")
                if got_verbose != got:
                    print(f"      verbose:  {got_verbose}")
        print()
    print(f"{total - failures}/{total} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
