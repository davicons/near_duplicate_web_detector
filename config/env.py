import sys
from pathlib import Path

from decouple import Csv, config


BASE_DIR = Path(__file__).resolve().parent.parent


def env_bool(name, default):
    return config(name, default=default, cast=bool)


def env_csv(name, default):
    return config(name, default=default, cast=Csv())


def env_float(name, default):
    return config(name, default=default, cast=float)


def env_int(name, default):
    return config(name, default=default, cast=int)


def env_str(name, default):
    return config(name, default=default)


def is_test_command():
    return "test" in sys.argv or "pytest" in sys.argv[0]
