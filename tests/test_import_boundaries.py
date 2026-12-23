import ast
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[1]

# 한계: 상대 import와 importlib 같은 동적 import는 검사하지 못한다
# 폴더별로 import하면 안 되는 상위 계층. 의존 방향은 api → graph → tools → ordering·retrieval → vectorstore(경로) 이다
FORBIDDEN = {
    "graph": {"api"},
    "tools": {"api", "graph"},
    "ordering": {"api", "graph", "tools", "retrieval", "browser"},
    "retrieval": {"api", "graph", "tools", "ordering"},
    "vectorstore": {"api", "graph", "tools", "ordering", "retrieval"},
}


def _imported_packages(path: Path) -> set[str]:
    packages: set[str] = set()
    for node in ast.walk(ast.parse(path.read_text(encoding="utf-8"))):
        if isinstance(node, ast.Import):
            packages |= {alias.name.split(".")[0] for alias in node.names}
        elif isinstance(node, ast.ImportFrom) and node.module and not node.level:
            packages.add(node.module.split(".")[0])
    return packages


@pytest.mark.parametrize("folder", sorted(FORBIDDEN))
def test_folder_does_not_import_upper_layer(folder: str) -> None:
    files = list((ROOT / folder).rglob("*.py"))
    assert files, f"{folder}/ 에 검사할 파일이 없습니다"
    violations = {
        str(path.relative_to(ROOT)): sorted(bad)
        for path in files
        if (bad := _imported_packages(path) & FORBIDDEN[folder])
    }
    assert violations == {}
