from agent import Agent

class Player(Agent):
    def __init__(self, name="Player"):
        super().__init__(name)

    def Play(self, board):
        print("\nCurrent Board State:")
        print(board)
        print(f"Player '{board.current_player}' to move. Valid columns: {list(board.valid_columns)}")

        while True:
            try:
                user_input = input("Choose column (0-6): ").strip()
                col = int(user_input)
                if col in board.valid_columns:
                    return col
                print(f"Column {col} is full or out of bounds. Valid columns are: {list(board.valid_columns)}")
            except ValueError:
                print("Invalid input. Please enter an integer between 0 and 6.")