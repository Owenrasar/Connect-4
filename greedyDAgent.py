from agent import Agent
from board import Board

class GreedyD(Agent):
    def __init__(self, name="GreedyD"):
        super().__init__(name)

    def Play(self, board):
        player = board.current_player
        best_col = None
        max_line_len = -1
        best_dist = 999

        for col in board.valid_columns:
            next_b = board.ProgressPlay(col)
            #what is the line length this piece results in?
            r = 0
            while r < Board.ROWS and next_b.grid[r][col] != player:
                r += 1

            line_len = self._max_line_length_at(next_b, r, col, player)
            dist_to_center = abs(col - 3)

            # Maximize line length, tie-break using center
            if (line_len > max_line_len) or (line_len == max_line_len and dist_to_center < best_dist):
                max_line_len = line_len
                best_dist = dist_to_center
                best_col = col

        return best_col

    def _max_line_length_at(self, board, r, c, piece):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        max_len = 1
        for dr, dc in directions:
            count = 1
            nr, nc = r + dr, c + dc
            while 0 <= nr < Board.ROWS and 0 <= nc < Board.COLS and board.grid[nr][nc] == piece:
                count += 1
                nr += dr
                nc += dc
            nr, nc = r - dr, c - dc
            while 0 <= nr < Board.ROWS and 0 <= nc < Board.COLS and board.grid[nr][nc] == piece:
                count += 1
                nr -= dr
                nc -= dc
            if count > max_len:
                max_len = count
        return max_len