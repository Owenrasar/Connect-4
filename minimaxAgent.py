import time
from agent import Agent
from board import Board

class MinimaxAgent(Agent):
    def __init__(self, name="Minimax", max_depth=7, time_budget=0.5):
        super().__init__(name)
        self.max_depth = max_depth
        self.time_budget = time_budget
        # Preferred move order: center columns evaluated first
        self.column_order = [3, 2, 4, 1, 5, 0, 6]
        
        self.last_trace = {}

    def Play(self, board):
        if board.terminal_state != 'no':
            raise ValueError(f"Minimax cannot play on an already terminal board state ('{board.terminal_state}').")

        if not board.valid_columns:
            raise ValueError("No valid moves available on the board.")

        start_time = time.perf_counter()
        nodes_evaluated = 0
        pruning_cutoffs = 0

        player = board.current_player
        best_score = -float('inf')
        best_col = board.valid_columns[0]
        move_scores = {}

        # Always take an immediate win if one exists.
        winning_moves = self._get_winning_moves(board, player)
        
        if winning_moves:
            best_col = winning_moves[0]
            self._save_trace(
                best_col, best_score, move_scores,
                nodes_evaluated, pruning_cutoffs, 0, start_time,
                'immediate_win'
            )
            return best_col

        # Always block an opponent's immediate win.
        enemy = 'O' if player == 'X' else 'X'
        enemy_winning_moves = self._get_winning_moves(board, enemy)

        if enemy_winning_moves:
            best_col = enemy_winning_moves[0]
            self._save_trace(
                best_col, best_score, move_scores,
                nodes_evaluated, pruning_cutoffs, 0, start_time,
                'immediate_block'
            )
            return best_col

        # Look at center columns first.
        ordered_valid_cols = [c for c in self.column_order if c in board.valid_columns]

        alpha = -float('inf')
        beta = float('inf')

        for col in ordered_valid_cols:
            next_b = board.ProgressPlay(col)
            nodes_evaluated += 1

            score, sub_nodes, sub_cutoffs = self._minimax(
                next_b, self.max_depth - 1, alpha, beta, False, player, start_time
            )

            nodes_evaluated += sub_nodes
            pruning_cutoffs += sub_cutoffs
            move_scores[col] = score

            if score > best_score:
                best_score = score
                best_col = col

            alpha = max(alpha, best_score)

        self._save_trace(
            best_col, best_score, move_scores,
            nodes_evaluated, pruning_cutoffs, self.max_depth, start_time,
            'minimax'
        )

        return best_col


    def _save_trace(
        self, selected_col, best_score, move_scores,
        nodes_evaluated, pruning_cutoffs, max_depth_searched,
        start_time, decision_type
    ):
        elapsed = time.perf_counter() - start_time

        self.last_trace = {
            'selected_col': selected_col,
            'best_score': best_score,
            'move_scores': move_scores,
            'nodes_evaluated': nodes_evaluated,
            'pruning_cutoffs': pruning_cutoffs,
            'max_depth_searched': max_depth_searched,
            'elapsed_time_sec': elapsed,
            'decision_type': decision_type
        }

    def _minimax(self, board, depth, alpha, beta, is_maximizing, maximizing_player, start_time):
        # Time budget check: cut off search early if budget exceeded
        if (time.perf_counter() - start_time) >= self.time_budget:
            return self._evaluate_board(board, maximizing_player), 1, 0

        # Terminal state check
        if board.terminal_state != 'no':
            if board.terminal_state == f"win{maximizing_player}":
                return (10000 + depth), 1, 0  # Prefer faster wins
            elif board.terminal_state == 'draw':
                return 0, 1, 0
            else:
                return (-10000 - depth), 1, 0  # Prefer delayed losses

        # Leaf node at depth 0
        if depth == 0:
            return self._evaluate_board(board, maximizing_player), 1, 0

        nodes = 1
        cutoffs = 0
        ordered_valid = [c for c in self.column_order if c in board.valid_columns]

        if is_maximizing:
            max_eval = -float('inf')
            for col in ordered_valid:
                nb = board.ProgressPlay(col)
                eval_val, sub_n, sub_c = self._minimax(nb, depth - 1, alpha, beta, False, maximizing_player, start_time)
                nodes += sub_n
                cutoffs += sub_c
                max_eval = max(max_eval, eval_val)
                alpha = max(alpha, eval_val)
                if beta <= alpha:
                    cutoffs += 1
                    break
            return max_eval, nodes, cutoffs
        else:
            min_eval = float('inf')
            for col in ordered_valid:
                nb = board.ProgressPlay(col)
                eval_val, sub_n, sub_c = self._minimax(nb, depth - 1, alpha, beta, True, maximizing_player, start_time)
                nodes += sub_n
                cutoffs += sub_c
                min_eval = min(min_eval, eval_val)
                beta = min(beta, eval_val)
                if beta <= alpha:
                    cutoffs += 1
                    break
            return min_eval, nodes, cutoffs

    def _evaluate_board(self, board, player):
        """Static positional heuristic evaluation function."""
        enemy = 'O' if player == 'X' else 'X'
        score = 0

        # reward center column control
        player_center = sum(
            1 for r in range(Board.ROWS)
            if board.grid[r][3] == player
        )

        enemy_center = sum(
            1 for r in range(Board.ROWS)
            if board.grid[r][3] == enemy
        )

        #score += (player_center - enemy_center) * 3

        # Window evaluation (4-slot windows across rows, cols, diagonals)
        grid = board.grid
        # Horizontal
        for r in range(Board.ROWS):
            for c in range(Board.COLS - 3):
                window = [grid[r][c+i] for i in range(4)]
                score += self._score_window(window, player, enemy)
        # Vertical
        for r in range(Board.ROWS - 3):
            for c in range(Board.COLS):
                window = [grid[r+i][c] for i in range(4)]
                score += self._score_window(window, player, enemy)
        # Positive Diagonal
        for r in range(Board.ROWS - 3):
            for c in range(Board.COLS - 3):
                window = [grid[r+i][c+i] for i in range(4)]
                score += self._score_window(window, player, enemy)
        # Negative Diagonal
        for r in range(3, Board.ROWS):
            for c in range(Board.COLS - 3):
                window = [grid[r-i][c+i] for i in range(4)]
                score += self._score_window(window, player, enemy)

        return score


    def _score_window(self, window, player, enemy):
        score = 0

        p_cnt = window.count(player)
        e_cnt = window.count(enemy)
        empty_cnt = window.count('*')

        if p_cnt == 4:
            score += 1000
        elif p_cnt == 3 and empty_cnt == 1:
            score += 80
        elif p_cnt == 2 and empty_cnt == 2:
            score += 50

        if e_cnt == 4:
            score -= 1000
        elif e_cnt == 3 and empty_cnt == 1:
            score -= 80
        elif e_cnt == 2 and empty_cnt == 2:
            score -= 50

        return score
    
    def _get_winning_moves(self, board, player):

        test_board = Board(
            grid=board.grid,
            current_player=player,
            turn_number=board.turn_number
        )

        winning_moves = []

        for col in test_board.valid_columns:
            next_board = test_board.ProgressPlay(col)

            if next_board.terminal_state == f'win{player}':
                winning_moves.append(col)

        return winning_moves