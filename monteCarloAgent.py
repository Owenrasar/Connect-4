import math
import random
import time
from agent import Agent
from board import Board

class _MCTSNode:
    def __init__(self, board, parent=None, move=None, column_order=(3, 2, 4, 1, 5, 0, 6)):
        self.board = board
        self.parent = parent
        self.move = move
        self.children = []
        self.untried_moves = [c for c in column_order if c in board.valid_columns]
        self.visits = 0
        self.wins = 0.0

    def is_fully_expanded(self):
        return len(self.untried_moves) == 0

    def is_terminal(self):
        return self.board.terminal_state != 'no'

    def best_uct_child(self, exploration_constant):
        log_parent_visits = math.log(self.visits)
        best_score = -float('inf')
        best_child = None

        for child in self.children:
            exploit = child.wins / child.visits
            explore = exploration_constant * math.sqrt(log_parent_visits / child.visits)
            uct_score = exploit + explore

            if uct_score > best_score:
                best_score = uct_score
                best_child = child

        return best_child


class MonteCarloAgent(Agent):
    def __init__(
        self,
        name="MonteCarlo",
        max_simulations=2500,
        time_budget=0.5,
        exploration_constant=0.7,
        max_rollout_depth=42,
        seed=None
    ):
        super().__init__(name)
        self.max_simulations = max_simulations
        self.time_budget = time_budget
        self.exploration_constant = exploration_constant
        self.max_rollout_depth = max_rollout_depth
        self.column_order = (3, 2, 4, 1, 5, 0, 6)

        self._rng = random.Random(seed)
        self.used_seeds = []
        self.last_trace = {}

    def set_seed_for_game(self, seed=None):
        if seed is None:
            seed = random.randrange(0, 2**32)
        self.used_seeds.append(seed)
        self._rng = random.Random(seed)

    def Play(self, board):
        if board.terminal_state != 'no':
            raise ValueError(
                f"MonteCarlo cannot play on an already terminal board state ('{board.terminal_state}')."
            )

        if not board.valid_columns:
            raise ValueError("No valid moves available on the board.")

        start_time = time.perf_counter()
        player = board.current_player
        enemy = 'O' if player == 'X' else 'X'

        # Immediately win or block 1-ply threats
        win_col = self._find_immediate_tactical_col(board, player)
        if win_col is not None:
            self._save_trace(
                selected_col=win_col,
                move_scores={win_col: 1.0},
                move_visits={win_col: 1},
                simulations_run=0,
                nodes_expanded=1,
                start_time=start_time,
                decision_type='immediate_win'
            )
            return win_col

        block_col = self._find_immediate_tactical_col(board, enemy)
        if block_col is not None:
            self._save_trace(
                selected_col=block_col,
                move_scores={block_col: 0.5},
                move_visits={block_col: 1},
                simulations_run=0,
                nodes_expanded=1,
                start_time=start_time,
                decision_type='immediate_block'
            )
            return block_col

        root = _MCTSNode(board, column_order=self.column_order)
        simulations_run = 0
        nodes_expanded = 1

        while simulations_run < self.max_simulations:
            if (time.perf_counter() - start_time) >= self.time_budget:
                break

            # 1. Selection
            node = root
            while not node.is_terminal() and node.is_fully_expanded():
                node = node.best_uct_child(self.exploration_constant)

            # 2. Expansion
            if not node.is_terminal() and not node.is_fully_expanded():
                col = node.untried_moves.pop(0)
                next_board = node.board.ProgressPlay(col)
                child_node = _MCTSNode(
                    next_board,
                    parent=node,
                    move=col,
                    column_order=self.column_order
                )
                node.children.append(child_node)
                node = child_node
                nodes_expanded += 1

            # 3. Simulation (Random Playout)
            terminal_result = self._simulate(node.board)

            # 4. Backpropagation
            self._backpropagate(node, terminal_result)
            simulations_run += 1

        # Select the most visited child (robust child), tie-breaking by win rate and center proximity
        if root.children:
            best_child = max(
                root.children,
                key=lambda c: (
                    c.visits,
                    (c.wins / c.visits) if c.visits > 0 else 0.0,
                    -abs(c.move - 3)
                )
            )
            best_col = best_child.move
        else:
            # Fallback if time_budget expired before any expansion occurred
            ordered_valid = [c for c in self.column_order if c in board.valid_columns]
            best_col = ordered_valid[0]

        move_scores = {
            c.move: round(c.wins / c.visits, 4)
            for c in root.children
            if c.visits > 0
        }
        move_visits = {c.move: c.visits for c in root.children}

        self._save_trace(
            selected_col=best_col,
            move_scores=move_scores,
            move_visits=move_visits,
            simulations_run=simulations_run,
            nodes_expanded=nodes_expanded,
            start_time=start_time,
            decision_type='mcts'
        )

        return best_col

    def _simulate(self, board):
        current = board
        steps = 0
        while current.terminal_state == 'no' and steps < self.max_rollout_depth:
            col = self._rng.choice(current.valid_columns)
            current = current.ProgressPlay(col)
            steps += 1
        return current.terminal_state

    def _backpropagate(self, node, terminal_result):
        while node is not None:
            node.visits += 1
            if node.parent is not None:
                mover = node.parent.board.current_player
                if terminal_result == f"win{mover}":
                    node.wins += 1.0
                elif terminal_result == 'draw':
                    node.wins += 0.5
            node = node.parent

    def _find_immediate_tactical_col(self, board, piece):
        """Zero-copy check for a column where `piece` immediately completes 4-in-a-row."""
        grid = board.grid
        for col in self.column_order:
            if col not in board.valid_columns:
                continue
            target_row = -1
            for r in range(Board.ROWS - 1, -1, -1):
                if grid[r][col] == '*':
                    target_row = r
                    break
            if target_row != -1 and board._check_win(grid, target_row, col, piece):
                return col
        return None
    
    def _save_trace(
        self,
        selected_col,
        move_scores,
        move_visits,
        simulations_run,
        nodes_expanded,
        start_time,
        decision_type
    ):
        elapsed = time.perf_counter() - start_time
        self.last_trace = {
            'selected_col': selected_col,
            'move_scores': move_scores,
            'move_visits': move_visits,
            'simulations_run': simulations_run,
            'nodes_expanded': nodes_expanded,
            'elapsed_time_sec': elapsed,
            'decision_type': decision_type
        }