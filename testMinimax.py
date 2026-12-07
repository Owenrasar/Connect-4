
import pytest
from board import Board
from minimaxAgent import MinimaxAgent


def swap_pieces(grid):
    """Swap X and O while preserving empty spaces."""
    swapped = []

    for row in grid:
        swapped.append([
            'O' if cell == 'X' else
            'X' if cell == 'O' else '*'
            for cell in row
        ])

    return swapped


def test_minimax_immediate_win():
    """Verify Minimax detects and executes an immediate 1-turn winning move."""
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', 'X', 'X', '*', '*', '*', '*'],
        ['O', 'O', 'X', 'O', '*', '*', '*'],
        ['O', 'X', 'O', 'X', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='X', turn_number=11)
    agent = MinimaxAgent(max_depth=3)
    move = agent.Play(board)
    assert move == 3, f"Expected move 3 (immediate win), got {move}"


def test_minimax_immediate_block():
    """Verify Minimax blocks an opponent's 3-in-a-row threat."""
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', 'X', '*', '*', '*', '*', '*'],
        ['O', 'O', 'O', '*', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='X', turn_number=6)
    agent = MinimaxAgent(max_depth=4)
    move = agent.Play(board)
    assert move == 3, f"Expected move 3 (block threat), got {move}"


def test_alpha_beta_pruning_reduction():
    """Verify Alpha-Beta pruning reduces node evaluations compared to unpruned search depth."""
    board = Board()
    agent = MinimaxAgent(max_depth=4)
    agent.Play(board)
    trace = agent.last_trace
    assert trace['pruning_cutoffs'] > 0, "Alpha-Beta pruning should produce cutoffs on empty board"
    assert trace['nodes_evaluated'] < 1500


def test_terminal_board_error_handling():
    """Verify agent explicitly raises ValueError when passed a terminal board."""
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', '*', '*', '*', '*', '*', '*'],
        ['X', '*', '*', '*', '*', '*', '*'],
        ['X', 'O', 'O', '*', '*', '*', '*'],
        ['X', 'O', 'O', '*', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='O', turn_number=7, terminal_state='winX')
    agent = MinimaxAgent()
    with pytest.raises(ValueError, match="already terminal board state"):
        agent.Play(board)


@pytest.mark.parametrize("player", ["X", "O"])
@pytest.mark.parametrize("grid", [
    [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', 'X', '*', '*', '*', '*'],
        ['O', 'O', 'X', 'O', 'O', '*', '*']
    ],
    [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', 'X', 'O', 'X', '*', '*', '*'],
        ['O', 'X', 'O', 'X', 'O', '*', '*']
    ]
])
def test_heuristic_color_swap_symmetry(grid, player):
    """
    Verify that swapping X and O produces the exact opposite
    heuristic score when evaluating from the same player's perspective.
    """
    agent = MinimaxAgent()

    original_board = Board(grid=grid)
    swapped_board = Board(grid=swap_pieces(grid))

    original_score = agent._evaluate_board(original_board, player)
    swapped_score = agent._evaluate_board(swapped_board, player)

    assert swapped_score == -original_score, (
        f"Heuristic is not symmetric under color swapping. "
        f"Player: {player}, "
        f"Original score: {original_score}, "
        f"Swapped score: {swapped_score}"
    )
