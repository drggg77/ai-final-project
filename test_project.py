# -*- coding: utf-8 -*-
"""main.py 의 정제()와 읽기()가 명세대로 동작하는지 지키는 테스트."""
import pytest

import config
from main import 읽기, 정제

설정 = config.DOMAINS["소비기록"]


def 행(금액, 분류="쇼핑"):
    """테스트용 행 하나를 만든다."""
    return {"날짜": "2026-03-02", "분류": 분류, "금액": 금액}


def test_정상_행은_남는다():
    남김, 버림, 환불 = 정제([행("42597")], 설정)
    assert 남김 == [("2026-03-02", "쇼핑", 42597)]
    assert 환불 == []


def test_빈_금액은_버린다():
    남김, 버림, 환불 = 정제([행("")], 설정)
    assert 남김 == []
    assert 버림["수치가 비어 있음"] == 1


@pytest.mark.parametrize("금액, 남는가", [
    ("0", True), ("1", True), ("499999", True), ("500000", True), ("500001", False),
])
def test_경계값_500000은_유효하다(금액, 남는가):
    남김, 버림, 환불 = 정제([행(금액)], 설정)
    assert (len(남김) == 1) == 남는가


def test_환불은_버리지_않고_따로_모은다():
    남김, 버림, 환불 = 정제([행("-73171", "여가"), 행("-500001", "여가")], 설정)
    assert 남김 == []
    assert 환불 == [("2026-03-02", "여가", -73171)]
    assert 버림["범위 밖"] == 1


def test_없는_파일이면_오류가_난다():
    with pytest.raises(FileNotFoundError):
        읽기("data/없는파일.csv")