import importlib

import pytest

MODULES = [
    "cba",
]
@pytest.mark.smoke
@pytest.mark.parametrize("module_name", MODULES)
def test_package_imports(module_name):
    module = importlib.import_module(module_name)
    assert module is not None