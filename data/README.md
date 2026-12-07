# Data

This tool does not use a dataset of its own, and none is stored in this
repository. Its inputs are produced by the program's other tools:

| Input file | Produced by | Contents |
|---|---|---|
| `model_info.yaml` | The owner of each model | Fields listed in `ai_rmf_report.inputs.MODEL_INFO_FIELDS` |
| Predictions CSV | Each tool's evaluation run | `y_true`, `y_score`, optional `group` and `period` |
| Reference predictions CSV | Each tool (earlier period or validation set) | Same columns, used for drift |

Those tools use public or synthetic datasets; see the `data/README.md` in
each of their repositories for sources and licenses.

Copies of these input files can be placed in this folder while producing
reports; `.gitignore` keeps everything here except this file out of git.
Prediction files must not contain direct identifiers; a `group` column
should hold a coarse category (for example an age band), never a name or
account number.

Tests use small hand-made synthetic inputs only.
