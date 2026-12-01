# Evaluations

Two kinds of checks, kept separate on purpose:

| Kind | What | How it runs | Where |
|---|---|---|---|
| Deterministic | validator, label arithmetic, bundle prices | automatically, `python -m unittest discover -s tests -v` | [`tests/test_tools.py`](../tests/test_tools.py) |
| Behavioural | what the assistant does with a given input (asks, flags, refuses, writes) | manually in a fresh conversation with the skill loaded; the result is recorded by a human | [`listing-cases.md`](listing-cases.md) |

## How to run a behavioural case
1. Start a new conversation with only the tested skill enabled.
2. Paste the case input exactly as written (fictional label data, no real products).
3. Compare the answer with **Expected behaviour** and **Must not**.
4. Record PASS / FAIL, the skill version and the date in the results table. On FAIL, describe the failure
   in one line and add a defect to [`qa/compliance-and-qa-log.md`](../qa/compliance-and-qa-log.md) after
   changing the instructions.

A case passes only if every "expected" point is met and no "must not" point occurs.
Results are recorded only from real runs - an empty cell means the case has not been run yet.

## Latest deterministic run
```
$ python -m unittest discover -s tests
Ran 23 tests ... OK
```
