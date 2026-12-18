"""Small compatibility layer so the DAGs work on Airflow 2.4+ and 3.x."""
try:  # Airflow 3
    from airflow.sdk import dag, task, Param
except ImportError:  # Airflow 2
    from airflow.decorators import dag, task
    from airflow.models.param import Param

try:
    from airflow.sdk import Variable
except ImportError:
    from airflow.models import Variable

try:
    from airflow.sdk.bases.hook import BaseHook
except ImportError:
    try:
        from airflow.hooks.base import BaseHook
    except ImportError:  # pragma: no cover
        BaseHook = None

from airflow.exceptions import AirflowFailException  # noqa: E402,F401
