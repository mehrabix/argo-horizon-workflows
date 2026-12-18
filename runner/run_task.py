#!/usr/bin/env python3
"""Run one Horizon task module inside an Argo Workflows pod.

Parameters arrive as HORIZON_PARAM_<NAME> environment variables populated from
the WorkflowTemplate parameter form. Horizon REST credentials come from the
optional Kubernetes Secret `argo/horizon-credentials` exposed as HORIZON_* env.

Use --validate-only to validate parameter conversion without importing or
executing the task (used by the validate-params DAG step).
"""
from __future__ import annotations

import argparse
import ast
import importlib
import inspect
import json
import os
import sys
from pathlib import Path

REPO_ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(REPO_ROOT))

SCHEMA = json.loads((REPO_ROOT / 'param_schema.json').read_text())
NONE_SENTINEL = '__HORIZON_NONE__'


class TaskInputError(RuntimeError):
    pass


def _env_name(name: str) -> str:
    return 'HORIZON_PARAM_' + name.upper()


def _parse_bool(value: str) -> bool:
    lowered = value.strip().lower()
    if lowered in ('true', '1', 'yes', 'y', 'on'):
        return True
    if lowered in ('false', '0', 'no', 'n', 'off'):
        return False
    raise TaskInputError(f"not a boolean: {value!r} (use true or false)")


def convert(arg: dict, raw: str | None):
    name = arg['name']
    typ = arg['type']
    required = arg['required']
    default = arg.get('default')

    if raw is None:
        if required:
            raise TaskInputError(f"Missing required parameter: {name}")
        return default

    if raw == '' or (default is None and raw == NONE_SENTINEL):
        if required:
            raise TaskInputError(f"Missing required parameter: {name}")
        if default is None:
            return None
        if isinstance(default, str):
            return '' if default == '' else default
        return default

    try:
        if typ == 'string':
            return raw
        if typ == 'integer':
            return int(raw.strip())
        if typ == 'number':
            return float(raw.strip())
        if typ == 'boolean':
            return _parse_bool(raw)
        if typ in ('array', 'object'):
            try:
                return json.loads(raw)
            except json.JSONDecodeError:
                return ast.literal_eval(raw)
    except TaskInputError:
        raise
    except Exception as exc:
        raise TaskInputError(f"Invalid {typ} value for parameter {name}: {exc}") from exc

    return raw


def horizon_config() -> dict:
    url = os.environ.get('HORIZON_URL', '').strip()
    username = os.environ.get('HORIZON_USERNAME', '').strip()
    password = os.environ.get('HORIZON_PASSWORD', '')
    if not url or not username or not password:
        raise TaskInputError(
            "Horizon credentials are not configured. Create Kubernetes Secret "
            "argo/horizon-credentials with keys url, username, password, domain, verify_ssl "
            "(see README)."
        )
    if not url.startswith('http'):
        url = 'https://' + url
    verify_raw = os.environ.get('HORIZON_VERIFY_SSL', '').strip()
    verify_ssl = True if not verify_raw else _parse_bool(verify_raw)
    return {
        'url': url,
        'username': username,
        'password': password,
        'domain': os.environ.get('HORIZON_DOMAIN', ''),
        'verify_ssl': verify_ssl,
    }


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument('--task', required=True)
    parser.add_argument('--validate-only', action='store_true')
    args = parser.parse_args()
    task = args.task

    meta = SCHEMA.get('tasks', {}).get(task)
    if not meta:
        print(f"Unknown Horizon task: {task}", file=sys.stderr)
        return 2

    kwargs = {}
    for arg in meta['args']:
        kwargs[arg['name']] = convert(arg, os.environ.get(_env_name(arg['name'])))

    if args.validate_only:
        print(json.dumps({
            'task': task,
            'validated': True,
            'requires_horizon': bool(meta.get('has_horizon')),
            'parameters': sorted(kwargs),
        }, indent=2))
        return 0

    fn = importlib.import_module(f'horizon_tasks.scripts.{task}').main
    if 'horizon' in inspect.signature(fn).parameters:
        kwargs['horizon'] = horizon_config()

    result = fn(**kwargs)
    if result is not None:
        try:
            print(json.dumps(result, indent=2, default=str))
        except Exception:
            print(str(result))
    return 0


if __name__ == '__main__':
    try:
        raise SystemExit(main())
    except TaskInputError as exc:
        print(f"ERROR: {exc}", file=sys.stderr)
        raise SystemExit(1)
