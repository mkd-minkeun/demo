# Text-to-CAD 데모

자연어 프롬프트로 생성한 개념 설계용 CAD 모델 모음입니다. 모든 모델은
[build123d](https://build123d.readthedocs.io/) 기반 Python 스크립트로 파라메트릭하게
정의되어 있고, STEP 파일로 내보내집니다.

모델마다 하위 폴더가 하나씩 있고, 각 폴더에 소스(`src/`), STEP(`STEP/`), 렌더(`views/`)가
함께 들어 있습니다.

## 모델 목록

| 폴더 | 모델 | 대표 이미지 |
| --- | --- | --- |
| [`diesel-generator/`](diesel-generator/) | 잠수함용 디젤 발전기 세트 — V16 터보 디젤 + 직결 발전기, 4,800 × 1,900 × 2,600 mm | `diesel-generator/views/dg_01_isometric.png` |
| [`lng-fuel-tank/`](lng-fuel-tank/) | 선박용 LNG 연료탱크 — IMO Type C 수평 원통형, R 1,400 mm, 내부 용적 약 32.8 m³ | `lng-fuel-tank/views/01_isometric.png` |
| [`warship/`](warship/) | 프리깃급 전투지원함 — 전장 132 m 함정 개념 모델 | `warship/views/01_isometric.png` |

## 폴더 구조

```
text-to-cad/
  diesel-generator/
    README.md
    src/          모델 소스 (Python, build123d)
      lib/        치수·형상·부품 라이브러리
    STEP/         생성된 STEP 파일 (어셈블리 + 부품별)
    views/        렌더 이미지와 부품 목록
  lng-fuel-tank/
    README.md
    src/
      lib/
    STEP/
    STL/
    views/
  warship/
    README.md
    src/
      lib/
    STEP/
    views/
```

각 모델 폴더는 자기 완결적입니다. 두 모델이 함께 쓰는 부품 라이브러리
`src/lib/parts.py`만 양쪽에 같은 내용으로 복사해 두었습니다.

## 빌드

[uv](https://docs.astral.sh/uv/)와 cadgen이 필요합니다. 모델 폴더에서 실행합니다.

```bash
cd diesel-generator
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/dg_set.py
```

```bash
cd lng-fuel-tank
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/lng_fuel_tank.py
```

```bash
cd warship
uvx --no-config --managed-python --python 3.13 --from cadgen==0.7.21 python src/warship.py
```

제원, 모델 구성, 뷰 목록은 각 모델 폴더의 README에 있습니다.
