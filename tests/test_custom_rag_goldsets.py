import json
import os
from pathlib import Path

import pandas as pd
import pytest

ROOT = Path(__file__).resolve().parents[1]


def _require_data(path: Path) -> Path:
    # 공개 저장소라 Data/ 대부분은 올리지 않는다(추적 파일은 recommendation_criteria.json뿐). CI에서만 건너뛰고, 로컬에서 없으면 실수이므로 실패시킨다
    if path.exists():
        return path
    if os.environ.get("CI", "").lower() in ("1", "true"):
        pytest.skip(
            f"CI에는 {path.name}이(가) 없음 (Data/ 대부분은 공개 저장소에서 제외)"
        )
    pytest.fail(f"{path} 가 없습니다. 로컬에는 Data/가 있어야 합니다")


def test_require_data_skips_missing_file_in_ci(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CI", "true")
    with pytest.raises(pytest.skip.Exception, match="CI"):
        _require_data(tmp_path / "none.json")


def test_require_data_fails_missing_file_locally(tmp_path, monkeypatch) -> None:
    monkeypatch.delenv("CI", raising=False)
    with pytest.raises(pytest.fail.Exception, match="none.json"):
        _require_data(tmp_path / "none.json")


def test_require_data_returns_existing_file(tmp_path, monkeypatch) -> None:
    monkeypatch.setenv("CI", "true")
    path = tmp_path / "data.json"
    path.write_text("[]", encoding="utf-8")
    assert _require_data(path) == path


def test_menu_gold_expected_ids_exist_in_menu_data() -> None:
    menu_items = json.loads(
        _require_data(ROOT / "Data/bbq_menu.json").read_text(encoding="utf-8")
    )
    known_names = {item["메뉴명"] for item in menu_items}
    cases = json.loads(
        (ROOT / "eval/menu_retrieval_gold.json").read_text(encoding="utf-8")
    )

    missing = {
        expected_id
        for case in cases
        for expected_id in case["expected_ids"]
        if expected_id not in known_names
    }

    assert missing == set()


def test_cs_gold_expected_ids_exist_in_cs_data() -> None:
    cs_df = pd.read_excel(_require_data(ROOT / "Data/BBQ_CS.xlsx"))
    known_categories = set(cs_df["CS 구분"].dropna().astype(str))
    cases = json.loads(
        (ROOT / "eval/cs_retrieval_gold.json").read_text(encoding="utf-8")
    )

    missing = {
        expected_id
        for case in cases
        for expected_id in case["expected_ids"]
        if expected_id not in known_categories
    }

    assert missing == set()
