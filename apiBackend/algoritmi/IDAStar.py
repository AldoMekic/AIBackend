from .algorithm import Algorithm
from typing import List, Tuple, Set
import time

class IDAStar(Algorithm):
    def __init__(self, time_limit=60):
        super().__init__()
        self.time_limit = time_limit
        self.start_time = 0
        self.moves_made = []
        self.goal_state = None
        self.found = False
        self.cache = {}
        self.grid_size = 4

    def _walking_distance(self, state):
        rows = [[0] * 4 for _ in range(4)]
        cols = [[0] * 4 for _ in range(4)]

        for i, tile in enumerate(state):
            if tile:
                rows[i // 4][tile // 4] += 1
                cols[i % 4][tile % 4] += 1

        rd = cd = 0
        for i in range(4):
            for j in range(4):
                while rows[i][j] > 1:
                    k = j + 1
                    while k < 4 and rows[i][k] == 0:
                        k += 1
                    if k >= 4:
                        break
                    rows[i][j] -= 1
                    rows[i][k] += 1
                    rd += 1

                while cols[i][j] > 1:
                    k = j + 1
                    while k < 4 and cols[i][k] == 0:
                        k += 1
                    if k >= 4:
                        break
                    cols[i][j] -= 1
                    cols[i][k] += 1
                    cd += 1
        return rd + cd

    def _manhattan(self, state):
        distance = 0
        for i, tile in enumerate(state):
            if tile:
                goal_row, goal_col = (tile - 1) // 4, (tile - 1) % 4
                curr_row, curr_col = i // 4, i % 4
                distance += abs(goal_row - curr_row) + abs(goal_col - curr_col)
        return distance

    def _heuristic(self, state):
        h = max(self._manhattan(state), self._walking_distance(state))
        return h * 1.5  # Agresivnija heuristika

    def _search(self, state, g, bound, last_move=None):
        f = g + self._heuristic(state)
        if f > bound:
            return f

        if state == self.goal_state:
            self.found = True
            return -1

        if time.time() - self.start_time > self.time_limit:
            return float('inf')

        if 0 not in state:
            raise ValueError("Prazno polje (0) nije pronađeno u stanju slagalice!")

        min_cost = float('inf')
        empty = state.index(0)

        # Optimizovani redosled poteza
        possible_moves = []
        row, col = empty // 4, empty % 4

        # Horizontalni potezi prvo ako je manhattan distance veća horizontalno
        if self._manhattan(state) % 2 == 0:
            if col > 0:
                possible_moves.append(empty - 1)
            if col < 3:
                possible_moves.append(empty + 1)
            if row > 0:
                possible_moves.append(empty - 4)
            if row < 3:
                possible_moves.append(empty + 4)
        else:
            if row > 0:
                possible_moves.append(empty - 4)
            if row < 3:
                possible_moves.append(empty + 4)
            if col > 0:
                possible_moves.append(empty - 1)
            if col < 3:
                possible_moves.append(empty + 1)

        if not possible_moves:
            return float('inf')

        for move in possible_moves:
            if last_move is not None and abs(move - last_move) <= 4:
                continue

            if move < 0 or move >= len(state):
                continue  # Ignorišemo nevalidne poteze

            new_state = self.make_move(state, move)
            self.moves_made.append(move)

            cost = self._search(new_state, g + 1, bound, empty)
            if self.found:
                return -1

            self.moves_made.pop()
            min_cost = min(min_cost, cost)

        return min_cost

    def get_steps(self, initial_state: tuple, goal_state: tuple, grid_size: int = 4) -> List[int]:
        self.start_time = time.time()
        self.goal_state = goal_state
        self.found = False
        self.moves_made = []

        if 0 not in initial_state:
            raise ValueError("Početno stanje ne sadrži prazno polje (0).")

        bound = self._heuristic(initial_state)
        while bound < 1000:
            t = self._search(initial_state, 0, bound)
            if self.found:
                return self.moves_made
            if t == float('inf'):
                return []
            bound = t

        return []