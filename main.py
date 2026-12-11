# -*- coding: utf-8 -*-
"""소비기록 CSV 를 읽어 분류별·월별로 묶어 보는 프로그램.

실행
    python main.py 소비기록
    (이름을 생략하면 config.py 의 사용할_도메인 을 쓴다)

출력
    분류별 합계·건수·최댓값, 월별 지출 비교, 전체 평균을 화면에 찍고
    분류별 결과를 결과.csv 로 저장한다. 환불(음수)은 따로 센다.
"""
import csv
import sys
import config


def 읽기(경로):
    """CSV 파일을 읽어 사전 목록으로 돌려준다."""
    행들 = []
    with open(경로, encoding="utf-8") as f:
        for 행 in csv.DictReader(f):
            행들.append(행)
    return 행들


def 정제(행들, 설정):
    """쓸 수 없는 행을 걸러 내고, 지출은 (날짜, 분류, 수치) 목록으로, 환불(음수)은 따로 모은다."""
    남김 = []
    환불 = []
    버림 = {"수치가 비어 있음": 0, "숫자가 아님": 0, "범위 밖": 0}

    for 행 in 행들:
        분류 = 행[설정["분류열"]]
        원값 = 행[설정["수치열"]]

        if 원값 is None or 원값.strip() == "":
            버림["수치가 비어 있음"] += 1
            continue

        try:
            값 = int(원값)
        except ValueError:
            버림["숫자가 아님"] += 1
            continue

        if 값 < 0:
            if 값 < -설정["최댓값"]:
                버림["범위 밖"] += 1
            else:
                환불.append((행[설정["날짜열"]], 분류, 값))
            continue

        if 값 > 설정["최댓값"]:
            버림["범위 밖"] += 1
            continue

        남김.append((행[설정["날짜열"]], 분류, 값))

    return 남김, 버림, 환불


def 묶기(남김):
    """분류별로 [합계, 건수, 최댓값] 을 한 번에 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        if 분류 not in 결과:
            결과[분류] = [0, 0, 값]  # [합계, 건수, 최댓값]
        결과[분류][0] = 결과[분류][0] + 값
        결과[분류][1] = 결과[분류][1] + 1
        if 값 > 결과[분류][2]:
            결과[분류][2] = 값
    return 결과


def 표_찍기(제목, 표, 단위):
    """분류별 숫자 하나를 큰 값부터 줄 세워 찍는다."""
    print()
    print("[%s]" % 제목)
    for 분류 in sorted(표, key=lambda k: -표[k]):
        print("  %-12s %10s %s" % (분류, format(표[분류], ","), 단위))

def 월별_묶기(남김):
    """날짜의 앞 7글자(예: 2026-03)로 묶어 월별 [합계, 건수] 를 구한다."""
    결과 = {}
    for 날짜, 분류, 값 in 남김:
        월 = 날짜[:7]
        if 월 not in 결과:
            결과[월] = [0, 0]
        결과[월][0] = 결과[월][0] + 값
        결과[월][1] = 결과[월][1] + 1
    return 결과


def 월별_비교_찍기(남김, 단위):
    """월별 합계 · 건수를 날짜 순서대로 찍고, 앞 달과 비교한 증감을 붙인다."""
    월별 = 월별_묶기(남김)
    print()
    print("[월별 지출 비교]")
    이전 = None
    for 월 in sorted(월별):
        합계, 건수 = 월별[월]
        if 이전 is None:
            증감 = "-"
        else:
            증감 = "%+d%%" % round((합계 - 이전) / 이전 * 100)
        print("  %-8s %12s %s  %3d 건  %6s" % (월, format(합계, ","), 단위, 건수, 증감))
        이전 = 합계

def 분석하고_출력하기(남김, 설정):
    """분류별 합계 · 건수 · 최댓값과 전체 평균을 화면에 찍는다."""
    단위 = 설정["단위"]
    묶음 = 묶기(남김)
    표_찍기("분류별 합계", {k: v[0] for k, v in 묶음.items()}, 단위)
    표_찍기("분류별 건수", {k: v[1] for k, v in 묶음.items()}, "건")
    표_찍기("분류별 최댓값", {k: v[2] for k, v in 묶음.items()}, 단위)
    월별_비교_찍기(남김, 단위)

    print()
    if len(남김) > 0:
        전체합 = 0
        for 날짜, 분류, 값 in 남김:
            전체합 = 전체합 + 값
        print("전체 평균: %.1f %s" % (전체합 / len(남김), 단위))
    else:
        print("전체 평균: 분석할 행이 없습니다")
        
def 내보내기(묶음, 경로="결과.csv"):
    """분류별 합계 · 건수 · 최댓값을 새 CSV 파일로 저장한다."""
    with open(경로, "w", encoding="utf-8-sig", newline="") as f:
        쓰기 = csv.writer(f)
        쓰기.writerow(["분류", "합계", "건수", "최댓값"])
        for 분류 in sorted(묶음, key=lambda k: -묶음[k][0]):
            합계, 건수, 최대 = 묶음[분류]
            쓰기.writerow([분류, 합계, 건수, 최대])

def main():
    if len(sys.argv) >= 2:
        이름 = sys.argv[1]           # python main.py 소비기록 → "소비기록"
    else:
        이름 = config.사용할_도메인   # 이름을 안 적으면 config.py 값을 쓴다
    if 이름 not in config.DOMAINS:
        print("알 수 없는 데이터 이름: %s" % 이름)
        print("쓸 수 있는 이름: %s" % ", ".join(config.DOMAINS))
        return
    설정 = config.DOMAINS[이름]    
    print("=== %s 분석 ===" % 설정["이름"])

    행들 = 읽기(설정["파일"])
    print("읽은 행 수: %d" % len(행들))

    남김, 버림, 환불 = 정제(행들, 설정)
    print("분석할 행 수: %d" % len(남김))
    print("환불 행 수: %d  (합계 %s %s)" % (
        len(환불), format(sum(값 for 날짜, 분류, 값 in 환불), ","), 설정["단위"]))
    print("버린 행 수: %d  (%s)" % (
        sum(버림.values()),
        " · ".join("%s %d" % (k, v) for k, v in 버림.items())))

    분석하고_출력하기(남김, 설정)
    내보내기(묶기(남김))
    print()
    print("분류별 결과를 결과.csv 로 저장했습니다")


if __name__ == "__main__":
    main()
