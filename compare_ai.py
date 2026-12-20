"""Compare saved AI predictions with actual pytest observations."""
import json
from pathlib import Path


def predictions(mode):
    data = json.loads(Path(f"results/qwen-{mode}.json").read_text(encoding="utf-8"))
    return json.loads(data["response"])


def observed(stage, email, expected):
    log = Path(f"results/pytest-ai-{stage}.txt").read_text(encoding="utf-8")
    test = f"::test_email[{email}-{expected}]"
    line = next(line for line in log.splitlines() if test in line)
    assert "PASSED" in line or "FAILED" in line
    return expected if "PASSED" in line else not expected


if __name__ == "__main__":
    code = predictions("code")
    spec = predictions("spec")
    cases = {"a@b.co": True, "a@b@c.co": False, "@b.co": False,
             "a@local": False, "a@test.com": False, "abc": False}
    totals = [0, 0]
    print("email | starter | Qwen code | corrected | Qwen spec")
    for email, expected in cases.items():
        before = observed("before", email, expected)
        after = observed("after", email, expected)
        assert expected == after
        print(email, before, code.get(email), after, spec.get(email), sep=" | ")
        totals[0] += code.get(email) is before
        totals[1] += spec.get(email) is after
    print("Code matches:", totals[0], "/", len(cases))
    print("Spec matches:", totals[1], "/", len(cases))
