import importlib.util
import json
import shutil
import tomllib
from pathlib import Path

from app.utils.runtime_paths import (
    resolve_runtime_roots,
    runtime_backend_root_candidates,
    runtime_project_root_candidates,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
REQUIRED_ARTIFACTS = (
    "f1_stratpredict_model.joblib",
    "feature_importance.csv",
    "model_metrics.json",
    "strategy_comparison.csv",
    "tyre_age_curves.csv",
)


def test_vercel_bundle_layout_resolves_optimizer_and_all_artifacts(
    tmp_path: Path,
) -> None:
    function_root = tmp_path / "var" / "task"
    module_file = function_root / "app" / "services" / "strategy_service.py"
    module_file.parent.mkdir(parents=True)
    module_file.touch()

    shutil.copy2(
        REPOSITORY_ROOT / "strategy_optimizer.py",
        function_root / "strategy_optimizer.py",
    )
    artifact_directory = function_root / "backend" / "artifacts"
    artifact_directory.mkdir(parents=True)
    for artifact_name in REQUIRED_ARTIFACTS:
        shutil.copy2(
            REPOSITORY_ROOT / "backend" / "artifacts" / artifact_name,
            artifact_directory / artifact_name,
        )

    project_root, backend_root = resolve_runtime_roots(module_file)

    assert project_root == function_root
    assert backend_root == function_root / "backend"
    assert (project_root / "strategy_optimizer.py").is_file()
    assert {
        artifact.name for artifact in (backend_root / "artifacts").iterdir()
    } == set(REQUIRED_ARTIFACTS)
    spec = importlib.util.spec_from_file_location(
        "simulated_vercel_strategy_optimizer",
        project_root / "strategy_optimizer.py",
    )
    assert spec is not None and spec.loader is not None
    optimizer_module = importlib.util.module_from_spec(spec)
    spec.loader.exec_module(optimizer_module)
    assert callable(optimizer_module.optimize_strategies)


def test_flattened_vercel_layout_never_walks_above_var_task(
    tmp_path: Path,
) -> None:
    function_root = tmp_path / "var" / "task"
    module_file = function_root / "app" / "services" / "strategy_service.py"
    module_file.parent.mkdir(parents=True)
    module_file.touch()
    (function_root / "artifacts").mkdir()

    candidates = runtime_project_root_candidates(module_file)
    project_root, backend_root = resolve_runtime_roots(module_file)

    assert candidates == (function_root,)
    assert project_root == function_root
    assert backend_root == function_root / "backend"
    assert project_root != function_root.parent


def test_flattened_vercel_artifacts_are_found_at_var_task(
    tmp_path: Path,
) -> None:
    function_root = tmp_path / "var" / "task"
    module_file = function_root / "app" / "services" / "analytics_service.py"
    module_file.parent.mkdir(parents=True)
    module_file.touch()
    shutil.copy2(
        REPOSITORY_ROOT / "strategy_optimizer.py",
        function_root / "strategy_optimizer.py",
    )
    artifact_directory = function_root / "artifacts"
    artifact_directory.mkdir()
    for artifact_name in REQUIRED_ARTIFACTS:
        shutil.copy2(
            REPOSITORY_ROOT / "backend" / "artifacts" / artifact_name,
            artifact_directory / artifact_name,
        )

    project_root, backend_root = resolve_runtime_roots(module_file)

    assert runtime_backend_root_candidates(module_file) == (
        function_root / "backend",
        function_root,
    )
    assert project_root == function_root
    assert backend_root == function_root
    assert (
        backend_root / "artifacts" / "strategy_comparison.csv"
    ).is_file()


def test_vercel_config_includes_optimizer_and_backend_artifacts() -> None:
    config = json.loads((REPOSITORY_ROOT / "vercel.json").read_text(encoding="utf-8"))
    entrypoint = tomllib.loads(
        (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )["tool"]["vercel"]["entrypoint"]
    entrypoint_path = entrypoint.split(":", maxsplit=1)[0].replace(".", "/") + ".py"
    assert entrypoint_path in config["functions"]

    include_files = config["functions"][entrypoint_path]["includeFiles"]
    assert "strategy_optimizer.py" in include_files
    assert "backend/artifacts/**" in include_files
