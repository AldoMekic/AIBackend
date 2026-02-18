from . import Agent

class NegascoutAgent(Agent):
    def __init__(self):
        super().__init__()
        self.nodes_evaluated = 0
        self.transposition_table = {}  # Za keširanje evaluacija
        self.weights = {
            "win_sequence": 100000,
            "three_in_row": 2000,
            "two_in_row": 500,
            "block_opponent": 2500,
            "block_two_in_row": 100,
            "center_control": 20,
            "column_0": 10,
            "column_1": 20,
            "column_2": 30,
            "column_3": 40,
            "column_4": 30,
            "column_5": 20,
            "column_6": 10
        }

    def get_chosen_column(self, board, max_depth, player):
        self.algorithm_steps = []
        self.transposition_table.clear()
        valid_moves = self._get_valid_locations(board)
        valid_moves.sort(key=lambda x: abs(3 - x))
        self.add_step('start', "Pokretanje Negascout algoritma (Principal Variation Search).")
        best_score = float('-inf')
        best_col = valid_moves[0]
        alpha = float('-inf')
        beta = float('inf')
        
        # Prva puna pretraga za prvi potez
        first_move = valid_moves[0]
        temp_board = self._copy_board(board)
        success, _ = self._drop_piece(temp_board, first_move, player)
        if success:
            self.add_step('first_search', f"Prva puna pretraga za kolonu {first_move}.", first_move)
            score = -self._negascout(temp_board, max_depth - 1, -beta, -alpha, False, player)
            self.add_step('evaluate', f"Rezultat za kolonu {first_move}: {score}.", first_move, score)
            best_score = score
            best_col = first_move
            alpha = score
        
        for col in valid_moves[1:]:
            if alpha < beta:
                temp_board = self._copy_board(board)
                success, _ = self._drop_piece(temp_board, col, player)
                if success:
                    self.add_step('zero_window', f"Nula-prozor pretraga za kolonu {col}.", col)
                    score = -self._negascout(temp_board, max_depth - 1, -alpha - 1, -alpha, False, player)
                    if alpha < score < beta:
                        self.add_step('recheck', f"Prozor obećava za kolonu {col}, vrši se puna pretraga.", col)
                        score = -self._negascout(temp_board, max_depth - 1, -beta, -score, False, player)
                    self.add_step('evaluate', f"Rezultat za kolonu {col}: {score}.", col, score)
                    if score > best_score:
                        best_score = score
                        best_col = col
                        self.add_step('best', f"Novi najbolji potez: Kolona {col}, Rezultat: {score}.", col, score)
                    alpha = max(alpha, score)
        
        self.add_step('end', f"Algoritam završen. Najbolji potez: Kolona {best_col}. Ukupno evaluiranih čvorova: {self.nodes_evaluated}.")
        return best_col, self.algorithm_steps

    def _negascout(self, board, depth, alpha, beta, maximizing_player, agent_player):
        self.nodes_evaluated += 1
        
        state_key = (self._board_to_tuple(board), depth, maximizing_player, agent_player)
        if state_key in self.transposition_table:
            return self.transposition_table[state_key]
        
        is_terminal = (self._winning_move(board, agent_player) or 
                       self._winning_move(board, 3 - agent_player) or 
                       len(self._get_valid_locations(board)) == 0)
        if depth == 0 or is_terminal:
            if is_terminal:
                if self._winning_move(board, agent_player):
                    value = self.weights["win_sequence"] if maximizing_player else -self.weights["win_sequence"]
                    self.transposition_table[state_key] = value
                    return value
                elif self._winning_move(board, 3 - agent_player):
                    value = -self.weights["win_sequence"] if maximizing_player else self.weights["win_sequence"]
                    self.transposition_table[state_key] = value
                    return value
                else:
                    self.transposition_table[state_key] = 0
                    return 0
            else:
                eval_value = self.evaluate_position(board, agent_player)
                self.transposition_table[state_key] = eval_value
                return eval_value
        
        valid_moves = self._get_valid_locations(board)
        valid_moves.sort(key=lambda x: abs(3 - x))
        best_score = float('-inf')
        b = beta
        
        for i, col in enumerate(valid_moves):
            temp_board = self._copy_board(board)
            current_move_player = agent_player if maximizing_player else (3 - agent_player)
            success, _ = self._drop_piece(temp_board, col, current_move_player)
            if success:
                if i == 0:
                    score = -self._negascout(temp_board, depth - 1, -beta, -alpha, not maximizing_player, agent_player)
                else:
                    score = -self._negascout(temp_board, depth - 1, -b, -alpha, not maximizing_player, agent_player)
                    if alpha < score < beta:
                        score = -self._negascout(temp_board, depth - 1, -beta, -score, not maximizing_player, agent_player)
                best_score = max(best_score, score)
                alpha = max(alpha, score)
                if alpha >= beta:
                    break
                b = alpha + 1
        self.transposition_table[state_key] = best_score
        return best_score

    def evaluate_position(self, board, player):
        score = 0
        opponent = 3 - player
        center_array = [board[r][3] for r in range(6)]
        score += center_array.count(player) * self.weights["center_control"]
        score -= center_array.count(opponent) * self.weights["center_control"]
        
        for r in range(6):
            row_array = board[r]
            for c in range(7 - 3):
                window = row_array[c:c+4]
                score += self._evaluate_window(window, player)
        for c in range(7):
            col_array = [board[r][c] for r in range(6)]
            for r in range(6 - 3):
                window = col_array[r:r+4]
                score += self._evaluate_window(window, player)
        for r in range(6 - 3):
            for c in range(7 - 3):
                window = [board[r+i][c+i] for i in range(4)]
                score += self._evaluate_window(window, player)
        for r in range(3, 6):
            for c in range(7 - 3):
                window = [board[r-i][c+i] for i in range(4)]
                score += self._evaluate_window(window, player)
        
        return score

    def _evaluate_window(self, window, player):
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

    def _board_to_tuple(self, board):
        return tuple(tuple(row) for row in board)
