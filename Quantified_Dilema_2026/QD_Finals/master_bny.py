#!/usr/bin/env python3
"""Quantified Dilemma — Collateral & Liquidity Under Stress (3X3 repeated game)

Organizer notes:
  - Match length is fixed at TOTAL_ROUNDS, but it is NOT intended to be disclosed to participants.
  - Leaderboard uses a penta round-robin (RUNS=5) and reports the average score across runs.

Participant Strategy API:
  - class Strategy:
      Strategy(my_id: int)
      select_action(round_number: int, opponent_id: int, history: List[Tuple[Action, Action]]) -> Action|int

Actions:
  PROVIDE=0, CONSERVE=1, WITHDRAW=2

Additional rule:
  - WITHDRAW has a fixed friction cost: -1 point each time it is played.

Randomness fairness:
  - Before each matchup we set a deterministic seed derived from (run_index, A_name, B_name),
    so randomness is bracket-neutral and reproducible.
"""

from config import *


def _safe_action(x: Any) -> Optional[Action]:
    if isinstance(x, Action):
        return x
    if isinstance(x, int):
        try:
            return Action(int(x))
        except Exception:
            return None
    return None


def _stable_seed(run_idx: int, a_name: str, b_name: str) -> int:
    s = f"{run_idx}|{a_name}|{b_name}".encode("utf-8")
    h = hashlib.sha256(s).digest()
    return int.from_bytes(h[:4], "big", signed=False)


def load_strategies(directory: str):
    strategies = []
    if not os.path.isdir(directory):
        raise FileNotFoundError(f"Strategies directory not found: {directory}")

    for fname in sorted(os.listdir(directory)):
        if not fname.endswith(".py") or fname.startswith("_"):
            continue

        path = os.path.join(directory, fname)
        name = fname[:-3]

        spec = importlib.util.spec_from_file_location(name, path)
        if spec is None or spec.loader is None:
            continue

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore

        strat_cls = getattr(module, "Strategy", None)
        if strat_cls is None:
            continue

        strategies.append((name, strat_cls))
    return strategies


def run_tournament(debug=False):
    strategies = load_strategies(STRATEGIES_DIR)
    if len(strategies) < 2:
        print("Need at least 2 strategies in ./strategies to run a tournament.")
        return

    total_scores = [0.0] * len(strategies)
    names = [name for (name, _cls) in strategies]

    for run_idx in range(RUNS):
        bots = []
        for idx, (name, Strat) in enumerate(strategies):
            bots.append({"id": idx, "name": name, "instance": Strat(my_id=idx), "score": 0})

        n = len(bots)
        for i in range(n):
            for j in range(i + 1, n):
                A = bots[i]
                B = bots[j]
                if debug:
                    print(f"\n==={BLUE} Match: {A['name']} vs {B['name']} {RESET}===")

                

                # deterministic RNG for this matchup in this run
                random.seed(_stable_seed(run_idx, A["name"], B["name"]))

                history_ab: List[Tuple[Action, Action]] = []

                score_a = 0
                score_b = 0
                for t in range(1, TOTAL_ROUNDS + 1):
                    try:
                        a_raw = A["instance"].select_action(t, B["id"], history_ab)
                        a_move = _safe_action(a_raw)

                    except Exception as e:
                        if debug:
                            print(f"{RED}[R{t:03d}]{RESET} {A['name']} EXCEPTION: {e}")
                        a_move = None

                    try:
                        b_raw = B["instance"].select_action(t, A["id"], [(b, a) for (a, b) in history_ab])
                        b_move = _safe_action(b_raw)

                    except Exception as e:
                        if debug:
                            print(f"{RED}[R{t:03d}]{RESET} {B['name']} EXCEPTION: {e}")
                        b_move = None

                    if a_move is None:
                        a_move = Action.CONSERVE
                        if debug:
                            print(f"{RED}[R{t:03d}]{RESET} {A['name']} FORCED → CONSERVE")
                    if b_move is None:
                        b_move = Action.CONSERVE
                        if debug:
                            print(f"{RED}[R{t:03d}]{RESET} {B['name']} FORCED → CONSERVE")

                    history_ab.append((a_move, b_move))
                    if debug:
                        print(
                            f"{RED}[R{t:03d}] {GREEN} FINAL: {RESET}"
                            f"{A['name']}={a_move.name}, "
                            f"{B['name']}={b_move.name}"
                        )
                    pa, pb = PAYOFF[(a_move, b_move)]

                    if a_move == Action.WITHDRAW:
                        pa -= WITHDRAW_FRICTION
                    if b_move == Action.WITHDRAW:
                        pb -= WITHDRAW_FRICTION
                    score_a += pa
                    score_b += pb
                A["score"] += score_a
                B["score"] += score_b
                if debug:
                    print(
                        f"{GREEN}-- Match result: {A['name']} scores {score_a}, "
                        f"{B['name']} scores {score_b}{RESET}"
                    )

        for idx, b in enumerate(bots):
            total_scores[idx] += b["score"]

    avg_scores = [s / RUNS for s in total_scores]
    leaderboard = sorted(list(zip(names, avg_scores)), key=lambda x: x[1], reverse=True)

    print(f"\n\nScoring: average over {RUNS} independent round-robins (match length fixed, undisclosed).")
    print(f"{GREEN}{'Rank':<5} {'Name':<28} {'Avg Score':<10}{RESET}")
    for r, (name, score) in enumerate(leaderboard, start=1):
        print(f"{CYAN}{r:<5} {name:<28} {YELLOW}{score:<10.2f}{RESET}")

def parse_args():
    parser = argparse.ArgumentParser(
        description="Quantified Dilemma tournament runner"
    )
    parser.add_argument(
        "--debug",
        action="store_true",
        help="Print action selection every round"
    )
    return parser.parse_args()


if __name__ == "__main__":
    args = parse_args()
    run_tournament(debug=args.debug)
