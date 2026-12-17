# Text-to-CAD 데모 — 잠수함 디젤 발전기 세트 / 프리깃 함정

자연어 프롬프트로 생성한 개념 설계용 CAD 모델 모음입니다. 모든 모델은
[build123d](https://build123d.readthedocs.io/) 기반 Python 스크립트로 파라메트릭하게
정의되어 있고, STEP 파일로 내보내집니다.

이 폴더(`text-to-cad/`)가 CAD 데모의 루트입니다. 아래 경로는 모두 `text-to-cad/` 기준입니다.

## 이 저장소의 두 가지 주제

### 1. 잠수함용 디젤 발전기 세트 (주제)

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

### 2. 프리깃급 전투지원함 (함정 모델)

전장 132 m, 폭 16.2 m, 설계 흘수 4.8 m의 함정 개념 모델. 선체·상부구조·갑판 장비·
추진 계통·격벽과 구획을 포함합니다. `views/01_*.png` ~ `views/10_*.png` 참고.

## 디렉터리 구조

```
text-to-cad/
src/          모델 소스 (Python, build123d)
  lib/        공용 치수·형상·부품 라이브러리
  dg_*.py     디젤 발전기 세트 모델
  hull.py 등  함정 모델
STEP/         생성된 STEP 파일 (어셈블리 + 부품별)
views/        렌더 이미지와 부품 목록
```

## 빌드

[uv](https://docs.astral.sh/uv/)와 cadgen이 필요합니다. `text-to-cad/` 폴더에서 실행합니다.

```bash
cd text-to-cad

# 디젤 발전기 세트 전체 (엔진·보조계통·발전기·마운팅)
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/dg_set.py

# 개별 모델
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/dg_engine.py
```

함정 모델은 `python src/warship.py`로 빌드합니다.

## 모델 구성

디젤 발전기 세트는 다음 스크립트로 나뉩니다.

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
