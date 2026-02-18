from . import Agent

class MinimaxABAgent(Agent):
    def __init__(self):
        super().__init__()
        self.nodes_evaluated = 0
        self.transposition_table = {}  # Transpozicijska tablica za keširanje evaluacija
        # Težinske vrijednosti
        self.weights = {
            "win_sequence": 100000,
            "three_in_row": 2000,
            "two_in_row": 500,
            "block_opponent": 2500,      # Penalizacija za protivnikovu prijetnju od 3 u nizu
            "block_two_in_row": 100,     # Penalizacija za protivnikove dvije u nizu
            "center_control": 20,
            # Dodatne vrijednosti za kolone – centralne su vrednije
            "column_0": 10,
            "column_1": 20,
            "column_2": 30,
            "column_3": 40,
            "column_4": 30,
            "column_5": 20,
            "column_6": 10
        }
        
    def get_chosen_column(self, board, max_depth, player):
        """
        Odabir poteza koristeći minimax algoritam sa Alpha-Beta odsecanjem.
        Parametar `player` označava igrača kojeg agent zastupa.
        """
        self.algorithm_steps = []
        self.transposition_table.clear()  # Resetiramo keš za svaki potez
        valid_moves = self._get_valid_locations(board)
        valid_moves.sort(key=lambda x: abs(3 - x))  # Potezi bliži centru imaju prioritet

        best_score = float('-inf')
        best_col = valid_moves[0]
        alpha = float('-inf')
        beta = float('inf')

        self.add_step('start', "Pokretanje Minimax algoritma sa Alpha-Beta odsecanjem.")

        for col in valid_moves:
            self.add_step('explore', f"Istraživanje poteza: Kolona {col}.", col)
            temp_board = self._copy_board(board)
            # Koristimo proslijeđenu vrijednost `player`
            success, _ = self._drop_piece(temp_board, col, player)
            if success:
                score = self._minimax(temp_board, max_depth - 1, alpha, beta, False, col, player)
                self.add_step('evaluate', f"Procena poteza za kolonu {col}: {score}.", col, score)
                if score > best_score:
                    best_score = score
                    best_col = col
                    self.add_step('best', f"Novi najbolji potez: Kolona {col}, Vrednost: {score}.", col, score)
                alpha = max(alpha, best_score)
                if alpha >= beta:
                    self.add_step('prune', f"Alpha-Beta odsecanje za kolonu {col} (alpha: {alpha}, beta: {beta}).", col)
                    break

        self.add_step('end', f"Algoritam završen. Najbolji potez: Kolona {best_col}. Evaluirano čvorova: {self.nodes_evaluated}.", best_col)
        return best_col, self.algorithm_steps

    def _minimax(self, board, depth, alpha, beta, maximizing_player, col=None, agent_player=None):
        """
        Minimax algoritam sa Alpha-Beta odsecanjem.
        Parametar `agent_player` predstavlja igrača kojeg agent zastupa.
        """
        self.nodes_evaluated += 1

        state_key = (self._board_to_tuple(board), depth, maximizing_player, agent_player)
        if state_key in self.transposition_table:
            return self.transposition_table[state_key]

        valid_moves = self._get_valid_locations(board)
        is_terminal = (self._winning_move(board, agent_player) or 
                       self._winning_move(board, 3 - agent_player) or 
                       len(valid_moves) == 0)
        if depth == 0 or is_terminal:
            if is_terminal:
                if self._winning_move(board, agent_player):
                    value = self.weights["win_sequence"]
                    self.transposition_table[state_key] = value
                    return value
                elif self._winning_move(board, 3 - agent_player):
                    value = -self.weights["win_sequence"]
                    self.transposition_table[state_key] = value
                    return value
                else:
                    self.transposition_table[state_key] = 0
                    return 0
            evaluation = self.evaluate_position(board, agent_player)
            self.add_step('terminal' if depth == 0 else 'end_game', f"Procena pozicije na dubini {depth}: {evaluation}.", col, evaluation)
            self.transposition_table[state_key] = evaluation
            return evaluation

        if maximizing_player:
            value = float('-inf')
            for move in valid_moves:
                temp_board = self._copy_board(board)
                success, _ = self._drop_piece(temp_board, move, agent_player)
                if success:
                    self.add_step('max_explore', f"Maksimizirajući igrač istražuje kolonu {move} na dubini {depth}.", move)
                    new_score = self._minimax(temp_board, depth - 1, alpha, beta, False, move, agent_player)
                    value = max(value, new_score)
                    alpha = max(alpha, value)
                    self.add_step('max_update', f"Ažurirana vrednost za kolonu {move}: {value} (alpha: {alpha}, beta: {beta}).", move, value)
                    if alpha >= beta:
                        self.add_step('max_prune', f"Alpha-Beta odsecanje za kolonu {move} na dubini {depth} (alpha: {alpha}, beta: {beta}).", move)
                        break
            self.transposition_table[state_key] = value
            return value
        else:
            value = float('inf')
            for move in valid_moves:
                temp_board = self._copy_board(board)
                success, _ = self._drop_piece(temp_board, move, 3 - agent_player)
                if success:
                    self.add_step('min_explore', f"Minimizirajući igrač istražuje kolonu {move} na dubini {depth}.", move)
                    new_score = self._minimax(temp_board, depth - 1, alpha, beta, True, move, agent_player)
                    value = min(value, new_score)
                    beta = min(beta, value)
                    self.add_step('min_update', f"Ažurirana vrednost za kolonu {move}: {value} (alpha: {alpha}, beta: {beta}).", move, value)
                    if alpha >= beta:
                        self.add_step('min_prune', f"Alpha-Beta odsecanje za kolonu {move} na dubini {depth} (alpha: {alpha}, beta: {beta}).", move)
                        break
            self.transposition_table[state_key] = value
            return value

    def _evaluate_window(self, window, player):
        """Evaluira jedan prozor (niz od 4 polja) za zadanog igrača."""
        score = 0
        opponent = 3 - player
        if window.count(player) == 4:
            score += self.weights["win_sequence"]
        elif window.count(player) == 3 and window.count(0) == 1:
            score += self.weights["three_in_row"]
        elif window.count(player) == 2 and window.count(0) == 2:
            score += self.weights["two_in_row"]
        if window.count(opponent) == 3 and window.count(0) == 1:
            score -= self.weights["block_opponent"]
        elif window.count(opponent) == 2 and window.count(0) == 2:
            score -= self.weights["block_two_in_row"]
        return score

    def evaluate_position(self, board, player):
        """
        Evaluacija pozicije s naglaskom na kontrolu centra i potencijalne linije.
        Evaluacija se vrši iz perspektive `player` (agent_player).
        """
        score = 0
        opponent = 3 - player
        center_array = [board[row][3] for row in range(6)]
        score += center_array.count(player) * self.weights["center_control"]
        score -= center_array.count(opponent) * self.weights["center_control"]

        for row in range(6):
            for col in range(7 - 3):
                window = board[row][col:col+4]
                score += self._evaluate_window(window, player)
        for col in range(7):
            for row in range(6 - 3):
                window = [board[row+i][col] for i in range(4)]
                score += self._evaluate_window(window, player)
        for row in range(6 - 3):
            for col in range(7 - 3):
                window = [board[row+i][col+i] for i in range(4)]
                score += self._evaluate_window(window, player)
        for row in range(3, 6):
            for col in range(7 - 3):
                window = [board[row-i][col+i] for i in range(4)]
                score += self._evaluate_window(window, player)
        return score

    def _board_to_tuple(self, board):
        return tuple(tuple(row) for row in board)