# Outside tools the team uses

Looked up 27 December 2026. **We read licenses and documentation, not the tools' code.** The versions are the
latest on that day, not a promise that they work together: your project's lock file decides that.

| Tool | Version | License | Sends data out by default? |
| --- | --- | --- | --- |
| uv | 0.14.0 | MIT or Apache 2.0 | downloads packages |
| numpy, pandas, scikit-learn | 2.5.5, 3.1.2, 1.10.0 | BSD | not looked up |
| scipy, matplotlib | 1.18.1, 3.11.2 | BSD, Matplotlib license | not looked up |
| jupyterlab, ipykernel | 4.7.0, 7.4.0 | BSD | not looked up |
| nbconvert | 7.18.0 | BSD | the HTML pages it makes load scripts from a public server when opened (seen in our test) |
| jupytext, nbstripout | 1.19.8, 0.9.2 | MIT | not looked up |
| ruff, pytest | 0.17.8, 9.2.0 | MIT | not looked up |
| pre-commit | 4.7.0 | MIT | downloads the hooks you list |
| statsmodels, papermill, pandera | 0.15.0, 2.7.0, 0.37.1 | BSD, BSD, MIT | not looked up |
| **mlflow** | 3.19.0 | Apache 2.0 | **yes**, [anonymous usage data](https://mlflow.org/docs/latest/community/usage-tracking/). Set `MLFLOW_DISABLE_TELEMETRY=true` |
| **dvc** | 3.68.0 | Apache 2.0 | **yes**, [anonymous usage data](https://doc.dvc.org/user-guide/analytics). Run `dvc config core.analytics false` |
| torch, captum, h5py | 2.16.0, 0.9.0, 3.16.0 | BSD and others | not looked up |

With private data, turn both off before the first use, and check anything marked "not looked up" if your data agreement asks for it.
