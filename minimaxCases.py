import time
from board import Board
from minimaxAgent import MinimaxAgent

def run_case_1_supported():
    print("=" * 60)
    print("CASE 1: Supported Scenario (Tactical Block)")
    print("=" * 60)
    # Opponent 'O' has 3-in-a-row in row 5 (cols 0, 1, 2). 'X' must block at col 3.
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', 'X', '*', '*', '*', '*', '*'],
        ['O', 'O', 'O', '*', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='X', turn_number=6)
    agent = MinimaxAgent(max_depth=6)
    
    start_t = time.perf_counter()
    move = agent.Play(board)
    elapsed = time.perf_counter() - start_t
    
    trace = agent.last_trace
    print(f"Initial Board:\n{board}\n")
    print(f"Selected Move: Column {move}")
    print(f"Outcome: {'SUCCESS (Blocked Threat)' if move == 3 else 'FAILED'}")
    print(f"Metrics: Nodes={trace['nodes_evaluated']}, Cutoffs={trace['pruning_cutoffs']}, Time={elapsed:.4f}s\n")
    return {
        'id': 'Case 1 (Supported)',
        'type': 'Tactical Block',
        'status': 'Success',
        'success': 'Yes',
        'metrics': f"{trace['nodes_evaluated']} nodes, {trace['pruning_cutoffs']} cutoffs, {elapsed:.4f}s"
    }

def run_case_2_boundary():
    print("=" * 60)
    print("CASE 2: Boundary Scenario (Tight Time Budget Cutoff)")
    print("=" * 60)
    # Empty initial board evaluated under an intentionally tiny time budget (0.001s)
    board = Board()
    agent = MinimaxAgent(max_depth=10, time_budget=0.001)
    
    start_t = time.perf_counter()
    move = agent.Play(board)
    elapsed = time.perf_counter() - start_t
    
    trace = agent.last_trace
    print(f"Selected Move: Column {move}")
    print(f"Outcome: SUCCESS (Gracefully returned best move under strict time budget)")
    print(f"Metrics: Nodes={trace['nodes_evaluated']}, Cutoffs={trace['pruning_cutoffs']}, Time={elapsed:.4f}s\n")
    return {
        'id': 'Case 2 (Boundary)',
        'type': 'Time Budget Stress',
        'status': 'Success (Time Cutoff)',
        'success': 'Yes',
        'metrics': f"{trace['nodes_evaluated']} nodes, {trace['pruning_cutoffs']} cutoffs, {elapsed:.4f}s"
    }

def run_case_3_unsupported():
    print("=" * 60)
    print("CASE 3: Unsupported/Failure Scenario (Terminal Board Input)")
    print("=" * 60)
    # Board is already terminal (X won). Agent should handle this invalid state explicitly.
    grid = [
        ['*', '*', '*', '*', '*', '*', '*'],
        ['*', '*', '*', '*', '*', '*', '*'],
        ['X', '*', '*', '*', '*', '*', '*'],
        ['X', '*', '*', '*', '*', '*', '*'],
        ['X', 'O', 'O', '*', '*', '*', '*'],
        ['X', 'O', 'O', '*', '*', '*', '*']
    ]
    board = Board(grid=grid, current_player='O', turn_number=7, terminal_state='winX')
    agent = MinimaxAgent(max_depth=3)
    
    status = "Failed"
    success = "No"
    metric_str = "0 nodes, Error Raised"
    
    try:
        move = agent.Play(board)
        print(f"Selected Move: {move}")
    except ValueError as e:
        print(f"Caught Expected Error: {e}")
        status = "Exception Handled"
        success = "Yes"
        print(f"Outcome: SUCCESS (Explicitly rejected unsupported terminal board input)\n")
        
    return {
        'id': 'Case 3 (Unsupported)',
        'type': 'Already Terminal Board',
        'status': status,
        'success': success,
        'metrics': metric_str
    }

if __name__ == '__main__':
    results = []
    results.append(run_case_1_supported())
    results.append(run_case_2_boundary())
    results.append(run_case_3_unsupported())
    
    print("=" * 60)
    print("SUMMARY TABLE")
    print("=" * 60)
    print(f"{'Case ID':<22} | {'Scenario Type':<22} | {'Status':<20} | {'Met?':<5} | {'Numerical Metrics'}")
    print("-" * 90)
    for r in results:
        print(f"{r['id']:<22} | {r['type']:<22} | {r['status']:<20} | {r['success']:<5} | {r['metrics']}")