# ai-rmf-report

**Evaluation reports for machine-learning models, organized by the four NIST AI RMF functions: Govern, Map, Measure, Manage.**

![tests](https://github.com/mdmehedihasangithu/ai-rmf-report/actions/workflows/tests.yml/badge.svg)
License: Apache-2.0 · Status: in development (pre-release)

## Problem

Organizations that adopt the NIST AI Risk Management Framework still have
to turn it into evidence for each model: who owns it, what it is for, how
it was tested, and how it will be watched after deployment. In practice
this evidence is assembled by hand, inconsistently, and often without
repeatable tests behind the numbers.

This tool runs a standard set of automated checks on any model in this
program (accuracy, robustness to noisy inputs, distribution drift, gaps in
error rates between groups, and stability of explanations across
retrains), combines them with a short model description written by the
model owner, and renders a Markdown or HTML report organized by the four AI
RMF functions. A mapping table (YAML) records which AI RMF category each
check and each documentation field is meant to support, so the mapping is
explicit and reviewable rather than implied.

It is part of an open-source program on secure, explainable AI for real-time
risk detection in U.S. financial and healthcare information systems, and is
organized around:

> National Institute of Standards and Technology. (2023). *Artificial
> Intelligence Risk Management Framework (AI RMF 1.0)* (NIST AI 100-1).
> https://doi.org/10.6028/NIST.AI.100-1

This project is not affiliated with or endorsed by NIST. A report produced
by this tool is evidence for a human review; it does not certify that a
model or organization is compliant with the AI RMF or any law.

## Installation

```bash
git clone https://github.com/mdmehedihasangithu/ai-rmf-report.git
cd ai-rmf-report
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -r requirements.txt -r requirements-dev.txt
pip install -e .
pytest
```

Requires Python 3.11 or later.

## Quick start (planned API for v0.1)

```python
import numpy as np
from ai_rmf_report import checks, report, rmf
from ai_rmf_report.checks import CheckResult

# Checks that need the model itself are run by the calling tool ...
# (model, X_test and mean_abs_shap_per_retrain come from that tool)
robust = checks.noise_robustness(lambda X: model.predict_proba(X)[:, 1], X_test, sigma=0.1)
stable = checks.explanation_stability(np.vstack(mean_abs_shap_per_retrain), top_k=5)

# ... and passed in with everything else.
path, seconds = report.generate_report(
    "model_info.yaml", "predictions_test.csv", "reports/credit-risk-xai.html",
    reference_predictions_path="predictions_reference.csv",
    extra_results=[CheckResult("noise_robustness", robust),
                   CheckResult("explanation_stability", stable)],
    fmt="html",
)
print(f"report written to {path} in {seconds:.2f} s")

problems = rmf.validate_mapping(rmf.load_mapping(), checks.CHECK_NAMES)
print("mapping problems:", problems)
```

## Inputs

No datasets are stored in this repository. The inputs are the models and
results of the program's other tools; see [data/README.md](data/README.md).

| Input | Provided by | Used for |
|---|---|---|
| `model_info.yaml` (owner, intended use, limitations, monitoring plan, ...) | The model owner, for each tool | GOVERN and MAP sections |
| Predictions CSV (`y_true`, `y_score`, optional `group`) | Each tool's test run | Accuracy, fairness gaps |
| Reference predictions CSV | An earlier period or the validation set | Drift (PSI) |
| A prediction function and retrained importances | The calling tool | Noise robustness, explanation stability |

Planned subjects: `fraud-stream-detector`, `fraud-drift-monitor`,
`credit-risk-xai`, `credit-fairness-audit`, `ehr-access-anomaly`,
`fhir-integrity-validator`, `deid-risk-scorer`, `fedlearn-health`, and
`decision-audit-trail`. For a tool that does not produce a scored model
(for example `decision-audit-trail`), the report will be mostly
documentation.

## Evaluation

| Measure | How it is assessed |
|---|---|
| Coverage of AI RMF categories | Share of the targeted categories, per function, that at least one check or documentation field supports (`rmf.coverage`) |
| Time to produce a report | Wall-clock seconds from inputs to rendered report (`generate_report`) |
| Usefulness | Structured feedback from outside reviewers (for example risk, compliance, or clinical informatics staff) on whether the report helps them review a model |

The checks themselves are tested against small hand-computed examples.

## Results

No results yet. This table will be filled from `results/` once reports are
produced, with the commit used for each row.

| Tool reported on | Categories covered (G / Map / Measure / Manage) | Time to report (s) | Reviewer feedback |
|---|---|---|---|
| — | — | — | — |

## Limitations

- The mapping from checks to AI RMF categories is the author's
  interpretation. It is published in `rmf_mapping.yaml` so others can
  dispute it.
- Automated checks cover only part of MEASURE. Most of GOVERN, MAP, and
  MANAGE depends on organizational practice that a report can describe but
  not verify.
- Fairness gaps depend on the groups available in the data; public
  datasets often lack the attributes needed, and small groups give noisy
  rates.
- PSI thresholds and other cut-offs are conventions, not standards.

## Responsible use

Use the report as input to a human review, not as an approval. Do not
present it as proof of compliance, and do not describe it as endorsed by
NIST. Fill in the model description honestly; fields left empty appear as
"Not provided" rather than being filled automatically. Decisions made by the
models under review can be recorded with the companion tool
`decision-audit-trail`.

## How to cite

Use the "Cite this repository" button on GitHub, which reads
[CITATION.cff](CITATION.cff). Each release is archived on Zenodo with a DOI.

## License

Apache License 2.0. See [LICENSE](LICENSE).
