import pytest

import config
import main


# 테스트용 설정입니다. config.py의 원본 설정을 바꾸지 않습니다.
소비기록_설정 = config.DOMAINS["소비기록"].copy()
가계부_설정 = config.DOMAINS["가계부"].copy()


def 소비기록_행(금액):
    """테스트에 사용할 소비기록 한 행을 만든다."""
    return {"날짜": "2026-03-14", "분류": "여가", "금액": 금액}


def test_일반_금액을_분석에_포함():
    남김, 버림 = main.정제([소비기록_행("10000")], 소비기록_설정)

    assert 남김 == [("2026-03-14", "여가", 10000)]
    assert sum(버림.values()) == 0


def test_음수_금액을_환불로_포함():
    남김, 버림 = main.정제([소비기록_행("-73171")], 소비기록_설정)

    assert 남김 == [("2026-03-14", "여가", -73171)]
    assert sum(버림.values()) == 0


@pytest.mark.parametrize("금액", ["-500000", "500000"])
def test_소비기록_경계값을_포함(금액):
    남김, 버림 = main.정제([소비기록_행(금액)], 소비기록_설정)

    assert len(남김) == 1
    assert 남김[0][2] == int(금액)
    assert 버림["범위 밖"] == 0


@pytest.mark.parametrize("금액", ["-500001", "500001"])
def test_소비기록_범위_밖을_제외(금액):
    남김, 버림 = main.정제([소비기록_행(금액)], 소비기록_설정)

    assert 남김 == []
    assert 버림["범위 밖"] == 1


def test_빈_금액을_제외():
    남김, 버림 = main.정제([소비기록_행("")], 소비기록_설정)

    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


def test_숫자가_아닌_금액을_제외():
    남김, 버림 = main.정제([소비기록_행("abc")], 소비기록_설정)

    assert 남김 == []
    assert 버림["숫자가 아님"] == 1


def test_가계부에서는_음수를_제외():
    행 = {"날짜": "2026-03-14", "항목": "식비", "금액": "-1000"}

    남김, 버림 = main.정제([행], 가계부_설정)

    assert 남김 == []
    assert 버림["범위 밖"] == 1


def test_없는_파일은_오류를_알림(tmp_path):
    없는_파일 = tmp_path / "없는파일.csv"

    with pytest.raises(FileNotFoundError):
        main.읽기(없는_파일)