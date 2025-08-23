"""
interactive.py
입력 기반(인터랙티브) 실행 스크립트
"""

from generator import make_sequence, validate_sequence
import json

def _ask_int(prompt: str, default: int | None = None, min_val: int | None = None) -> int:
    while True:
        msg = f"{prompt} " + (f"[기본 {default}] " if default is not None else "")
        s = input(msg).strip()
        if s == "":
            if default is not None:
                return default
            print("값을 입력하세요.")
            continue
        try:
            v = int(s)
            if min_val is not None and v < min_val:
                print(f"{min_val} 이상을 입력하세요.")
                continue
            return v
        except ValueError:
            print("정수를 입력하세요.")

def _ask_bool(prompt: str, default: bool = True) -> bool:
    hint = "(Y/n)" if default else "(y/N)"
    while True:
        s = input(f"{prompt} {hint} ").strip().lower()
        if s == "":
            return default
        if s in ["y", "yes"]:
            return True
        if s in ["n", "no"]:
            return False
        print("y 또는 n으로 입력하세요.")

def _ask_optional_int(prompt: str):
    s = input(f"{prompt} [Enter=없음] ").strip()
    if s == "":
        return None
    try:
        return int(s)
    except ValueError:
        print("정수가 아니어서 무시합니다.")
        return None

def main():
    print("=== prime-ends-apfree-permutation (interactive) ===")
    n = _ask_int("n(순열 크기)?", min_val=3)
    seed = _ask_optional_int("seed(정수, 선택)?")
    forbid_adj = _ask_bool("인접 연속정수 금지할까요?", default=True)
    forbid_ap3 = _ask_bool("인접 3항 등차(AP3) 금지할까요?", default=True)
    max_rst = _ask_int("max_restarts(시작/끝 소수쌍 재시도 한도)?", default=2000, min_val=1)

    try:
        seq = make_sequence(
            n=n,
            seed=seed,
            forbid_adj_consecutive=forbid_adj,
            forbid_local_AP=forbid_ap3,
            max_restarts=max_rst,
        )
        valid = validate_sequence(seq, forbid_adj_consecutive=forbid_adj, forbid_local_AP=forbid_ap3)

        print("\n--- 결과 ---")
        print(seq)
        print("공백 구분:", " ".join(map(str, seq)))
        print("valid:", valid)

        if _ask_bool("JSON 파일로 저장할까요?", default=False):
            default_name = f"sequence_n{n}_seed{seed if seed is not None else 'none'}.json"
            name = input(f"파일명? [기본 {default_name}] ").strip() or default_name
            with open(name, "w", encoding="utf-8") as f:
                json.dump(
                    {
                        "params": {
                            "n": n,
                            "seed": seed,
                            "forbid_adj_consecutive": forbid_adj,
                            "forbid_local_AP": forbid_ap3,
                            "max_restarts": max_rst,
                        },
                        "sequence": seq,
                        "valid": valid,
                    },
                    f,
                    ensure_ascii=False,
                    indent=2,
                )
            print(f"저장 완료: {name}")
    except Exception as e:
        print("오류:", e)
        print("팁) n을 키우거나 제약을 완화(질문에 '아니오' 선택), seed/재시도 변경을 시도하세요.")

if __name__ == "__main__":
    main()
