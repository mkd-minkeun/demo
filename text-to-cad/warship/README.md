# 프리깃급 전투지원함

전장 132 m, 폭 16.2 m, 설계 흘수 4.8 m의 함정 개념 모델입니다. 선체·상부구조·갑판 장비·
추진 계통·격벽과 구획을 포함합니다.

| 항목 | 값 |
| --- | --- |
| 전장 | 132,000 mm |
| 폭 | 16,200 mm |
| 설계 흘수 | 4,800 mm |
| 중앙부 갑판고 | 설계 흘수선 위 6,700 mm |

좌표계: +Z 상방, Z = 0이 설계 흘수선, +X 전방(함수). 단위 mm.

![아이소메트릭](views/01_isometric.png)

| 뷰 | 이미지 |
| --- | --- |
| 측면 입면도 | `views/02_side_elevation.png` |
| 정면 입면도 | `views/03_front_elevation.png` |
| 평면도 | `views/04_top_deck_plan.png` |
| 반대편 아이소메트릭 | `views/05_isometric_opposite.png` |
| 분해도 | `views/06_exploded.png` |
| 컷어웨이 | `views/07_cutaway.png`, `views/08_cutaway_side.png` |
| 라벨 뷰 | `views/09_labelled_isometric.png`, `views/10_labelled_side.png` |

## 빌드

[uv](https://docs.astral.sh/uv/)와 cadgen이 필요합니다. 이 폴더(`warship/`)에서 실행합니다.

```bash
cd warship

# 전체 어셈블리
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/warship.py

# 개별 모델
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/hull.py
```

## 모델 구성

| 스크립트 | 산출물 | 내용 |
| --- | --- | --- |
| `src/hull.py` | `STEP/hull.step` | 선체 외판, 갑판, 흘수선·부트톱 밴드, 평판 용골, 빌지 킬 |
| `src/superstructure.py` | `STEP/superstructure.step` | 갑판실, 파노라마 함교, 윙, 통합 마스트, 연돌, 격납고 |
| `src/deck_equipment.py` | `STEP/deck_equipment.step` | 함포 포탑, VLS, 보트·대빗, 양묘 장비, 비행갑판, 부속품 |
| `src/propulsion.py` | `STEP/propulsion.step` | 축, 프로펠러, 타, 기관, 기관실 배관 |
| `src/compartments.py` | `STEP/compartments.step` | 수밀 격벽, 프레임, 내부 갑판, 7개 구획 |
| `src/warship.py` | `STEP/warship.step` | 전체 어셈블리 (루트) |
| `src/cutaway.py` | `STEP/cutaway.step` | 우현 절반 제거, 내부 노출 |
| `src/exploded.py` | `STEP/exploded.step` | 계통별 축방향 분리 |
| `src/_diag.py` | — | 선체 로프트 진단 스크립트 (모델 아님) |

## 공용 코드

- `src/lib/params.py` — 주요 치수와 색상표
- `src/lib/shapes.py` — 선형 곡선, 정거장 로프트, 갑판판, 외판 밴드
- `src/lib/parts.py` — 재사용 부품 (박스, 튜브, 난간, 사다리, 계단, 볼라드,
  해치, 통풍구, 레이돔). `diesel-generator/`에도 같은 파일이 복사되어 있습니다.

## 한계

- 선체는 단일 로프트 솔리드로, 속이 비어 있지 않아 외판 두께가 모델링되어 있지 않습니다.
- `viewLabels`는 뷰 이름만 그리므로 부품별 라벨은 그려지지 않습니다.
- 구획은 선체에 맞춰 잘라낸 단순 박스 볼륨이며, 상세 의장 모델이 아닙니다.
