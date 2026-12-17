from pathlib import Path


def runtime_project_root_candidates(module_file: str | Path) -> tuple[Path, ...]:
    module_path = Path(module_file).resolve()
    candidates = []

    for candidate in module_path.parents:
        if candidate.name == "backend" and (candidate / "app").is_dir():
            candidates.append(candidate.parent)

    candidates.append(module_path.parents[2])
    return tuple(dict.fromkeys(candidates))


def resolve_runtime_roots(module_file: str | Path) -> tuple[Path, Path]:
    candidates = runtime_project_root_candidates(module_file)
    project_root = next(
        (
            candidate
            for candidate in candidates
            if (candidate / "strategy_optimizer.py").is_file()
        ),
        candidates[0],
    )
    return project_root, project_root / "backend"
