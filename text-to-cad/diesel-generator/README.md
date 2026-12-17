# 잠수함용 디젤 발전기 세트

V16 · 4행정 · 터보차저 · 직접분사 디젤 엔진 + 직결 발전기 1기.
개념 설계 시연용으로, 실제 제작 도면이 아니라 형상·구성·배치를 보여주는 모델입니다.

| 항목 | 값 |
| --- | --- |
| 형식 | V16, 4행정, 터보차저, 직접분사 |
| 보어 × 스트로크 | 200 × 260 mm |
| 뱅크각 | 60° |
| 정격 출력 | 1,200 kW @ 1,500 rpm |
| 전체 치수 | 4,800 × 1,900 × 2,600 mm (L×W×H) |
| 모델 부품 수 | 약 560개 솔리드 (체결구 생략) |

좌표계: +Z 상방, Z = 0이 크랭크축 중심, +X는 발전기 쪽. 단위 mm.

![아이소메트릭](views/dg_01_isometric.png)

| 뷰 | 이미지 |
| --- | --- |
| 측면 입면도 | `views/dg_02_side_elevation.png` |
| 정면 입면도 | `views/dg_03_front_elevation.png` |
| 평면도 | `views/dg_04_top_plan.png` |
| 1번 실린더 컷어웨이 | `views/dg_06_cutaway.png`, `views/dg_07_cutaway_section.png` |
| 분해도 | `views/dg_08_exploded.png` |

부품 목록과 각 부품의 역할은 [`views/dg_parts_list.md`](views/dg_parts_list.md)에 정리되어 있습니다.

## 빌드

[uv](https://docs.astral.sh/uv/)와 cadgen이 필요합니다. 이 폴더(`diesel-generator/`)에서 실행합니다.

```bash
cd diesel-generator

# 전체 세트 (엔진·보조계통·발전기·마운팅)
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/dg_set.py

# 개별 모델
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/dg_engine.py
```

## 모델 구성

| 스크립트 | 산출물 | 내용 |
| --- | --- | --- |
| `src/lib/dg.py` | — | 치수, 뱅크 좌표 변환, 색상표 |
| `src/dg_engine.py` | `STEP/dg_engine.step` | 실린더 블록, 크랭크케이스, 오일 팬, 헤드, 크랭크축, 커넥팅 로드, 피스톤, 밸브 트레인, 플라이휠·커플링 |
| `src/dg_aux.py` | `STEP/dg_aux.step` | 터보차저, 인터쿨러, 연료·윤활·냉각·배기·흡기 계통 |
| `src/dg_generator.py` | `STEP/dg_generator.step` | 발전기 프레임, 엔드 실드, 단자함, 공랭 쿨러, 베드 |
| `src/dg_mounting.py` | `STEP/dg_mounting.step` | 방진 마운트 8개, 수밀 관통 배기 플랜지 |
| `src/dg_mounting.py` | `STEP/dg_staging.step` | 기관실 정비 발판과 난간 (함내 설비) |
| `src/dg_enclosure.py` | `STEP/dg_enclosure.step`, `STEP/dg_enclosure_closed.step` | 소음 차폐 인클로저 프레임 / 패널 장착형 (별도·후순위) |
| `src/dg_set.py` | `STEP/dg_set.step`, `STEP/dg_installed.step` | 전체 어셈블리 / 발판 포함 설치 상태 |
| `src/dg_cutaway.py` | `STEP/dg_cutaway.step` | 1번 실린더 축방향 단면 컷어웨이 |
| `src/dg_exploded.py` | `STEP/dg_exploded.step` | 계통별 분해도 |

## 재질 표현

주철 블록·크랭크케이스(회색), 단조강 크랭크축·커넥팅 로드(밝은 강색), 알루미늄 피스톤·밸브
커버, 스테인리스 배기관(열변색 갈색), 단열재(베이지), 고무 마운트(흑색), 동관 연료
라인(구리색), 해수 배관(청색), 담수 냉각(적색), 윤활(황색), 분사계(녹색).

## 한계

- 체결구(볼트·너트·와셔)는 사양대로 생략했습니다.
- 형상은 개념 시연 수준으로 단순화했으며, 실제 제작 도면이 아닙니다.
- 인클로저는 후순위 별도 모델이며 어셈블리에 포함되지 않습니다.
- 부품별 라벨(리더 라인)은 아직 넣지 않았습니다.
