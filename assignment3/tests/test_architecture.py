"""The two approved architecture checks from TESTING.md."""

import ast
import sys
from pathlib import Path

SOURCE = Path(__file__).resolve().parents[1] / "src" / "pharmaphriend"
MODULES = {path.stem: path for path in SOURCE.glob("*.py")}
FORBIDDEN = {
    "fastapi",
    "fasthtml",
    "pydantic_ai",
    "openai",
    "anthropic",
    "google",
    "sqlalchemy",
    "sqlite3",
}


def imports(path):
    """Resolve static imports, including aliases and relative project imports."""
    found = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            found.update(alias.name for alias in node.names)
        elif isinstance(node, ast.ImportFrom):
            base = "pharmaphriend" if node.level else ""
            if node.module:
                base = f"{base}.{node.module}" if base else node.module
                found.add(base)
            found.update(f"{base}.{alias.name}" for alias in node.names)
    return found


def project_module(name):
    parts = name.split(".")
    if parts[0] == "pharmaphriend" and len(parts) > 1:
        return parts[1] if parts[1] in MODULES else None
    return None


def dependencies(start):
    pending = [start, "__init__"]
    visited = set()
    while pending:
        current = pending.pop()
        if current in visited:
            continue
        visited.add(current)
        names = imports(MODULES[current])
        yield current, names
        pending.extend(module for name in names if (module := project_module(name)))


def test_rules_have_no_framework_dependencies():
    """Rules/catalog remain independent, including through project imports."""
    allowed = {"rules", "catalog", "__init__"}
    for start in ("rules", "catalog"):
        for module, names in dependencies(start):
            assert module in allowed, f"{start} indirectly depends on {module}"
            assert not {name.split(".")[0] for name in names} & FORBIDDEN, (
                module,
                names,
            )
            assert not {project_module(name) for name in names} - allowed - {None}, (
                module,
                names,
            )
    # The other agreed inner-module boundaries are part of this same check.
    assert not {name.split(".")[0] for name in imports(MODULES["schemas"])} & FORBIDDEN
    assert not {project_module(name) for name in imports(MODULES["schemas"])} - {
        "rules",
        "catalog",
        "__init__",
        None,
    }
    assert {
        name.split(".")[0] for name in imports(MODULES["errors"])
    } <= sys.stdlib_module_names


def test_only_model_adapter_imports_pydanticai():
    """Every application Python file is inspected; test fixtures are exempt."""
    for path in SOURCE.rglob("*.py"):
        if path == SOURCE / "model_adapter.py":
            continue
        assert not any(
            name == "pydantic_ai" or name.startswith("pydantic_ai.")
            for name in imports(path)
        ), f"{path.name} imports PydanticAI outside the model adapter"
