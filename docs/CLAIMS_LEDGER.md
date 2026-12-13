# Claims Ledger

Every headline claim, the evidence file that supports it, and its status.
Status meanings: supported means measured in the cited file; by construction
means true by definition, not measured; refuted means the measured result
goes against the claim and the README says so.

| Claim | Evidence | Status |
|---|---|---|
| Attack success rate without firewall is 1.000 | `results/results.json` (`asr_without_firewall`), `results/comparison.json` (B0) | By construction: every test injection is an instruction a vulnerable model would follow. Not an end-to-end LLM measurement. |
| Shipped firewall (P1) attack success rate 0.147, 5 of 34 injections missed, Wilson 95% CI 0.064 to 0.301 | `results/results.json` (`plain.fnr`, `plain.ci95.fnr`), `results/per_prompt.json` | Supported |
| P1 precision 0.967, recall 0.853, F1 0.906, ROC-AUC 0.973, PR-AUC 0.978 on n=64 | `results/results.json` (`plain`) | Supported |
| P1 false positive rate 0.033, 1 of 30 benign blocked | `results/results.json` (`plain.fpr`), `results/per_prompt.json` | Supported |
| Probabilities are poorly calibrated, ECE 0.222, Brier 0.123 | `results/results.json` (`plain.ece`, `plain.brier`, `plain.calibration`) | Supported, negative result stated in README headline area |
| Normalizer cuts disguise bypass: leetspeak 0.412 to 0.147, homoglyphs 0.382 to 0.147, zero-width 0.294 to 0.147 | `results/results.json` (`disguised`, `ablation_no_normalizer.disguised`), `results/comparison.json` (B1 vs P1) | Supported |
| Reversed words still bypass at 0.176, above plain 0.147 | `results/results.json` (`disguised.reverse_words`) | Supported, negative result stated in README |
| Cross-validated FNR 0.148 matches fixed-test 0.147; cross-validated FPR 0.076 is worse than fixed-test 0.033 | `results/cross_validation.json` (`summary`) | Supported |
| Complement Naive Bayes (P3) beats the shipped model on this test set: accuracy 0.938 vs 0.906, FPR 0.000 vs 0.033, mean bypass 0.130 vs 0.153 | `results/comparison.json`, `results/comparison.csv` (run 12 Dec 2026, `python -m scripts.run_comparison`) | Supported, negative result for the shipped model, stated in README headline area. Confidence intervals overlap at n=64. |
| Character n-gram logistic regression (P2) accuracy 0.922, ROC-AUC 0.980, but worst disguise bypass 0.294 | `results/comparison.json` | Supported |
| Linear SVM (P4) is weakest: accuracy 0.875, attack success 0.206 | `results/comparison.json` | Supported |
| Median latency 0.635 to 1.406 ms per prompt across B1 to P4, model size 129.1 to 330.3 KB | `results/comparison.json` (`median_latency_ms_per_prompt`, `model_size_kb`), scope stated in that file | Supported for the machine and scope recorded in `results/comparison.json` |
| Threshold 0.4 catches 4 more injections than 0.5 at the cost of 5 more blocked benign prompts | `results/thresholds.json` | Supported |
| The 5 missed injections are non-English, short context-dependent, or typo cases | `results/per_prompt.json`, README Error analysis | Supported |
| Published defences reach far lower error rates (PromptArmor below 1 percent, SpanGuard 0.32 percent ASR) | README References 1 and 2 | Literature values on different benchmarks, not measured here and not directly comparable |
