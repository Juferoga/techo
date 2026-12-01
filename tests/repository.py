import os
import re
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
CONTRACTS = ROOT / "contratos"
NOTICE = "Proyecto académico, no es un canal oficial de la Universidad Distrital"
SIBLING_REPO_FOLDERS = frozenset({"apps", "services", "integrations", "functions", "data", "infra", "libs", "tools",
                                  "ci"})
PENDING_REPOS = frozenset()
LOCAL_ROOT_ENTRIES = frozenset({".ud-manual-marca"})
LOCAL_NAMES = frozenset({".git", "__pycache__", ".DS_Store", ".idea", ".vscode"})


def read(relative: str) -> str:
    return (ROOT / relative).read_text(encoding="utf-8")


def _is_local(name: str, relative: str) -> bool:
    if name in LOCAL_NAMES or name.startswith("._") or name.endswith(".pyc"):
        return True
    if name == ".env" or (name.startswith(".env.") and name != ".env.example"):
        return True
    return relative in LOCAL_ROOT_ENTRIES or relative in SIBLING_REPO_FOLDERS


def authored_files() -> list[Path]:
    found = []
    for folder, subfolders, files in os.walk(ROOT):
        base = Path(folder)
        subfolders[:] = [name for name in subfolders
                         if not _is_local(name, (base / name).relative_to(ROOT).as_posix())]
        found += [base / name for name in files
                  if not _is_local(name, (base / name).relative_to(ROOT).as_posix())]
    return sorted(found)


def relative_name(path: Path) -> str:
    return path.relative_to(ROOT).as_posix()


def table_rows(text: str) -> list[list[str]]:
    rows = []
    for line in text.splitlines():
        if not line.startswith("|"):
            continue
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if not set("".join(cells)) <= {"-", ":", " "}:
            rows.append(cells)
    return rows


def contract_repos() -> dict[str, dict]:
    repos = {}
    for cells in table_rows((CONTRACTS / "repos.md").read_text(encoding="utf-8")):
        if len(cells) == 5 and re.fullmatch(r"techo(-[a-z]+)*", cells[0]):
            name, path, category, service, group = (cell.strip("`") for cell in cells)
            repos[name] = {"path": path, "category": category, "service": service, "profile": group}
    return repos


def contract_ports() -> dict[str, list[int]]:
    ports = {}
    for cells in table_rows((CONTRACTS / "puertos.md").read_text(encoding="utf-8")):
        if len(cells) == 3 and re.fullmatch(r"`[a-z0-9-]+`", cells[0]):
            ports[cells[0].strip("`")] = [int(number) for number in re.findall(r"\d+", cells[1])]
    return ports


def contract(name: str) -> str:
    return (CONTRACTS / name).read_text(encoding="utf-8")


def contract_headers() -> set[str]:
    section = contract("api.md").split("## Cabeceras", 1)[1].split("## ", 1)[0]
    return {name for cells in table_rows(section)[1:] for name in re.findall(r"`([^`]+)`", cells[0])}


def sections_of(text: str) -> dict:
    pieces = re.split(r"^## +(.+)$", text, flags=re.M)
    return {title.strip(): body.strip() for title, body in zip(pieces[1::2], pieces[2::2])}


def pattern_locations() -> list[list[str]]:
    section = sections_of(read("PATRONES.md"))["Dónde está cada uno"]
    return table_rows(section)[1:]


def decision_files() -> list[Path]:
    return sorted((ROOT / "arquitectura" / "adr").glob("[0-9][0-9][0-9][0-9]-*.md"))
