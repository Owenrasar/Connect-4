class Board:
    ROWS = 6
    COLS = 7

    def __init__(self, grid=None, current_player='X', turn_number=1, terminal_state='no'):
        if grid is None: #grid is blank, make it 7x6, all *s
            self.grid = tuple(tuple('*' for _ in range(Board.COLS)) for _ in range(Board.ROWS))
        else: #make given grid into a board
            self.grid = tuple(tuple(row) for row in grid)

        self.current_player = current_player
        self.turn_number = turn_number
        self.valid_columns = tuple(c for c in range(Board.COLS) if self.grid[0][c] == '*')
        self.terminal_state = terminal_state

    def ProgressPlay(self, col):
        if col not in self.valid_columns:
            raise ValueError(f"Column {col} is not valid. Valid options: {self.valid_columns}")

        # Find how far down the piece goes
        target_row = -1
        for r in range(Board.ROWS - 1, -1, -1):
            if self.grid[r][col] == '*':
                target_row = r
                break

        # new grid with the piece in it
        new_grid = [list(row) for row in self.grid]
        new_grid[target_row][col] = self.current_player

        # Determine terminality
        piece = self.current_player
        if self._check_win(new_grid, target_row, col, piece):
            terminal = 'winX' if piece == 'X' else 'winO'
        elif self.turn_number == 42:
            terminal = 'draw'
        else:
            terminal = 'no'

        next_player = 'O' if self.current_player == 'X' else 'X'
        return Board(grid=new_grid, current_player=next_player, turn_number=self.turn_number + 1, terminal_state=terminal)

    def _check_win(self, grid, r, c, piece):
        directions = [(0, 1), (1, 0), (1, 1), (1, -1)]
        for dr, dc in directions:
            count = 1
            # Check forward direction
            nr, nc = r + dr, c + dc
            while 0 <= nr < Board.ROWS and 0 <= nc < Board.COLS and grid[nr][nc] == piece:
                count += 1
                nr += dr
                nc += dc
            # Check backward direction
            nr, nc = r - dr, c - dc
            while 0 <= nr < Board.ROWS and 0 <= nc < Board.COLS and grid[nr][nc] == piece:
                count += 1
                nr -= dr
                nc -= dc
            if count >= 4:
                return True
        return False

    def __str__(self):
        rows_str = ["| " + " ".join(row) + " |" for row in self.grid]
        rows_str.append("  " + " ".join(str(i) for i in range(Board.COLS)))
        return "\n".join(rows_str)