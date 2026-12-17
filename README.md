# MKD Demo

시연용 데모 모음입니다. 데모 주제마다 하위 폴더를 하나 두고, 그 안에 소스와 결과물을 함께 둡니다.

## 데모 목록

| 폴더 | 주제 | 내용 |
| --- | --- | --- |
| [`text-to-cad/`](text-to-cad/) | Text-to-CAD | 자연어 프롬프트로 만든 개념 설계 CAD 모델 (build123d → STEP) |

### text-to-cad/ — Text-to-CAD

| 모델 | 폴더 | 설명 | 대표 이미지 |
| --- | --- | --- | --- |
| 잠수함용 디젤 발전기 세트 | [`text-to-cad/diesel-generator/`](text-to-cad/diesel-generator/) | V16 터보 디젤 + 직결 발전기, 4,800 × 1,900 × 2,600 mm | `text-to-cad/diesel-generator/views/dg_01_isometric.png` |
| 선박용 LNG 연료탱크 | [`text-to-cad/lng-fuel-tank/`](text-to-cad/lng-fuel-tank/) | IMO Type C 수평 원통형 LNG 연료탱크, R 1,400 mm, 내부 용적 약 32.8 m³ | `text-to-cad/lng-fuel-tank/views/01_isometric.png` |
| 프리깃급 전투지원함 | [`text-to-cad/warship/`](text-to-cad/warship/) | 전장 132 m 함정 개념 모델, 선체·상부구조·갑판 장비·추진·구획 | `text-to-cad/warship/views/01_isometric.png` |

자세한 제원, 부품 목록, 빌드 방법은 [`text-to-cad/README.md`](text-to-cad/README.md)를 보세요.

## 폴더 구조

```
text-to-cad/              Text-to-CAD 데모
  diesel-generator/       잠수함용 디젤 발전기 세트
    src/ STEP/ views/
  lng-fuel-tank/          선박용 LNG 연료탱크
    src/ STEP/ STL/ views/
  warship/                프리깃급 전투지원함
    src/ STEP/ views/
```

새 데모는 주제별 폴더(예: `coding/`)를 만들어 추가하고, 위 데모 목록에 한 줄 적습니다.
