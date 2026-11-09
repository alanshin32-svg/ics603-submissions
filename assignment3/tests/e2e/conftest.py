from pathlib import Path

import pytest


def pytest_collection_modifyitems(config, items):
    if config.getoption("--base-url"):
        return

    skip = pytest.mark.skip(reason="pass --base-url to run browser tests")
    e2e_directory = Path(__file__).parent.resolve()
    for item in items:
        if Path(item.path).resolve().is_relative_to(e2e_directory):
            item.add_marker(skip)
