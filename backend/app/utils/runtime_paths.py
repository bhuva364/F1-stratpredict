from pathlib import Path

REQUIRED_BACKEND_ARTIFACTS = (
    "f1_stratpredict_model.joblib",
    "feature_importance.csv",
    "model_metrics.json",
    "strategy_comparison.csv",
    "tyre_age_curves.csv",
)


def runtime_project_root_candidates(module_file: str | Path) -> tuple[Path, ...]:
    module_path = Path(module_file).resolve()
    candidates = []

    for candidate in module_path.parents:
        if candidate.name == "backend" and (candidate / "app").is_dir():
            candidates.append(candidate.parent)

    candidates.append(module_path.parents[2])
    return tuple(dict.fromkeys(candidates))


def runtime_backend_root_candidates(module_file: str | Path) -> tuple[Path, ...]:
    module_path = Path(module_file).resolve()

    for candidate in module_path.parents:
        if candidate.name == "backend" and (candidate / "app").is_dir():
            return (candidate, candidate.parent)

    function_root = module_path.parents[2]
    return (function_root / "backend", function_root)


def resolve_runtime_roots(module_file: str | Path) -> tuple[Path, Path]:
    project_root_candidates = runtime_project_root_candidates(module_file)
    project_root = next(
        (
            candidate
            for candidate in project_root_candidates
            if (candidate / "strategy_optimizer.py").is_file()
        ),
        project_root_candidates[0],
    )

    backend_root_candidates = runtime_backend_root_candidates(module_file)
    backend_root = next(
        (
            candidate
            for candidate in backend_root_candidates
            if all(
                (candidate / "artifacts" / name).is_file()
                for name in REQUIRED_BACKEND_ARTIFACTS
            )
        ),
        max(
            backend_root_candidates,
            key=lambda candidate: sum(
                (candidate / "artifacts" / name).is_file()
                for name in REQUIRED_BACKEND_ARTIFACTS
            ),
        ),
    )
    return project_root, backend_root
