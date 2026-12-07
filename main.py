import sys
import os
from board import Board
from game import Game
from playerAgent import Player
from randomAgent import RandomAgent
from greedyDAgent import GreedyD
from greedySAgent import GreedyS
from minimaxAgent import MinimaxAgent
from monteCarloAgent import MonteCarloAgent

KNOWN_AGENTS = {'player', 'random', 'greedyd', 'greedys', 'minimax', 'montecarlo', 'mcts'}


def parse_seeds(seed_arg, game_amount):
    if seed_arg is None:
        return None

    if os.path.exists(seed_arg):
        with open(seed_arg, 'r') as f:
            lines = [line.strip() for line in f if line.strip()]

        if not lines:
            raise ValueError(f"Seed file '{seed_arg}' is empty.")

        seeds = []
        for line in lines:
            try:
                seeds.append(int(line))
            except ValueError:
                seeds.append(line)

        return [seeds[i % len(seeds)] for i in range(game_amount)]

    try:
        val = int(seed_arg)
        return [val + i for i in range(game_amount)]
    except ValueError:
        return [f"{seed_arg}_{i}" for i in range(game_amount)]


def create_agent(agent_name):
    name_clean = agent_name.strip().lower()

    if name_clean == 'player':
        return Player("Player")
    elif name_clean == 'random':
        return RandomAgent("Random")
    elif name_clean == 'greedyd':
        return GreedyD("GreedyD")
    elif name_clean == 'greedys':
        return GreedyS("GreedyS")
    elif name_clean == 'minimax':
        return MinimaxAgent("Minimax", max_depth=6, time_budget=0.5)
    elif name_clean in ('montecarlo', 'mcts'):
        return MonteCarloAgent("MonteCarlo", max_simulations=2500, time_budget=0.5)
    else:
        raise ValueError(
            f"Unknown agent type: '{agent_name}'. "
            f"Valid options: {list(KNOWN_AGENTS)}"
        )


def parse_cli_args(args):
    if args and args[0].lower() == 'play':
        args = args[1:]

    # Extract showGames wherever it appears.
    show_term = any(arg.lower() == 'showgames' for arg in args)

    if sum(arg.lower() == 'showgames' for arg in args) > 1:
        raise ValueError("showgames can only be specified once.")

    args = [
        arg for arg in args
        if arg.lower() != 'showgames'
    ]

    # Extract optional randStart section.
    rand_start_seed = None
    rand_start_turns = 0

    rand_indices = [
        i for i, arg in enumerate(args)
        if arg.lower() == 'randstart'
    ]

    if len(rand_indices) > 1:
        raise ValueError("randStart can only be specified once.")

    if rand_indices:
        rand_idx = rand_indices[0]

        original_args = args[:rand_idx]
        rand_args = args[rand_idx + 1:]

        if len(rand_args) == 1:
            # randStart <turns>
            rand_start_turns = int(rand_args[0])

        elif len(rand_args) == 2:
            # randStart <seed> <turns>
            rand_start_seed = rand_args[0]
            rand_start_turns = int(rand_args[1])

        else:
            raise ValueError(
                "Invalid randStart syntax. "
                "Use: randStart [seed] turns"
            )

        if rand_start_turns < 0:
            raise ValueError("randStart turns cannot be negative.")

    else:
        original_args = args

    # Parse original arguments.
    if len(original_args) < 3:
        raise ValueError("Insufficient arguments provided.")

    idx = 0

    # Agent 1
    agent1_name = original_args[idx]
    idx += 1

    # Optional Agent 1 seed
    if (
        idx < len(original_args)
        and original_args[idx].lower() not in KNOWN_AGENTS
    ):
        seed1_arg = original_args[idx]
        idx += 1
    else:
        seed1_arg = None

    # Agent 2
    if idx >= len(original_args):
        raise ValueError("Missing second agent.")

    agent2_name = original_args[idx]
    idx += 1

    remaining = original_args[idx:]

    if len(remaining) == 2:
        seed2_arg = remaining[0]
        game_amount = int(remaining[1])

    elif len(remaining) == 1:
        seed2_arg = None
        game_amount = int(remaining[0])

    else:
        raise ValueError(
            "Invalid argument count for game amount and seeds."
        )

    if game_amount <= 0:
        raise ValueError("Game amount must be greater than zero.")

    if agent1_name.lower() not in KNOWN_AGENTS:
        raise ValueError(f"Unknown agent: {agent1_name}")

    if agent2_name.lower() not in KNOWN_AGENTS:
        raise ValueError(f"Unknown agent: {agent2_name}")

    return (
        agent1_name,
        seed1_arg,
        agent2_name,
        seed2_arg,
        game_amount,
        rand_start_seed,
        rand_start_turns,
        show_term
    )


def run_simulation(
    agent1_name,
    seed1_arg,
    agent2_name,
    seed2_arg,
    game_amount,
    rand_start_seed=None,
    rand_start_turns=0,
    show_term=False
):
    seeds1 = parse_seeds(seed1_arg, game_amount)
    seeds2 = parse_seeds(seed2_arg, game_amount)
    rand_start_seeds = parse_seeds(rand_start_seed, game_amount)

    metrics = {
        'Agent1': {
            'wins': 0,
            'losses': 0,
            'ties': 0,
            'total_time': 0.0,
            'total_moves': 0,
            'win_turns': [],
            'loss_turns': []
        },
        'Agent2': {
            'wins': 0,
            'losses': 0,
            'ties': 0,
            'total_time': 0.0,
            'total_moves': 0,
            'win_turns': [],
            'loss_turns': []
        }
    }

    agent1 = create_agent(agent1_name)
    agent2 = create_agent(agent2_name)

    is_random1 = isinstance(agent1, RandomAgent)
    is_random2 = isinstance(agent2, RandomAgent)
    is_mcts1 = isinstance(agent1, MonteCarloAgent)
    is_mcts2 = isinstance(agent2, MonteCarloAgent)

    for g in range(game_amount):

        if show_term:
            print(f"\n\nGAME {g + 1}/{game_amount}")
            print("=" * 40)

        if is_random1 or is_mcts1:
            agent1.set_seed_for_game(
                seeds1[g] if seeds1 is not None else None
            )

        if is_random2 or is_mcts2:
            agent2.set_seed_for_game(
                seeds2[g] if seeds2 is not None else None
            )

        rand_start_agent = None

        if rand_start_turns > 0:
            rand_start_agent = RandomAgent("Random Start")

            rand_start_agent.set_seed_for_game(
                rand_start_seeds[g]
                if rand_start_seeds is not None
                else None
            )

        game = Game(
            agent1,
            agent2,
            rand_start_agent=rand_start_agent,
            rand_start_turns=rand_start_turns,
            show_term=show_term
        )

        res = game.play()

        metrics['Agent1']['total_time'] += res['times']['X']
        metrics['Agent2']['total_time'] += res['times']['O']

        metrics['Agent1']['total_moves'] += res['turns']['X']
        metrics['Agent2']['total_moves'] += res['turns']['O']

        term = res['terminal_state']
        turns = res['total_turns']

        if term == 'winX':
            metrics['Agent1']['wins'] += 1
            metrics['Agent1']['win_turns'].append(turns)

            metrics['Agent2']['losses'] += 1
            metrics['Agent2']['loss_turns'].append(turns)

        elif term == 'winO':
            metrics['Agent2']['wins'] += 1
            metrics['Agent2']['win_turns'].append(turns)

            metrics['Agent1']['losses'] += 1
            metrics['Agent1']['loss_turns'].append(turns)

        else:
            metrics['Agent1']['ties'] += 1
            metrics['Agent2']['ties'] += 1

    print_metrics(
        "Agent 1", agent1_name, metrics['Agent1'], game_amount
    )

    if is_random1 and seed1_arg is None:
        print("Seeds used by Agent 1:")
        for s in agent1.used_seeds:
            print(s)

    print("\n" + "=" * 40 + "\n")

    print_metrics(
        "Agent 2", agent2_name, metrics['Agent2'], game_amount
    )

    if is_random2 and seed2_arg is None:
        print("Seeds used by Agent 2:")
        for s in agent2.used_seeds:
            print(s)


def print_metrics(label, name, data, total_games):
    win_pct = (data['wins'] / total_games) * 100
    tie_pct = (data['ties'] / total_games) * 100
    loss_pct = (data['losses'] / total_games) * 100

    avg_move_runtime = (
        data['total_time'] / data['total_moves']
        if data['total_moves'] > 0 else 0.0
    )

    avg_win_turns = (
        sum(data['win_turns']) / len(data['win_turns'])
        if data['win_turns'] else 0.0
    )

    avg_loss_turns = (
        sum(data['loss_turns']) / len(data['loss_turns'])
        if data['loss_turns'] else 0.0
    )

    print(f"--{label} Metrics--")
    print(f"Agent: {name}")
    print(f"Win%: {win_pct:.2f}%")
    print(f"Tie%: {tie_pct:.2f}%")
    print(f"Loss%: {loss_pct:.2f}%")
    print(f"Avg runtime under this agent (per move): {avg_move_runtime:.5f}s")
    print(f"Avg turns to win: {avg_win_turns:.2f}")
    print(f"Avg turns to lose: {avg_loss_turns:.2f}")


if __name__ == '__main__':
    try:
        (
            a1,
            s1,
            a2,
            s2,
            amount,
            rand_seed,
            rand_turns,
            show_term
        ) = parse_cli_args(sys.argv[1:])

        run_simulation(
            a1,
            s1,
            a2,
            s2,
            amount,
            rand_seed,
            rand_turns,
            show_term
        )

    except Exception as e:
        print(f"Error: {e}")

        print("\nValid execution syntax examples:")
        print("  python main.py play Random GreedyS 10")
        print("  python main.py play Random seeds10.txt GreedyD 10")
        print("  python main.py play Random Random 1 10")
        print("  python main.py play GreedyS GreedyD 10 randStart 2")
        print("  python main.py play GreedyS GreedyD 10 randStart seeds10.txt 2")
        print("  python main.py play GreedyS GreedyD 10 showGames")
        print("  python main.py play GreedyS GreedyD 10 randStart seeds10.txt 2 showGames")