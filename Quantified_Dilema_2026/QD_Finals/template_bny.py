#!/usr/bin/env python3
"""Participant Strategy Template — Quantified Dilemma (3×3 repeated game)

Save as: ./strategies/<your_team_name>.py

IMPORTANT:
  - The number of rounds per matchup is fixed but NOT disclosed.
  - Do not assume you know when the match ends; design horizon-agnostic logic.

Required interface:
  - class Action(IntEnum): PROVIDE=0, CONSERVE=1, WITHDRAW=2
  - class Strategy:
      __init__(my_id: int)
      select_action(round_number: int, opponent_id: int, history: List[Tuple[Action, Action]]) -> Action|int

History is from your perspective: (my_prev, opp_prev)
round_number is 1-based.

Note: WITHDRAW has a -1 friction cost each time you play it.
"""

from enum import IntEnum
from typing import List, Tuple, Dict


class Action(IntEnum):
    PROVIDE  = 0
    CONSERVE = 1
    WITHDRAW = 2


class Strategy:
    def __init__(self, my_id: int):
        self.my_id = my_id
        self.memory: Dict[int, Dict[str, int]] = {}

    def select_action(
        self,
        round_number: int,
        opponent_id: int,
        history: List[Tuple[Action, Action]],
    ) -> Action:
        # Baseline: forgiving reciprocity
        if not history:
            return Action.PROVIDE
        _my_last, opp_last = history[-1]
        if opp_last == Action.WITHDRAW:
            return Action.CONSERVE
        if opp_last == Action.CONSERVE:
            return Action.CONSERVE
        return Action.PROVIDE
