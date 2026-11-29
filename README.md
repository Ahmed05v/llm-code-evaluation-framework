# LLM Code Evaluation Framework

A newly created portfolio demonstration of how deterministic tests can evaluate candidate code. Two programming problems use synthetic cases and hand-written fixture solutions. The framework reports passes, wrong answers, syntax errors, and runtime errors.

## Run locally

Python 3.11 or later is sufficient. The project has no third-party dependencies.

```powershell
python -m unittest discover -s tests -v
python evaluate.py --output reports
```

The [fixture definitions](fixtures.py) include each problem, input, expected output, and candidate. The checked-in [JSON report](examples/results.json) and [CSV report](examples/results.csv) come from an actual run. A syntax error creates one candidate-level record. Other results are recorded per case.

## Evaluation design

- **Merge touching intervals** — Merge overlapping or touching closed intervals, returning the result in sorted order. Tests cover empty input, overlap, touching boundaries, and separation.
- **Longest run of equal values** — Find the longest contiguous run of identical values. Tests cover empty input, singleton input, multiple runs, and separated repeats.

Only callable fixtures already registered in the source are executed. The syntax fixture is compiled for diagnostics and never executed. There is no code-upload interface, sandbox, LLM call, automated quality claim, or performance benchmark. Use this demonstration to inspect evaluation logic and reporting. The small case set is insufficient to judge a real model.
