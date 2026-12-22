import os
import importlib.util
import random
import hashlib
import argparse
from enum import IntEnum
from typing import List, Tuple, Dict, Any, Optional


# === Configuration (fixed by organizers; do not disclose TOTAL_ROUNDS) ===
TOTAL_ROUNDS = 100
RUNS = 5  # penta round-robin (scores averaged)
STRATEGIES_DIR = "strategies"
WITHDRAW_FRICTION = 1


class Action(IntEnum):
    PROVIDE  = 0
    CONSERVE = 1
    WITHDRAW = 2


PAYOFF: Dict[Tuple[Action, Action], Tuple[int, int]] = {
    (Action.PROVIDE,  Action.PROVIDE):  (3, 3),
    (Action.PROVIDE,  Action.CONSERVE): (2, 4),
    (Action.PROVIDE,  Action.WITHDRAW): (0, 5),

    (Action.CONSERVE, Action.PROVIDE):  (4, 2),
    (Action.CONSERVE, Action.CONSERVE): (2, 2),
    (Action.CONSERVE, Action.WITHDRAW): (1, 3),

    (Action.WITHDRAW, Action.PROVIDE):  (5, 0),
    (Action.WITHDRAW, Action.CONSERVE): (3, 1),
    (Action.WITHDRAW, Action.WITHDRAW): (1, 1),
}


RED = '\033[91m'
GREEN = '\033[92m'
CYAN = '\033[96m'
BLUE = '\033[94m'
BOLD = '\033[1m'
YELLOW = '\033[93m'
UNDERLINE = '\033[4m'
RESET = '\033[0m'
