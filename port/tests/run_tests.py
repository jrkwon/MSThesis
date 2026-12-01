"""Regression tests: run the ported generator on the original .RCK inputs."""
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
import rock  # noqa: E402

CASES = os.path.join(os.path.dirname(os.path.abspath(__file__)), "cases.json")


def main():
    with open(CASES, encoding="utf-8") as f:
        cases = json.load(f)
    failures = 0
    for case in cases:
        source = rock.read_original(case["input"])
        try:
            got, _ = rock.generate(source)
            # Verbose mode must not change the result.
            got_verbose, trace = rock.generate(source, verbose=True)
        except rock.GenerationError as e:
            got, got_verbose, trace = f"<error: {e}>", None, ""
        ok = got == case["expected"] and got_verbose == got and trace
        failures += not ok
        print(f"{'PASS' if ok else 'FAIL'}  {case['input']:13} {got}")
        if not ok:
            print(f"      expected: {case['expected']}")
            if got_verbose != got:
                print(f"      verbose:  {got_verbose}")
    print(f"\n{len(cases) - failures}/{len(cases)} passed")
    return 1 if failures else 0


if __name__ == "__main__":
    sys.exit(main())
