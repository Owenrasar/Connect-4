
import time
from board import Board


class Game:
    def __init__(
        self,
        agent1,
        agent2,
        rand_start_agent=None,
        rand_start_turns=0,
        show_term=False
    ):
        self.agent1 = agent1  # Player1 is 'X'
        self.agent2 = agent2  # Player2 is 'O'

        self.rand_start_agent = rand_start_agent
        self.rand_start_turns = rand_start_turns
        self.show_term = show_term

    def play(self):
        board = Board()

        agent_times = {'X': 0.0, 'O': 0.0}
        agent_turns = {'X': 0, 'O': 0}

        if self.show_term:
            print("\nInitial Board:")
            print(board)

        while board.terminal_state == 'no':

            p_symbol = board.current_player

            # Identify the original agent for the current player.
            current_agent = (
                self.agent1 if p_symbol == 'X' else self.agent2
            )

            # Use Random during the opening turns for BOTH players.
            if (
                self.rand_start_agent is not None
                and agent_turns[p_symbol] < self.rand_start_turns
            ):
                current_agent = self.rand_start_agent

            start_t = time.perf_counter()
            col = current_agent.Play(board)
            elapsed = time.perf_counter() - start_t

            agent_times[p_symbol] += elapsed

            if col not in board.valid_columns:
                raise ValueError(
                    f"{current_agent.name} returned {col}. "
                    f"Valid columns: {board.valid_columns}. "
                    f"Turn: {board.turn_number}. "
                    f"Terminal state: {board.terminal_state}"
                )

            agent_turns[p_symbol] += 1

            board = board.ProgressPlay(col)

            if self.show_term:
                print(f"\nAgent '{current_agent.name}' Player {p_symbol} played column {col}:")
                print(board)

        if self.show_term:
            print(f"\nGame Over: {board.terminal_state}")
            print("=" * 30)

        return {
            'terminal_state': board.terminal_state,
            'total_turns': board.turn_number - 1,
            'times': agent_times,
            'turns': agent_turns,
            'final_board': board
        }
