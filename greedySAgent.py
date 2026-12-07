from agent import Agent
from board import Board
from greedyDAgent import GreedyD

class GreedyS(Agent):
    def __init__(self, name="GreedyS"):
        super().__init__(name)
        self.fallback = GreedyD(name)

    def Play(self, board):
        player = board.current_player
        enemy = 'O' if player == 'X' else 'X'

        # If enemy is about to win, stop it
        blocking_cols = []
        for col in board.valid_columns:
            r = self._get_landing_row(board, col)
            if self._is_blocking_threat(board, r, col, player, enemy):
                blocking_cols.append(col)

        if blocking_cols:
            return min(blocking_cols, key=lambda c: (abs(c - 3), c))

        # Safe to just be greedy
        return self.fallback.Play(board)

    def _get_landing_row(self, board, col):
        for r in range(Board.ROWS - 1, -1, -1):
            if board.grid[r][col] == '*':
                return r
        return -1

    def _is_blocking_threat(self, board, r, c, player, enemy):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            for offset in range(-3, 1):
                valid_win = True
                orig_window = []
                for i in range(4):
                    wr, wc = r + (offset + i) * dr, c + (offset + i) * dc
                    if 0 <= wr < Board.ROWS and 0 <= wc < Board.COLS:
                        orig_window.append(board.grid[wr][wc])
                    else:
                        valid_win = False
                        break

                if not valid_win:
                    continue

                enemy_cnt = orig_window.count(enemy)
                blank_cnt = orig_window.count('*')

                # Block edged 3-in-a-row
                if enemy_cnt == 3 and blank_cnt == 1:
                    return True

                # Block open 2-in-a-row
                if enemy_cnt == 2 and blank_cnt == 2:
                    if orig_window[0] == '*' and orig_window[3] == '*':
                        return True

        return False