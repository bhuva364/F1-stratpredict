import shutil
import subprocess
import sys
from pathlib import Path


REPOSITORY_ROOT = Path(__file__).resolve().parents[2]
REQUIRED_ARTIFACTS = (
    "f1_stratpredict_model.joblib",
    "feature_importance.csv",
    "model_metrics.json",
    "strategy_comparison.csv",
    "tyre_age_curves.csv",
)


def test_root_optimizer_import_reexports_packaged_implementation() -> None:
    subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "import strategy_optimizer as legacy; "
                "from backend.app import strategy_optimizer as packaged; "
                "assert legacy.optimize_strategies is packaged.optimize_strategies; "
                "assert legacy.get_best_strategy is packaged.get_best_strategy; "
                "assert legacy._generate_allocations is packaged._generate_allocations"
            ),
        ],
        cwd=REPOSITORY_ROOT,
        check=True,
        capture_output=True,
        text=True,
    )


def test_strategy_optimizer_imports_from_flattened_vercel_package(
    tmp_path: Path,
) -> None:
    function_root = tmp_path / "var" / "task"
    shutil.copytree(
        REPOSITORY_ROOT / "backend" / "app",
        function_root / "app",
        ignore=shutil.ignore_patterns("__pycache__"),
    )
    artifact_directory = function_root / "artifacts"
    artifact_directory.mkdir(parents=True)
    for artifact_name in REQUIRED_ARTIFACTS:
        shutil.copy2(
            REPOSITORY_ROOT / "backend" / "artifacts" / artifact_name,
            artifact_directory / artifact_name,
        )

    subprocess.run(
        [
            sys.executable,
            "-c",
            (
                "from pathlib import Path; "
                "from app.services.strategy_service import optimize_strategy, strategy_optimizer; "
                "root = Path.cwd(); "
                "assert Path(strategy_optimizer.__file__).resolve() == "
                "(root / 'app' / 'strategy_optimizer.py').resolve(); "
                "assert not (root / 'strategy_optimizer.py').exists(); "
                "assert all((root / 'artifacts' / name).is_file() for name in "
                f"{REQUIRED_ARTIFACTS!r}); "
                "assert optimize_strategy(0.03)['best_strategy']['fuel_sensitivity'] == 0.03"
            ),
        ],
        cwd=function_root,
        check=True,
        capture_output=True,
        text=True,
    )
