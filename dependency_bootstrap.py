import importlib.metadata as metadata
import re
import subprocess
import sys
from pathlib import Path


def _normalize_package_name(name: str) -> str:
    return name.strip().lower().replace("_", "-")


def _iter_requirement_names(requirements_path: Path) -> list[str]:
    names: list[str] = []
    for raw_line in requirements_path.read_text(encoding="utf-8").splitlines():
        line = raw_line.strip()
        if not line or line.startswith("#"):
            continue
        if line.startswith(("-r", "--requirement", "-e", "--editable")):
            continue

        line = line.split("#", 1)[0].strip()
        package_name = re.split(r"[<>=!~\[\s;]", line, maxsplit=1)[0].strip()
        if package_name:
            names.append(_normalize_package_name(package_name))
    return names


def _is_installed(package_name: str) -> bool:
    try:
        metadata.version(package_name)
        return True
    except metadata.PackageNotFoundError:
        try:
            metadata.version(package_name.replace("-", "_"))
            return True
        except metadata.PackageNotFoundError:
            return False


def ensure_requirements_installed(requirements_file: str | Path = "requirements.txt") -> None:
    requirements_path = Path(requirements_file)
    if not requirements_path.exists():
        raise FileNotFoundError(f"Requirements file not found: {requirements_path}")

    missing_packages = [
        pkg for pkg in _iter_requirement_names(requirements_path) if not _is_installed(pkg)
    ]

    if missing_packages:
        print(f"Installing missing packages: {', '.join(missing_packages)}")
        subprocess.check_call(
            [sys.executable, "-m", "pip", "install", "-r", str(requirements_path)]
        )
