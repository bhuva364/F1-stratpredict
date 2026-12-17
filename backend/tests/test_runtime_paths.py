import fnmatch
import json
import shutil
import tomllib
from pathlib import Path

from app.utils.runtime_paths import (
    resolve_runtime_backend_root,
    runtime_backend_root_candidates,
)


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
REQUIRED_ARTIFACTS = (
    "f1_stratpredict_model.joblib",
    "feature_importance.csv",
    "model_metrics.json",
    "strategy_comparison.csv",
    "tyre_age_curves.csv",
)


def _copy_required_artifacts(artifact_directory: Path) -> None:
    artifact_directory.mkdir(parents=True)
    for artifact_name in REQUIRED_ARTIFACTS:
        shutil.copy2(
            REPOSITORY_ROOT / "backend" / "artifacts" / artifact_name,
            artifact_directory / artifact_name,
        )


def test_backend_artifact_paths_resolve_in_local_layout(tmp_path: Path) -> None:
    backend_root = tmp_path / "backend"
    module_file = backend_root / "app" / "services" / "analytics_service.py"
    module_file.parent.mkdir(parents=True)
    module_file.touch()
    _copy_required_artifacts(backend_root / "artifacts")

    assert resolve_runtime_backend_root(module_file) == backend_root


def test_backend_artifacts_resolve_in_flattened_vercel_layout(
    tmp_path: Path,
) -> None:
    function_root = tmp_path / "var" / "task"
    module_file = function_root / "app" / "services" / "analytics_service.py"
    module_file.parent.mkdir(parents=True)
    module_file.touch()
    _copy_required_artifacts(function_root / "artifacts")

    assert runtime_backend_root_candidates(module_file) == (
        function_root / "backend",
        function_root,
    )
    assert resolve_runtime_backend_root(module_file) == function_root
    assert {
        artifact.name for artifact in (function_root / "artifacts").iterdir()
    } == set(REQUIRED_ARTIFACTS)


def test_vercel_config_includes_artifacts_for_fastapi_entrypoint() -> None:
    config = json.loads((REPOSITORY_ROOT / "vercel.json").read_text(encoding="utf-8"))
    entrypoint = tomllib.loads(
        (REPOSITORY_ROOT / "pyproject.toml").read_text(encoding="utf-8")
    )["tool"]["vercel"]["entrypoint"]
    entrypoint_path = entrypoint.split(":", maxsplit=1)[0].replace(".", "/") + ".py"
    function_pattern = "**/main.py"

    assert function_pattern in config["functions"]
    assert fnmatch.fnmatchcase(entrypoint_path, function_pattern)
    include_files = config["functions"][function_pattern]["includeFiles"]
    assert include_files == "backend/artifacts/**"
    for artifact_name in REQUIRED_ARTIFACTS:
        relative_path = f"backend/artifacts/{artifact_name}"
        assert fnmatch.fnmatchcase(relative_path, include_files)
        assert (REPOSITORY_ROOT / relative_path).is_file()
