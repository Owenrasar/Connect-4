class Agent:
    def __init__(self, name="Agent"):
        self.name = name

    def Play(self, board):
        raise NotImplementedError("Play was attempted on blank Agent shell, not actual agent")