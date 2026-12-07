import time
from board import Board
from game import Game
from minimaxAgent import MinimaxAgent
from monteCarloAgent import MonteCarloAgent


def run_case_1_tactical_block():
    # Case 1 (Ordinary): 'O' threatens horizontal 4-in-a-row on row 5 (cols 0, 1, 2).
    # Active player 'X' must block at column 3.
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', 'X', '*', '*', '*', '*', '*'],
        ['O', 'O', 'O', '*', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='X', turn_number=6)

    mm = MinimaxAgent(max_depth=6, time_budget=0.5)
    mc = MonteCarloAgent(max_simulations=1000, time_budget=0.5, seed=42)

    mm_move = mm.Play(board)
    mc_move = mc.Play(board)

    mm_t = mm.last_trace
    mc_t = mc.last_trace

    return {
        'id': 'Case 1 (Ordinary)',
        'scenario': 'Immediate 1-Ply Block (Col 3)',
        'board': str(board),
        'mm_move': mm_move,
        'mm_ok': 'Yes' if mm_move == 3 else 'No',
        'mm_metrics': f"{mm_t['nodes_evaluated']} nodes, {mm_t['pruning_cutoffs']} cutoffs, {mm_t['elapsed_time_sec']:.4f}s",
        'mc_move': mc_move,
        'mc_ok': 'Yes' if mc_move == 3 else 'No',
        'mc_metrics': f"{mc_t['simulations_run']} sims, {mc_t['nodes_expanded']} nodes, {mc_t['elapsed_time_sec']:.4f}s"
    }


def run_case_2_immediate_win():
    # Case 2 (Ordinary): 'X' has 3-in-a-row on row 5 (cols 1, 2, 3) with col 4 and 0 open.
    # Active player 'X' should immediately play column 4 or 0 to win.
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', 'O', 'O', 'O', '*', '*', '*'],
        ['*', 'X', 'X', 'X', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='X', turn_number=7)

    mm = MinimaxAgent(max_depth=6, time_budget=0.5)
    mc = MonteCarloAgent(max_simulations=1000, time_budget=0.5, seed=42)

    mm_move = mm.Play(board)
    mc_move = mc.Play(board)

    mm_t = mm.last_trace
    mc_t = mc.last_trace

    return {
        'id': 'Case 2 (Ordinary)',
        'scenario': 'Immediate 1-Ply Win (Col 4)',
        'board': str(board),
        'mm_move': mm_move,
        'mm_ok': 'Yes' if mm_move == 4 or mm_move == 0 else 'No',
        'mm_metrics': f"{mm_t['nodes_evaluated']} nodes, {mm_t['pruning_cutoffs']} cutoffs, {mm_t['elapsed_time_sec']:.4f}s",
        'mc_move': mc_move,
        'mc_ok': 'Yes' if mc_move == 4 or mm_move == 0 else 'No',
        'mc_metrics': f"{mc_t['simulations_run']} sims, {mc_t['nodes_expanded']} nodes, {mc_t['elapsed_time_sec']:.4f}s"
    }


def run_case_3_open_three_fork_trap():
    # Case 3 (Difficult): 'O' has open 2-in-a-row on row 5 (cols 2, 3).
    # 'X' must play col 1 or col 4 to prevent 'O' from creating an unstoppable open 3-in-a-row.
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', '*', 'O', 'O', '*', '*', 'X']
    ]
    board = Board(grid=grid, current_player='X', turn_number=5)

    mm = MinimaxAgent(max_depth=6, time_budget=0.5)
    mc = MonteCarloAgent(max_simulations=250, time_budget=0.5, seed=7)

    mm_move = mm.Play(board)
    mc_move = mc.Play(board)

    mm_t = mm.last_trace
    mc_t = mc.last_trace

    valid_defenses = {1, 4}

    return {
        'id': 'Case 3 (Difficult)',
        'scenario': '2-Ply Open-3 Fork Defense (Col 1/4)',
        'board': str(board),
        'mm_move': mm_move,
        'mm_ok': 'Yes' if mm_move in valid_defenses else 'No',
        'mm_metrics': f"{mm_t['nodes_evaluated']} nodes, {mm_t['pruning_cutoffs']} cutoffs, {mm_t['elapsed_time_sec']:.4f}s",
        'mc_move': mc_move,
        'mc_ok': 'Yes' if mc_move in valid_defenses else 'No',
        'mc_metrics': f"{mc_t['simulations_run']} sims, {mc_t['nodes_expanded']} nodes, {mc_t['elapsed_time_sec']:.4f}s"
    }


def run_case_4_tight_time_budget():
    # Case 4 (Boundary): Empty board evaluated under a strict 0.001s time cutoff.
    board = Board()

    mm = MinimaxAgent(max_depth=10, time_budget=0.001)
    mc = MonteCarloAgent(max_simulations=10000, time_budget=0.001, seed=42)

    mm_move = mm.Play(board)
    mc_move = mc.Play(board)

    mm_t = mm.last_trace
    mc_t = mc.last_trace

    return {
        'id': 'Case 4 (Boundary)',
        'scenario': 'Strict Time Cutoff (0.001s)',
        'board': str(board),
        'mm_move': mm_move,
        'mm_ok': 'Yes' if mm_move in board.valid_columns else 'No',
        'mm_metrics': f"{mm_t['nodes_evaluated']} nodes, {mm_t['pruning_cutoffs']} cutoffs, {mm_t['elapsed_time_sec']:.4f}s",
        'mc_move': mc_move,
        'mc_ok': 'Yes' if mc_move in board.valid_columns else 'No',
        'mc_metrics': f"{mc_t['simulations_run']} sims, {mc_t['nodes_expanded']} nodes, {mc_t['elapsed_time_sec']:.4f}s"
    }


def run_case_5_late_game_turn_41():
    # Case 5 (Boundary): 40 pieces placed (turn 41), only cols 0 and 6 remain open.
    # Verifies clean progression through turn 41 and 42 into a terminal 'draw' state.
    grid = [
        ['*', 'O', 'X', 'O', 'X', 'O', '*'],
        ['X', 'O', 'X', 'O', 'X', 'O', 'X'],
        ['O', 'X', 'O', 'X', 'O', 'X', 'O'],
        ['O', 'X', 'O', 'X', 'O', 'X', 'O'],
        ['X', 'O', 'X', 'O', 'X', 'O', 'X'],
        ['X', 'O', 'X', 'O', 'X', 'O', 'X']
    ]
    board = Board(grid=grid, current_player='X', turn_number=41)

    mm = MinimaxAgent(max_depth=6, time_budget=0.5)
    mc = MonteCarloAgent(max_simulations=1000, time_budget=0.5, seed=42)

    # Test Minimax completing turn 41 -> turn 42 -> draw
    mm_move = mm.Play(board)
    b_after_mm = board.ProgressPlay(mm_move)
    last_col_mm = b_after_mm.valid_columns[0]
    b_final_mm = b_after_mm.ProgressPlay(last_col_mm)

    # Test MonteCarlo completing turn 41 -> turn 42 -> draw
    mc_move = mc.Play(board)
    b_after_mc = board.ProgressPlay(mc_move)
    last_col_mc = b_after_mc.valid_columns[0]
    b_final_mc = b_after_mc.ProgressPlay(last_col_mc)

    mm_t = mm.last_trace
    mc_t = mc.last_trace

    return {
        'id': 'Case 5 (Boundary)',
        'scenario': 'Turn 41 End-of-Game Draw Progression',
        'board': str(board),
        'mm_move': f"{mm_move}->{b_final_mm.terminal_state}",
        'mm_ok': 'Yes' if b_final_mm.terminal_state == 'draw' else 'No',
        'mm_metrics': f"{mm_t['nodes_evaluated']} nodes, {mm_t['pruning_cutoffs']} cutoffs, {mm_t['elapsed_time_sec']:.4f}s",
        'mc_move': f"{mc_move}->{b_final_mc.terminal_state}",
        'mc_ok': 'Yes' if b_final_mc.terminal_state == 'draw' else 'No',
        'mc_metrics': f"{mc_t['simulations_run']} sims, {mc_t['nodes_expanded']} nodes, {mc_t['elapsed_time_sec']:.4f}s"
    }


def run_case_6_terminal_board_unsupported():
    # Case 6 (Unsupported): Board is already in terminal state 'winX'.
    # Both agents must explicitly reject input with ValueError.
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', '*', '*', '*', '*', '*', '*'],
        ['X', '*', '*', '*', '*', '*', '*'],
        ['X', 'O', 'O', '*', '*', '*', '*'],
        ['X', 'O', 'O', '*', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='O', turn_number=7, terminal_state='winX')

    mm = MinimaxAgent(max_depth=6, time_budget=0.5)
    mc = MonteCarloAgent(max_simulations=1000, time_budget=0.5, seed=42)

    mm_err = "No Error"
    mm_ok = "No"
    try:
        mm.Play(board)
    except ValueError as e:
        mm_err = f"ValueError: {e}"
        mm_ok = "Yes"

    mc_err = "No Error"
    mc_ok = "No"
    try:
        mc.Play(board)
    except ValueError as e:
        mc_err = f"ValueError: {e}"
        mc_ok = "Yes"

    return {
        'id': 'Case 6 (Unsupported)',
        'scenario': 'Already Terminal Board Input',
        'board': str(board),
        'mm_move': 'Rejected',
        'mm_ok': mm_ok,
        'mm_metrics': f"0 nodes ({mm_err})",
        'mc_move': 'Rejected',
        'mc_ok': mc_ok,
        'mc_metrics': f"0 sims ({mc_err})"
    }


def run_case_7_full_column_illegal_move():
    # Case 7 (Unsupported): Column 3 is completely full (6 pieces).
    # Environment Board.ProgressPlay(3) must reject illegal placement with ValueError.
    grid = [
        ['*', '*', '*', 'O', '*', '*', '*'],
        ['*', '*', '*', 'X', '*', '*', '*'],
        ['*', '*', '*', 'O', '*', '*', '*'],
        ['*', '*', '*', 'X', '*', '*', '*'],
        ['*', '*', '*', 'O', '*', '*', '*'],
        ['*', '*', '*', 'X', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='X', turn_number=7)

    env_err = "No Error"
    env_ok = "No"
    try:
        board.ProgressPlay(3)
    except ValueError as e:
        env_err = f"ValueError: {e}"
        env_ok = "Yes"

    # Also verify both agents only choose from valid_columns (excluding full col 3)
    mm = MinimaxAgent(max_depth=6, time_budget=0.5)
    mc = MonteCarloAgent(max_simulations=500, time_budget=0.5, seed=42)
    mm_move = mm.Play(board)
    mc_move = mc.Play(board)

    return {
        'id': 'Case 7 (Unsupported)',
        'scenario': 'Full-Column Rejection & Avoidance',
        'board': str(board),
        'mm_move': f"Col {mm_move}",
        'mm_ok': 'Yes' if (env_ok == 'Yes' and mm_move != 3) else 'No',
        'mm_metrics': f"Env blocked Col 3 ({env_err})",
        'mc_move': f"Col {mc_move}",
        'mc_ok': 'Yes' if (env_ok == 'Yes' and mc_move != 3) else 'No',
        'mc_metrics': f"Env blocked Col 3 ({env_err})"
    }


def main():
    cases = [
        run_case_1_tactical_block(),
        run_case_2_immediate_win(),
        run_case_3_open_three_fork_trap(),
        run_case_4_tight_time_budget(),
        run_case_5_late_game_turn_41(),
        run_case_6_terminal_board_unsupported(),
        run_case_7_full_column_illegal_move()
    ]

    lines = []
    lines.append("=" * 95)
    lines.append("RETAINED EVALUATION SUITE (7 CASES: MINIMAX VS MONTE CARLO)")
    lines.append("=" * 95)

    for c in cases:
        lines.append(f"\n--- {c['id']}: {c['scenario']} ---")
        lines.append(c['board'])
        lines.append(f"  Minimax    -> Move: {c['mm_move']} | Met?: {c['mm_ok']} | {c['mm_metrics']}")
        lines.append(f"  MonteCarlo -> Move: {c['mc_move']} | Met?: {c['mc_ok']} | {c['mc_metrics']}")

    lines.append("\n" + "=" * 95)
    lines.append("SUMMARY TABLE")
    lines.append("=" * 95)
    header = f"{'Case ID':<22} | {'Scenario':<35} | {'MM Met?':<7} | {'MC Met?':<7}"
    lines.append(header)
    lines.append("-" * 95)
    for c in cases:
        lines.append(f"{c['id']:<22} | {c['scenario']:<35} | {c['mm_ok']:<7} | {c['mc_ok']:<7}")

    output_text = "\n".join(lines)
    print(output_text)

    with open("fullcasesOutput.txt", "w", encoding="utf-8") as f:
        f.write(output_text + "\n")


if __name__ == '__main__':
    main()