from pathlib import Path


def resolve_runtime_roots(module_file: str | Path) -> tuple[Path, Path]:
    module_path = Path(module_file).resolve()

    for candidate in module_path.parents:
        backend_root = candidate / "backend"
        if (candidate / "strategy_optimizer.py").is_file() and backend_root.is_dir():
            return candidate, backend_root
        if candidate.name == "backend" and (candidate / "app").is_dir():
            return candidate.parent, candidate

    for candidate in module_path.parents:
        if (candidate / "app").is_dir() and (candidate / "artifacts").is_dir():
            return candidate.parent, candidate

    project_root = module_path.parents[2]
    return project_root, project_root / "backend"
