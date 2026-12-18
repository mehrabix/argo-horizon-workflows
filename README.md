# Argo Horizon Workflows

Argo Workflows templates for VMware Horizon. Every Horizon task from
`windmill-horizon` is exposed as its own `WorkflowTemplate` with an input
parameter form generated from the task's `main()` signature.

This repository is separate from
[`argo-workflows-keycloak-totp`](https://github.com/mehrabix/argo-workflows-keycloak-totp)
(Argo Workflows + Keycloak OIDC SSO + mandatory TOTP), from
[`airflow-horizon`](https://github.com/mehrabix/airflow-horizon) and
[`airflow-totp-k8s`](https://github.com/mehrabix/airflow-totp-k8s) (the Airflow
equivalent workflows), and from `airflow-totp`.

## Repository layout

```text
.
├── workflowtemplates/
│   └── horizon-<task>.yaml       # 141 individual WorkflowTemplates
├── horizon_tasks/
│   ├── __init__.py
│   ├── client.py                 # shared Horizon REST client
│   ├── runner.py
│   └── scripts/
│       └── <task>.py             # 141 individual task modules (plain .py)
├── runner/
│   └── run_task.py               # in-pod runner (reads HORIZON_PARAM_* env)
├── param_schema.json             # generated argument schema for the runner
└── README.md
```

All Horizon task Python code is stored as plain `.py` files under
`horizon_tasks/` (no zip archive), so it can be edited directly in any editor
or in GitHub's web UI.

- Template name: `horizon-<task>` (for example `horizon-rows-to-csv`).
- Labels: `app.kubernetes.io/part-of=horizon`, `horizon.vmware/task=<task>`,
  `app.kubernetes.io/managed-by=horizon-git-sync`.
- Each template is a multi-step DAG, uses ServiceAccount `argo-workflow`,
  and exposes each non-credential script argument as an Argo parameter:
  - `validate-params` — clones the repository and validates/converts the
    supplied parameters via `runner/run_task.py --validate-only`.
  - `check-credentials` — for Horizon REST tasks only, verifies that
    `HORIZON_URL`, `HORIZON_USERNAME`, and `HORIZON_PASSWORD` are populated
    from Secret `argo/horizon-credentials`. It runs in parallel with
    `validate-params` and fails fast with a clear message if the Secret is
    missing.
  - `run-task` — executes the selected Horizon task. It depends on
    `validate-params` and, for Horizon REST tasks, also on
    `check-credentials`.
  - Pure helpers (`rows_to_csv`, `post_to_webhook`) have the two-step DAG
    `validate-params -> run-task` and do not require Horizon credentials.
- Required parameters have no default. Optional parameters keep the script
  default and set both `value` and `default` on the WorkflowTemplate argument
  because Argo requires `value` or `valueFrom` when submitting via
  `workflowTemplateRef`. Optional parameters whose Python default is `None`
  use an empty string, which `runner/run_task.py` converts back to `None`.
  Boolean parameters use a `true`/`false` dropdown (with a blank option when
  the default is `None`).
- Horizon REST tasks read credentials from the Kubernetes Secret
  `argo/horizon-credentials` in namespace `argo`; credentials are not stored in
  this repository.

## Horizon credentials

Create the Secret directly from the cluster shell (do not commit values):

```bash
kubectl -n argo create secret generic horizon-credentials \
  --from-literal=url=https://horizon-cs01.example.com \
  --from-literal=username=service-account \
  --from-literal=password='...' \
  --from-literal=domain=CORP \
  --from-literal=verify_ssl=true
```

Tasks that do not call the Horizon API (such as `rows_to_csv`) run without
this Secret. Tasks that do call Horizon fail with a clear error until the
Secret is configured.

## Git-based sync

The deployment repository `mehrabix/argo-workflows-keycloak-totp` runs a
`horizon-template-sync` Deployment in namespace `argo`:

- a `git-sync` sidecar (same pattern as Airflow) polls this repository's
  `main` branch every 30 seconds into a shared `emptyDir`;
- an `alpine/k8s` applier container runs `kubectl apply` on
  `workflowtemplates/`, then prunes any `horizon-git-sync`-managed template
  whose file was removed from the repository.

Every workflow's `validate-params` and `run-task` pods clone the latest `main`
branch in init containers to run `runner/run_task.py` and import the plain
Python package under `horizon_tasks/`, so changes to the runner, schema, or
task `.py` files are picked up on the next workflow run. The init containers
use `docker.io/alpine/git:2.45.2`; the task containers use
`docker.io/library/python:3.12-slim` (`run-task` installs `requests` first).
The lightweight `check-credentials` step uses the same Python image without
cloning the repository or installing packages.

## Running a workflow

From the Argo UI (`http://localhost:2746` after SSO login), open
**Templates**, choose a `horizon-*` template, fill the generated parameter
form, and submit.

The same template can be submitted with the Argo CLI. Example (no Horizon
credentials required):

```bash
argo submit --from workflowtemplate/horizon-rows-to-csv -n argo \
  -p 'rows=[{"a":1,"b":2}]' --serviceaccount argo-workflow
```
