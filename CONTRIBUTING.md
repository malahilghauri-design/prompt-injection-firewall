# Contributing

This is a student research project. Contributions are welcome if they keep
the project honest and reproducible.

- Keep the code short and readable. No extra layers, no unused helpers.
- Every number in the README must come from a run of
  `python -m scripts.run_evaluation` (headline metrics) or
  `python -m scripts.threshold_sweep` (threshold table and per-prompt
  probabilities). Never write a number before you have measured it.
- Add a test for any new behaviour in `tests/`. Run
  `python -m pytest tests/ -q` before submitting.
- If you add a disguise type or a dataset, cite the source in the README
  and note the change.
- Do not add em dashes or en dashes to user-facing text.
- Do not weaken the firewall to make the numbers look better. Report the
  false negative rate honestly.
