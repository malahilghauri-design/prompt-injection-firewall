# PRD: Prompt Injection Firewall

Author: Malahil Ghauri, BS Artificial Intelligence, The Islamia University of Bahawalpur.

## Problem
A small, fully offline guardrail that screens prompts before they reach an
LLM. It first strips character-level disguises (emoji smuggling, leetspeak,
homoglyphs, zero-width characters), then classifies the cleaned prompt with
TF-IDF plus logistic regression. A Flask proxy exposes the check as
`POST /check`.

## Users
Students, researchers and judges evaluating this work. Primary user is named in README.

## Scope
In scope: code, evaluation, figures, demo and documentation in this folder.
Out of scope: paid services, private data, unapproved public claims.

## Success criteria
Measured results, not claims: Shipped accuracy 0.906, attack success 0.147; ComplementNB 0.938 / 0.118. Pushed GitHub 9 Dec 2026.

## Requirements
- Frozen evaluation protocol, baselines and oracle where possible
- Accuracy tables, graphs, cost and latency where relevant
- Claims ledger, reproducibility, citation
- Speakable brief before any interview, pitch or submission
