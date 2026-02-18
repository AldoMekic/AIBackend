from django.db import models
import json

class Connect4Game(models.Model):
    GAME_TYPES = (
        ('HH', 'Human vs Human'),
        ('HC', 'Human vs Computer'),
        ('CC', 'Computer vs Computer')
    )
    
    DIFFICULTY_LEVELS = (
        ('EASY', 'Easy'),
        ('MEDIUM', 'Medium'),
        ('EXPERT', 'Expert')
    )
    
    # Osnovni atributi igre
    game_type = models.CharField(max_length=2, choices=GAME_TYPES)
    difficulty = models.CharField(max_length=6, choices=DIFFICULTY_LEVELS)
    current_state = models.TextField(default='[]')  # JSON string za istoriju poteza
    board_state = models.TextField(default='[]')    # JSON string za trenutno stanje table
    current_player = models.IntegerField(default=1)  # 1 ili 2
    is_finished = models.BooleanField(default=False)
    winner = models.IntegerField(null=True, blank=True)
    created_at = models.DateTimeField(auto_now_add=True)
    max_depth = models.IntegerField(default=4)     # Dubina za AI algoritme
    step_mode = models.BooleanField(default=False)  # Za režim korak po korak
    
    def initialize_board(self):
        """Inicijalizuje praznu tablu"""
        self.board_state = json.dumps([[0 for _ in range(7)] for _ in range(6)])
        self.current_state = json.dumps([])
        self.save()
    
    def get_board(self):
        """Vraća trenutno stanje table kao Python listu"""
        return json.loads(self.board_state)
    
    def get_move_history(self):
        """Vraća istoriju poteza"""
        return json.loads(self.current_state)
    
    def is_valid_move(self, column):
        """Proverava da li je potez validan"""
        if not (0 <= column <= 6):
            return False
        board = self.get_board()
        return board[0][column] == 0  # Proverava da li je najviše polje u koloni prazno
    
    def get_next_free_row(self, column):
        """Nalazi prvi slobodan red u koloni"""
        board = self.get_board()
        for row in range(5, -1, -1):  # Pretraga od dna prema vrhu
            if board[row][column] == 0:
                return row
        return -1
    
    def check_winner(self, row, column):
        """Proverava da li je trenutni potez pobednički"""
        board = self.get_board()
        player = board[row][column]
        directions = [
            [(0, 1)],  # Horizontalno
            [(1, 0)],  # Vertikalno
            [(1, 1)],  # Dijagonala \
            [(1, -1)]  # Dijagonala /
        ]
        
        for direction in directions:
            count = 1
            dr, dc = direction[0]
            
            # Provera u oba smera
            for factor in [1, -1]:
                r, c = row + dr * factor, column + dc * factor
                while (0 <= r < 6 and 0 <= c < 7 and 
                       board[r][c] == player):
                    count += 1
                    if count >= 4:
                        return True
                    r, c = r + dr * factor, c + dc * factor
                    
        return False
    
    def make_move(self, column):
        """Izvršava potez u zadatoj koloni"""
        if self.is_finished:
            return False, "Game is already finished"
            
        if not self.is_valid_move(column):
            return False, "Invalid move"
        
        row = self.get_next_free_row(column)
        if row == -1:
            return False, "Column is full"
            
        # Ažuriranje stanja table
        board = self.get_board()
        board[row][column] = self.current_player
        self.board_state = json.dumps(board)
        
        # Ažuriranje istorije poteza
        move_history = self.get_move_history()
        move_history.append(column)
        self.current_state = json.dumps(move_history)
        
        # Provera da li je potez pobednički
        if self.check_winner(row, column):
            self.is_finished = True
            self.winner = self.current_player
            self.save()
            return True, "Winner found"
            
        # Provera da li je nerešeno
        if len(move_history) == 42:  # 6x7 tabla je puna
            self.is_finished = True
            self.save()
            return True, "Draw"
            
        # Promena igrača
        self.current_player = 3 - self.current_player  # Menja između 1 i 2
        self.save()
        return True, "Move successful"
    
    def load_from_file(self, moves):
        """Učitava stanje igre iz niza poteza"""
        self.initialize_board()
        try:
            for move in moves:
                success, message = self.make_move(int(move))
                if not success:
                    return False, f"Error making move {move}: {message}"
            return True, "Game loaded successfully"
        except ValueError:
            return False, "Invalid move format in file"
    
    def get_available_moves(self):
        """Vraća listu validnih poteza"""
        return [col for col in range(7) if self.is_valid_move(col)]
    
    # def get_evaluation_values(self):
    #     """Vraća vrednosti funkcije procene za svaku kolonu"""
    #     if not self.step_mode:
    #         return None
            
    #     available_moves = self.get_available_moves()
    #     values = {}
    #     board = self.get_board()
        
    #     for col in available_moves:
    #         row = self.get_next_free_row(col)
    #         if row != -1:
    #             # Ovde bi trebalo implementirati istu funkciju procene
    #             # koju koristi AI agent
    #             values[col] = self._evaluate_move(row, col)
                
    #     return values

    def get_evaluation_values(self):
    
    # Vraća vrednosti funkcije procene za svaku dostupnu kolonu.
    # Koristi se u režimu korak-po-korak za prikaz vrednosti koje AI razmatra.
    
        if not self.step_mode:
            return None
            
        evaluation_data = {
            'moves': {},
            'best_move': None,
            'best_value': float('-inf')
        }
        
        board = self.get_board()
        available_moves = self.get_available_moves()
        
        # Evaluiramo svaki mogući potez
        for col in available_moves:
            row = self.get_next_free_row(col)
            if row != -1:
                # Pravimo privremeni potez
                temp_board = [row.copy() for row in board]
                temp_board[row][col] = self.current_player
                
                # Osnovni skor za trenutni potez
                immediate_score = self._evaluate_move(row, col)
                
                # Simuliramo jedan nivo dubine za protivnikov odgovor
                opponent_best_response = float('inf')
                for opp_col in range(7):
                    opp_row = self.get_next_free_row(col)
                    if opp_row != -1:
                        temp_board[opp_row][opp_col] = 3 - self.current_player
                        response_score = self._evaluate_move(opp_row, opp_col)
                        opponent_best_response = min(opponent_best_response, response_score)
                        # Vraćamo potez nazad
                        temp_board[opp_row][opp_col] = 0
                
                # Ukupna vrednost poteza
                move_value = immediate_score - opponent_best_response
                
                # Čuvamo podatke o evaluaciji
                evaluation_data['moves'][col] = {
                    'value': move_value,
                    'immediate_score': immediate_score,
                    'opponent_best_response': opponent_best_response,
                    'position': {
                        'row': row,
                        'col': col
                    }
                }
                
                # Ažuriramo najbolji potez
                if move_value > evaluation_data['best_value']:
                    evaluation_data['best_value'] = move_value
                    evaluation_data['best_move'] = col
        
        return evaluation_data
        
    def _evaluate_move(self, row, col):
        """Procena vrednosti poteza - ista logika kao u AI agentu"""
        board = self.get_board()
        player = self.current_player
        score = 0
        
        # Centralna kolona daje bonus
        if col == 3:
            score += 3
        
        # Horizontalna procena
        for c in range(max(0, col-3), min(4, col+1)):
            window = [board[row][c+i] for i in range(4)]
            score += self._evaluate_window(window, player)
        
        # Vertikalna procena
        for r in range(max(0, row-3), min(3, row+1)):
            window = [board[r+i][col] for i in range(4)]
            score += self._evaluate_window(window, player)
        
        # Dijagonala (\)
        for r, c in zip(
            range(max(0, row-3), min(3, row+1)),
            range(max(0, col-3), min(4, col+1))
        ):
            window = [board[r+i][c+i] for i in range(4) 
                    if 0 <= r+i < 6 and 0 <= c+i < 7]
            if len(window) == 4:
                score += self._evaluate_window(window, player)
        
        # Dijagonala (/)
        for r, c in zip(
            range(max(0, row-3), min(3, row+1)),
            range(min(6, col+3), max(-1, col-1), -1)
        ):
            window = [board[r+i][c-i] for i in range(4)
                    if 0 <= r+i < 6 and 0 <= c-i < 7]
            if len(window) == 4:
                score += self._evaluate_window(window, player)
        
        return score

    def _evaluate_window(self, window, player):
        """Procena prozora od 4 polja - ista logika kao u AI agentu"""
        score = 0
        opp_player = 3 - player

        # Pobednička sekvenca
        if window.count(player) == 4:
            score += 100
        # Tri u nizu
        elif window.count(player) == 3 and window.count(0) == 1:
            score += 5
        # Dva u nizu
        elif window.count(player) == 2 and window.count(0) == 2:
            score += 2

        # Blokiranje protivnika
        if window.count(opp_player) == 3 and window.count(0) == 1:
            score -= 4
        elif window.count(opp_player) == 2 and window.count(0) == 2:
            score -= 1

        return score