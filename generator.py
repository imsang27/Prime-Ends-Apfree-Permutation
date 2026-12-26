"""
1..n 순열 생성기
- 시작/끝: 소수
- 인접한 두 수 연속정수 금지 (|Δ| != 1)
- 인접한 세 수 등차수열 금지 (a_i + a_{i+2} != 2*a_{i+1})
- 랜덤 탐색 + 백트래킹
- 옵션으로 제약 완화/강화 가능

사용 예)
seq = make_sequence(n=50, seed=42)
print(seq)
assert validate_sequence(seq)
"""

import random
from math import isqrt

def _primes_upto(n: int):
    if n < 2:
        return []
    sieve = [True]*(n+1)
    sieve[0]=sieve[1]=False
    for p in range(2, isqrt(n)+1):
        if sieve[p]:
            step = p
            start = p*p
            sieve[start:n+1:step] = [False]*(((n - start)//step) + 1)
    return [i for i,v in enumerate(sieve) if v]

def _is_prime(x: int) -> bool:
    if x < 2: return False
    if x % 2 == 0: return x == 2
    r = isqrt(x)
    f = 3
    while f <= r:
        if x % f == 0:
            return False
        f += 2
    return True

def validate_sequence(seq, forbid_adj_consecutive=True, forbid_local_AP=True):
    n = len(seq)
    # 1) 순열인지
    if sorted(seq) != list(range(1, n+1)): return False
    # 2) 끝점 소수
    if not (_is_prime(seq[0]) and _is_prime(seq[-1])): return False
    # 3) 인접 제약
    for i in range(n-1):
        if forbid_adj_consecutive and abs(seq[i+1]-seq[i]) == 1:
            return False
    for i in range(n-2):
        if forbid_local_AP and (seq[i] + seq[i+2] == 2*seq[i+1]):
            return False
    return True

def make_sequence(
    n: int,
    seed: int | None = None,
    forbid_adj_consecutive: bool = True,
    forbid_local_AP: bool = True,
    max_restarts: int = 2000
):
    """
    n: 정수 (n>=3 권장)
    seed: 랜덤 시드 (재현성)
    forbid_adj_consecutive: 인접 연속정수 금지
    forbid_local_AP: 인접 3항 등차 금지
    max_restarts: 시작/끝 소수 선택 재시도 한도
    """
    if seed is not None:
        random.seed(seed)

    if n < 3:
        raise ValueError("n>=3 이어야 시작과 끝을 모두 소수로 만들 가능성이 큽니다.")

    primes = _primes_upto(n)
    if len(primes) == 0:
        raise ValueError("구간 [1..n]에 소수가 없습니다.")
    if len(primes) == 1:
        raise ValueError("시작과 끝을 모두 소수로 하려면 최소 2개의 소수가 필요합니다.")

    # 여러 번 시작/끝(서로 다른 소수) 뽑아보며 시도
    prime_pairs = []
    for s in primes:
        for e in primes:
            if s != e:
                prime_pairs.append((s,e))
    random.shuffle(prime_pairs)

    def _ok_next(path, x):
        """현재 path 뒤에 x를 붙일 수 있는지 검사"""
        if x in used: return False
        # 인접 연속정수 금지
        if forbid_adj_consecutive and path:
            if abs(x - path[-1]) == 1:
                return False
        # 인접 3항 등차 금지
        if forbid_local_AP and len(path) >= 2:
            if path[-2] + x == 2*path[-1]:
                return False
        return True

    for _ in range(min(max_restarts, len(prime_pairs))):
        s, e = prime_pairs.pop() if prime_pairs else (random.choice(primes), random.choice(primes))
        if s == e: 
            continue

        path = [s]
        used = {s}
        # 마지막은 e로 고정하기 위해 당분간 e는 쓰지 않음
        available = set(range(1, n+1)) - used - {e}

        # 휴리스틱: 현재 마지막 값과 '멀리 떨어진 수'부터 시도
        def _candidate_order(last, avail):
            cand = list(avail)
            cand.sort(key=lambda x: -abs(x - last))  # 먼 수 우선
            # 동일 거리에서는 랜덤 섞기
            i = 0
            while i < len(cand):
                j = i
                while j < len(cand) and abs(cand[j]-last) == abs(cand[i]-last):
                    j += 1
                # 슬라이스는 복사본이라, 섞은 뒤 다시 넣어야 실제로 순서가 바뀐다
                tied = cand[i:j]
                random.shuffle(tied)
                cand[i:j] = tied
                i = j
            return cand

        # 백트래킹 (깊이: n-1까지 채우고 마지막에 e 검증)
        def _dfs():
            nonlocal path, used, available
            if len(path) == n-1:
                # 마지막에 e 배치 시도
                if _ok_next(path, e):
                    path.append(e)
                    used.add(e)
                    return True
                return False

            last = path[-1]
            for x in _candidate_order(last, available):
                if _ok_next(path, x):
                    path.append(x)
                    used.add(x)
                    available.remove(x)
                    if _dfs():
                        return True
                    # backtrack
                    path.pop()
                    used.remove(x)
                    available.add(x)
            return False

        if _dfs():
            assert validate_sequence(path, forbid_adj_consecutive, forbid_local_AP)
            return path

    raise RuntimeError(
        "생성 실패: 제약이 빡센 경우입니다. n을 늘리거나 제약을 조금 완화하세요 "
        "(예: forbid_adj_consecutive=False 또는 forbid_local_AP=False)."
    )
