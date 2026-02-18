class Agent:
    def __init__(self):
        self.algorithm_steps = []
    
    def get_chosen_column(self, board, max_depth):
        """
        Apstraktna metoda – konkretni agenti (npr. minimax ili negascout) implementiraju ovu funkciju.
        """
        raise NotImplementedError

    def _evaluate_window(self, window, player):
         raise NotImplementedError

    def evaluate_position(self, board, player):
         raise NotImplementedError

    def _get_next_free_row(self, board, col):
        """Vraća prvi slobodan red u datoj koloni."""
        for row in range(5, -1, -1):
            if board[row][col] == 0:
                return row
        return -1

    def _is_valid_location(self, board, col):
        """Proverava da li je potez u datoj koloni validan (da li postoji slobodan prostor)."""
        return board[0][col] == 0

    def _get_valid_locations(self, board):
        """Vraća listu kolona u kojima je moguće odigrati potez."""
        return [col for col in range(7) if self._is_valid_location(board, col)]

    def _winning_move(self, board, player):
        """Proverava da li je igrač pobedio (horizontalno, vertikalno, dijagonalno)."""
        # Horizontalna provera
        for row in range(6):
            for col in range(7 - 3):
                if all(board[row][col+i] == player for i in range(4)):
                    return True
        # Vertikalna provera
        for col in range(7):
            for row in range(6 - 3):
                if all(board[row+i][col] == player for i in range(4)):
                    return True
        # Dijagonala (pozitivno nagnuta)
        for row in range(6 - 3):
            for col in range(7 - 3):
                if all(board[row+i][col+i] == player for i in range(4)):
                    return True
        # Dijagonala (negativno nagnuta)
        for row in range(3, 6):
            for col in range(7 - 3):
                if all(board[row-i][col+i] == player for i in range(4)):
                    return True
        return False

    def _drop_piece(self, board, col, player):
        """“Spušta” žeton u zadatu kolonu – postavlja ga na najniži prazan red."""
        row = self._get_next_free_row(board, col)
        if row != -1:
            board[row][col] = player
            return True, row
        return False, -1

    def _copy_board(self, board):
        """Pravi duboku kopiju table."""
        return [row[:] for row in board]

    def add_step(self, step_type, message, column=None, score=None):
        """Dodaje zapis (korak) u log algoritma – koristan za debagovanje ili prikaz poteza."""
        step = {'step': step_type, 'message': message}
        if column is not None:
            step['column'] = column
        if score is not None:
            step['score'] = score
        self.algorithm_steps.append(step)