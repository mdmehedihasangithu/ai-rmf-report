# Method notes

Working notes on design decisions. Write down what you tried, what you chose,
and why, including approaches that did not work. These notes become the
methods section of the write-up.

## 1. AI RMF mapping
- Edition of NIST AI 100-1 used, and the date it was downloaded:
- Target categories chosen for each function, with their IDs quoted
  exactly from the document:
- For each check and documentation field: the category ID(s) it supports
  and a one-line justification:
- Categories deliberately left out, and why:

## 2. Automated checks
- Accuracy: metrics reported and why; threshold used for decisions:
- Noise robustness: noise scale (sigma), repeats, which features are perturbed
  (numeric only? categorical left alone?):
- Drift: PSI binning, eps, which variables are monitored, interpretation
  thresholds and their source:
- Fairness: groups available per dataset, metrics reported, minimum group size:
- Explanation stability: explanation method, number of retrains, what
  varies between them (seed, resample), top-k used:

## 3. Model descriptions
- How `model_info.yaml` was filled for each tool, and by whom:
- Fields that were hard to fill, and what that says about the tool:

## 4. Report template
- Sections and their order; how unmapped items and missing fields are shown:
- Accessibility and readability choices (plain language, tables, no scripts):

## 5. Evaluation
- Coverage per function for each tool:
- Time to produce a report (hardware, inputs size):
- Outside reviewers: who (roles, not names), how recruited, questions asked,
  and a summary of their feedback:

## 6. What did not work
-
