# Roadmap to v0.1

Project E, tool E2. Work begins **December 2026**. Every function below
currently raises `NotImplementedError`, and its tests are skipped until you
implement it; once implemented, the tests run and must pass.

## Before you start
- [x] GitHub repository created and this starter kit pushed as the first
      commit.
- [ ] Add your ORCID iD to CITATION.cff.
- [ ] Create a virtual environment, install `requirements.txt`, and confirm
      `pytest` runs. If pip reports a version conflict, adjust the pins and
      note the change in CHANGELOG.md.
- [ ] Connect the repository to Zenodo (zenodo.org → GitHub → enable this
      repo) so each GitHub release gets a DOI.

## Weeks 1–4: test suite
- [ ] `checks.accuracy_metrics`
- [ ] `checks.noise_robustness`
- [ ] `checks.psi`
- [ ] `checks.group_gaps`
- [ ] `checks.explanation_stability`
- [ ] `inputs.load_model_info`, `inputs.missing_model_info`,
      `inputs.load_predictions`
- [ ] `rmf.load_mapping`, `rmf.validate_mapping`
- [ ] Read NIST AI 100-1 and fill in the `category` entries in
      `src/ai_rmf_report/rmf_mapping.yaml` with the document's exact IDs;
      record the reasoning in `docs/methods.md`

## Weeks 5–8: report template
- [ ] Write `templates/report.md.j2` and `templates/report.html.j2` under
      `src/ai_rmf_report/`, and make sure the templates and
      `rmf_mapping.yaml` are included when the package is built (package
      data in pyproject.toml)
- [ ] `report.build_report`
- [ ] `report.render_markdown`, `report.render_html`
- [ ] `report.generate_report`
- [ ] First full report for `fraud-stream-detector` or `credit-risk-xai`

## Weeks 9–12: reports for every tool, release
- [ ] `rmf.coverage`
- [ ] A `model_info.yaml` and a report for each of the program's other tools;
      coverage and timing tables saved to `results/`
- [ ] Collect feedback from outside reviewers and summarize it in
      `docs/methods.md`
- [ ] Fill the Results table in README.md from `results/`
- [ ] Complete `docs/methods.md`, including what did not work
- [ ] Update CHANGELOG.md, set `version` in pyproject.toml and CITATION.cff
      to 0.1.0, and publish GitHub release `v0.1.0` (Zenodo mints the DOI)
- [ ] Add the DOI to CITATION.cff and README.md
- [ ] Short methods write-up or preprint that cites the repository and DOI

## Ground rules
- Commit your own work as you go; never backdate commits or releases.
- Public or synthetic data only; never commit data files.
- Report results honestly, including limitations and negative results.
- Never describe a report as certifying compliance or as endorsed by NIST.
