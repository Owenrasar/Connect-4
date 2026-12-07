import random
from agent import Agent

class RandomAgent(Agent):
    def __init__(self, name="Random"):
        super().__init__(name)
        self.used_seeds = []
        self.current_rng = random.Random()

    def set_seed_for_game(self, seed_val):
        if seed_val is None:
            s = random.randint(0, 2_000_000_000)
            self.used_seeds.append(s)
            self.current_rng = random.Random(s)
        else:
            self.current_rng = random.Random(seed_val)

    def Play(self, board):
        return self.current_rng.choice(board.valid_columns)