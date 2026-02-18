from django.http import JsonResponse
from django.views.decorators.csrf import csrf_exempt
from rest_framework import viewsets, status
from rest_framework.decorators import action, api_view
from rest_framework.response import Response
from .models import Connect4Game
from .serializers import Connect4GameSerializer, GameMoveSerializer, FileUploadSerializer
from .connect4.minimax import MinimaxABAgent
from .connect4.negascout import NegascoutAgent
from .algoritmi.bfs import BreadthFirstSearch
from .algoritmi.best_first import BestFirstSearch
from .algoritmi.astar import AStarSearch
from .algoritmi.heuristics import Heuristics
import json

@csrf_exempt
def solve_puzzle(request):
    if request.method == 'POST':
        try:
            data = json.loads(request.body)
            initial_state = tuple(data.get('initial_state'))
            algorithm_type = data.get('algorithm')
            heuristic_type = data.get('heuristic', 'manhattan')
            grid_size = data.get('grid_size')  # Preuzimamo grid_size iz podataka
            
            # Validacija grid_size
            if not isinstance(grid_size, int) or grid_size <= 0:
                return JsonResponse({'success': False, 'error': 'Invalid grid size'}, status=400)
            
            # Definišemo ciljno stanje na osnovu grid_size
            goal_state = tuple(range(1, grid_size * grid_size)) + (0,)
            
            # Biramo heuristiku
            if heuristic_type == 'manhattan':
                heuristic = Heuristics.manhattan_distance
            elif heuristic_type == 'hamming':
                heuristic = Heuristics.hamming_distance
            else:
                return JsonResponse({'success': False, 'error': 'Invalid heuristic type'}, status=400)
            
            # Biramo i pokrećemo algoritam
            algorithm = None
            if algorithm_type == 'bfs':
                algorithm = BreadthFirstSearch()
            elif algorithm_type == 'best_first':
                algorithm = BestFirstSearch(heuristic)
            elif algorithm_type == 'astar':
                algorithm = AStarSearch(heuristic)
            else:
                return JsonResponse({'success': False, 'error': 'Invalid algorithm type'}, status=400)
            
            solution = algorithm.get_steps(initial_state, goal_state, grid_size)
            
            return JsonResponse({
                'success': True,
                'solution': solution,
                'steps_count': len(solution) if solution else 0
            })
            
        except Exception as e:
            return JsonResponse({
                'success': False,
                'error': str(e)
            })
    
    return JsonResponse({'success': False, 'error': 'Invalid request method'})

@api_view(['POST'])
def make_move(request):
    try:
        data = request.data
        print(data);
        board = data.get('board')
        column = data.get('column')
        current_player = data.get('current_player')
        is_computer_move = data.get('is_computer_move', False)
        difficulty = data.get('difficulty', 'MEDIUM')
        step_mode = data.get('step_mode', False)
        algorithm = data.get('algorithm', 'minimax')

        # Ako je potez računara
        if is_computer_move:
            agent = MinimaxABAgent() if algorithm == 'minimax' else NegascoutAgent()

            # Postavljamo dubinu i strategiju na osnovu težine
            if difficulty == 'EASY':
                import random
                # Nasumičan izbor poteza iz dostupnih kolona
                valid_columns = [c for c in range(7) if get_next_free_row(board, c) != -1]
                column = random.choice(valid_columns)
                algorithm_steps = []
            elif difficulty == 'MEDIUM':
                max_depth = 4
                column, algorithm_steps = agent.get_chosen_column(board, max_depth, current_player)
            elif difficulty == 'EXPERT':
                max_depth = 6
                column, algorithm_steps = agent.get_chosen_column(board, max_depth, current_player)


            # Primena poteza
            row = get_next_free_row(board, column)
            if row != -1:
                board[row][column] = current_player
                is_winner = check_winner(board, row, column, current_player)
                winning_positions = get_winning_positions(board, row, column, current_player) if is_winner else []
                return Response({
                    'board': board,
                    'current_player': 3 - current_player,
                    'is_finished': is_winner,
                    'winner': current_player if is_winner else None,
                    'last_move_row': row,
                    'last_move_col': column,
                    'winning_positions': winning_positions,
                    'algorithm_steps': algorithm_steps if step_mode else []
                })

        # Ljudski potez
        else:
            row = get_next_free_row(board, column)
            if row != -1:
                board[row][column] = current_player
                is_winner = check_winner(board, row, column, current_player)
                return Response({
                    'board': board,
                    'current_player': 3 - current_player,
                    'is_finished': is_winner,
                    'winner': current_player if is_winner else None,
                    'last_move_row': row,
                    'last_move_col': column,
                    'winning_positions': get_winning_positions(board, row, column, current_player) if is_winner else [],
                    'algorithm_steps': []
                })

        return Response({'error': 'Invalid move'}, status=400)

    except Exception as e:
        return Response({'error': str(e)}, status=400)


def get_next_free_row(board, column):
    """Nalazi prvi slobodan red u koloni"""
    for row in range(5, -1, -1):
        if board[row][column] == 0:
            return row
    return -1

def check_winner(board, row, col, player):
    """Proverava da li je potez pobednički"""
    # Horizontalna provera
    for c in range(max(0, col-3), min(7, col+4)):
        window = []
        for i in range(4):
            if c + i < 7:
                window.append(board[row][c+i])
        if len(window) == 4 and all(cell == player for cell in window):
            return True

    # Vertikalna provera
    if row <= 2:
        if all(board[row+i][col] == player for i in range(4)):
            return True

    # Dijagonala (/)
    for i in range(-3, 1):
        if 0 <= row+i <= 2 and 0 <= col+i <= 3:
            if all(board[row+i+j][col+i+j] == player for j in range(4)):
                return True

    # Dijagonala (\)
    for i in range(-3, 1):
        if 0 <= row+i <= 2 and 3 <= col-i <= 6:
            if all(board[row+i+j][col-i-j] == player for j in range(4)):
                return True

    return False


def get_winning_positions(board, row, col, player):
    positions = []
    
    # Horizontalna provera
    for c in range(max(0, col-3), min(7, col+4)):
        window = []
        window_positions = []
        for i in range(4):
            if c + i < 7:
                window.append(board[row][c+i])
                window_positions.append((row, c+i))
        if len(window) == 4 and all(cell == player for cell in window):
            return window_positions

    # Vertikalna provera
    if row <= 2:
        window_positions = [(row+i, col) for i in range(4)]
        if all(board[r][col] == player for r, _ in window_positions):
            return window_positions

    # Dijagonala (/)
    for i in range(-3, 1):
        if 0 <= row+i <= 2 and 0 <= col+i <= 3:
            window_positions = [(row+i+j, col+i+j) for j in range(4)]
            if all(board[r][c] == player for r, c in window_positions):
                return window_positions

    # Dijagonala (\)
    for i in range(-3, 1):
        if 0 <= row+i <= 2 and 3 <= col-i <= 6:
            window_positions = [(row+i+j, col-i-j) for j in range(4)]
            if all(board[r][c] == player for r, c in window_positions):
                return window_positions
                
    return []
