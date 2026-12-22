# attendance_sim.py
import os
import importlib.util
from dataclasses import dataclass
from typing import Any, List


@dataclass
class Player:
    name: str
    module: Any
    state: Any
    total_payoff: float = 0.0


def load_strategies_from_directory(directory: str) -> List[Player]:
    """
    Loads all .py files in `directory` as strategy modules.
    Each file must define at least:
      - STRATEGY_NAME: str
      - decide(round_index, attendance_history, capacity, n_players, state) -> 0 or 1

    Optional:
      - init_state() -> any (initial internal state; default = None)
      - update_state(round_index, attendance_history, capacity, n_players,
                     state, my_action, my_payoff) -> None
    """
    players: List[Player] = []

    for filename in os.listdir(directory):
        if not filename.endswith(".py"):
            continue

        path = os.path.join(directory, filename)
        module_name = os.path.splitext(filename)[0]

        spec = importlib.util.spec_from_file_location(module_name, path)
        if spec is None or spec.loader is None:
            continue

        module = importlib.util.module_from_spec(spec)
        spec.loader.exec_module(module)  # type: ignore

        # Basic validation
        if not hasattr(module, "STRATEGY_NAME"):
            raise ValueError(f"{filename} missing STRATEGY_NAME")
        if not hasattr(module, "decide"):
            raise ValueError(f"{filename} missing decide(..) function")

        name = str(module.STRATEGY_NAME)

        # Optional init_state
        if hasattr(module, "init_state"):
            state = module.init_state()
        else:
            state = None

        players.append(Player(name=name, module=module, state=state))

    return players


def run_attendance_simulation(
    players: List[Player],
    capacity: int,
    n_rounds: int,
    reward_ok: float = 10.0,
    reward_over: float = -5.0,
    verbose: bool = False,
):
    """
    El Farol style game:
      - players decide GO(1) / STAY(0)
      - attendance = sum of GO
      - if attendance <= capacity: GO gets reward_ok, STAY gets 0
      - if attendance > capacity: GO gets reward_over, STAY gets 0
    """
    n_players = len(players)
    attendance_history: List[int] = []

    # Reset payoffs
    for p in players:
        p.total_payoff = 0.0

    for t in range(n_rounds):
        # 1) Ask each player for action
        actions: List[int] = []
        for p in players:
            a = p.module.decide(
                round_index=t,
                attendance_history=attendance_history,
                capacity=capacity,
                n_players=n_players,
                state=p.state,
            )
            a = 1 if a else 0
            actions.append(a)

        # 2) Attendance and payoffs
        attendance = sum(actions)
        attendance_history.append(attendance)

        for i, p in enumerate(players):
            a = actions[i]
            if a == 1:
                payoff = reward_ok if attendance <= capacity else reward_over
            else:
                payoff = 0.0

            p.total_payoff += payoff

            # Optional update_state
            if hasattr(p.module, "update_state"):
                p.module.update_state(
                    round_index=t,
                    attendance_history=attendance_history,
                    capacity=capacity,
                    n_players=n_players,
                    state=p.state,
                    my_action=a,
                    my_payoff=payoff,
                )

        if verbose:
            print(f"Round {t:3d} | attendance={attendance} | actions={actions}")

    return attendance_history


def main():
    # ===== CONFIGURE HERE =====
    strategies_dir = "strategies"  # folder containing all submissions
    capacity = 12                  # bar capacity
    n_rounds = 200                 # number of rounds in the game
    reward_ok = 10.0
    reward_over = -5.0
    verbose = False
    # ==========================

    players = load_strategies_from_directory(strategies_dir)
    print(f"Loaded {len(players)} strategies from '{strategies_dir}'")

    history = run_attendance_simulation(
        players=players,
        capacity=capacity,
        n_rounds=n_rounds,
        reward_ok=reward_ok,
        reward_over=reward_over,
        verbose=verbose,
    )

    # Leaderboard
    print("\nFinal scores:")
    players_sorted = sorted(players, key=lambda p: p.total_payoff, reverse=True)
    for p in players_sorted:
        avg = p.total_payoff / n_rounds
        print(f"{p.name:25s} total={p.total_payoff:8.2f}  avg/round={avg:6.2f}")

    print("\nFirst 15 rounds attendance:", history[:15])
    print("Last 15 rounds attendance :", history[-15:])


if __name__ == "__main__":
    main()
