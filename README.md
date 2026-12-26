# prime-ends-apfree-permutation
---
시작과 끝이 **소수**이며, 인접 원소가 **연속 정수 금지**($\vert\Delta\vert \neq 1$), 인접 3항이 **등차수열 금지**($a[i] + a[i+2] \neq 2 \cdot a[i+1]$)인 `1..n` 순열을 **랜덤+백트래킹**으로 생성합니다. 재현성(시드), 제약 강도(옵션), 검증 유틸을 제공합니다.

## 특징
---
- **끝점 소수 강제**: 첫 항·마지막 항은 [1..n] 구간의 서로 다른 소수.
- **로컬 패턴 회피**:  
    - 인접 연속정수 금지: `abs(a[i+1]-a[i]) != 1`  
    - 인접 3항 등차 금지: `a[i] + a[i+2] != 2*a[i+1]`
- **랜덤 + 백트래킹**: 간단한 휴리스틱(“멀리 떨어진 수” 우선)으로 탐색 성능 개선.
- **검증기 포함**: 생성된 순열이 제약을 만족하는지 즉시 점검.
- **옵션화**: 제약을 느슨/강하게 조정 가능. 시드로 결과 재현.

## 수학적 제약(정의)
---
- 입력 집합: `{1, 2, ..., n}`의 순열 `a`.
- 끝점 소수: `is_prime(a[0]) = True` AND `is_prime(a[-1]) = True`, `a[0] != a[-1]`.
- 인접 연속정수 금지: `∀i, |a[i+1] - a[i]| ≠ 1`.
- 인접 3항 등차(AP3) 금지: `∀i, a[i] + a[i+2] ≠ 2·a[i+1]`.

> 주의: “모든 길이의 등차 부분수열”을 전면 금지하면 탐색 난도가 급상승합니다. 본 프로젝트는 **인접 3항(AP3)** 수준으로 현실적 난이도를 채택합니다.

## 요구 사항
---
- Python **3.9+**
- 표준 라이브러리만 사용(추가 의존성 없음).  
- Windows / macOS / Linux 지원.

## 설치
---
```bash
# 1) 저장소 클론
git clone https://github.com/<your-account>/prime-ends-apfree-permutation.git
cd prime-ends-apfree-permutation

# 2) (선택) 가상환경
python -m venv .venv && . .venv/Scripts/activate  # Windows
# . .venv/bin/activate                             # macOS/Linux

# 3) 바로 사용 (로컬 모듈 import)
python -c "import generator"  # 파일명이 generator.py라고 가정
```

## 빠른 시작
---
```python
# example.py
from generator import make_sequence, validate_sequence

if __name__ == "__main__":
    n = 50
    seq = make_sequence(n=n, seed=20250823)
    print(seq)

    ok = validate_sequence(seq)
    print("valid:", ok)
```

```bash
python example.py
```

## API
---
### `make_sequence(n, seed=None, forbid_adj_consecutive=True, forbid_local_AP=True, max_restarts=2000)`
- **설명**: 제약을 만족하는 `1..n` 순열을 생성.
- **파라미터**
  - `n (int)`: 순열 크기(권장: n≥3).
  - `seed (int|None)`: 랜덤 시드(재현성).
  - `forbid_adj_consecutive (bool)`: 인접 연속정수 금지 여부.
  - `forbid_local_AP (bool)`: 인접 3항 등차(AP3) 금지 여부.
  - `max_restarts (int)`: 시작·끝 소수쌍 재시도 한도.
- **반환**: `list[int]` — 생성된 순열.
- **예외**
  - `[1..n]` 구간에 소수가 2개 미만이면 `ValueError`.
  - 주어진 제약으로 탐색 실패 시 `RuntimeError` (제약 완화·n 증가 권장).

### `validate_sequence(seq, forbid_adj_consecutive=True, forbid_local_AP=True)`
- **설명**: 주어진 순열이 제약을 만족하는지 검사.
- **반환**: `bool`.

### 보조 함수
- `primes_upto(n) -> list[int]`: [1..n] 구간 소수 리스트.
- `is_prime(x) -> bool`: 단일 정수 소수 판정.

## 사용 패턴
---
- **기본 사용**
```python
seq = make_sequence(n=60, seed=42)
assert validate_sequence(seq)
```

- **성공률 ↑ / 속도 ↑ 를 위해 제약 완화**
```python
seq = make_sequence(
    n=80,
    seed=7,
    forbid_adj_consecutive=False,   # 연속정수 허용
    forbid_local_AP=True            # AP3만 금지
)
```

- **제약 강화(도전적)**
```python
seq = make_sequence(
    n=50,
    forbid_adj_consecutive=True,
    forbid_local_AP=True            # 기본값 그대로
)
```

## 내부 알고리즘(개요)
---
```mermaid
flowchart TD
  A["입력 n, 제약"] --> B["소수 집합 P 계산"]
  B --> C{P에 소수 ≥ 2?}
  C -- No --> X["에러 반환"]
  C -- Yes --> D["시작/끝 소수쌍 (s,e) 무작위 시도"]
  D --> E["path=[s], used={s}, e는 예약"]
  E --> F{"len(path)=n-1?"}
  F -- Yes --> G{e를 마지막에 붙여 OK?}
  G -- Yes --> H["완성 반환"]
  G -- No --> I["백트래킹"]
  F -- No --> I["후보 x: 먼 값 우선 + 무작위"]
  I -->|성공| H
  I -->|실패| D
```

## 성능 팁
---
- `n`이 커질수록, 그리고 제약이 강할수록 탐색 난도가 커집니다.
- 실패 시:
  1) `n`을 증가,
  2) `forbid_adj_consecutive=False` 또는 `forbid_local_AP=False`로 완화,
  3) 다른 `seed` 사용,
  4) `max_restarts` 상향.

## 한계 & 주의
---
- 본 제약은 **로컬 패턴(AP3)**만 금지합니다. 전역 등차 패턴 완전 차단을 원하면 추가 제약이 필요하며 탐색 난도가 급증합니다.
- 특정 `n`과 제약 조합에서는 해가 없거나 매우 드뭅니다(탐색 실패 가능).

## 테스트(간단 검증)
---
```python
from generator import make_sequence, validate_sequence

for n in [20, 30, 40]:
    seq = make_sequence(n=n, seed=123)
    assert validate_sequence(seq), f"invalid at n={n}"
print("all good!")
```

## 확장 아이디어
---
- **인접 차이값 중복 금지**(Golomb-like): `abs(a[i+1]-a[i])`가 모두 서로 다르게.  
- **그래프 모델링**: 노드=숫자, 간선=허용 이동 → 경로 찾기로 변환.
- **메타휴리스틱**: Simulated Annealing / Tabu Search와의 결합.
- **병렬 탐색**: 여러 시드를 병렬로 시도.

## 디렉토리 구조(예시)
---
```text
.
├─ generator.py      # make_sequence, validate_sequence 등 핵심 로직
├─ interactive.py    # 빠른 실행 예시
├─ README.md
└─ LICENSE
```

## 라이선스
---
- 기본 제안: **MPL-2.0**  
  - 파일 단위 수정 공개 의무, 상호운용성 및 실용성의 균형.  
  (원하면 MIT/GPL-3.0 등으로 교체 가능)

## 기여
---
- [Issue](https://github.com/imsang27/Prime-Ends-Apfree-Permutation/issues)/[PR](https://github.com/imsang27/Prime-Ends-Apfree-Permutation/pulls) 환영합니다.
- 버그 리포트 시: 재현 코드, `n`, 옵션값, `seed`를 포함해 주세요.

## 변경 이력
---
- **v0.1.0**: 초기 릴리스 — 생성기, 검증기, 간단 예제 제공.
- **v0.1.1**: mermaid 다이어그램 버그 픽스 및 기여 섹션에 이슈/PR 하이퍼링크 추가.
- **v0.1.2**: 거리가 같은 후보를 섞는 단계가 실제로는 적용되지 않던 버그 수정. 같은 `seed`라도 v0.1.1까지와 다른 순열이 나올 수 있습니다.
