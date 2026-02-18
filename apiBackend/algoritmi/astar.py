from heapq import heappush, heappop
from typing import List, Tuple, Dict, Callable
from .algorithm import Algorithm  # Pretpostavljamo da Algorithm implementira metode get_possible_moves i make_move

class AStarSearch(Algorithm):
    def __init__(self, heuristic_func: Callable, max_depth: int = 1000):
        super().__init__()
        self.heuristic_func = heuristic_func
        self.max_depth = max_depth
        self.pattern_db = None
        
    def _init_pattern_database(self, state_size):
        if state_size == 16:  # For 4x4 puzzles
            from collections import deque
            
            class PatternDB:
                def __init__(self):
                    self.database = {}
                    self._generate({1,2,3,4,5})
                    
                def _generate(self, pattern_tiles):
                    start = tuple(range(16))
                    queue = deque([(start, 0)])
                    seen = {start}
                    
                    while queue:
                        state, cost = queue.popleft()
                        pattern = tuple(x if x in pattern_tiles else -1 for x in state)
                        if pattern not in self.database:
                            self.database[pattern] = cost
                            
                        empty = state.index(0)
                        row, col = empty // 4, empty % 4
                        
                        for nr, nc in [(row-1,col), (row+1,col), (row,col-1), (row,col+1)]:
                            if 0 <= nr < 4 and 0 <= nc < 4:
                                new_pos = nr * 4 + nc
                                new_state = list(state)
                                new_state[empty], new_state[new_pos] = new_state[new_pos], new_state[empty]
                                new_state = tuple(new_state)
                                if new_state not in seen:
                                    seen.add(new_state)
                                    queue.append((new_state, cost + 1))
                
                def get_cost(self, state):
                    pattern = tuple(x if x in {1,2,3,4,5} else -1 for x in state)
                    return self.database.get(pattern, 0)
                    
            self.pattern_db = PatternDB()

    def get_steps(self, initial_state: tuple, goal_state: tuple, grid_size: int) -> List[int]:
        if len(initial_state) == 16 and not self.pattern_db:  # 4x4 puzzle
            self._init_pattern_database(16)
            
        pq = []
        node_counter = 0
        g_values = {initial_state: 0}
        parent = {initial_state: (None, None)}

        initial_h = self.heuristic_func(initial_state, goal_state)
        if self.pattern_db:
            pattern_cost = self.pattern_db.get_cost(initial_state)
            initial_h = max(initial_h, pattern_cost)
            
        heappush(pq, (initial_h, node_counter, 0, initial_state))

        while pq:
            f, _, g, current_state = heappop(pq)

            if g > self.max_depth:
                print(f"Dubina {g} je premašila maksimalnu ({self.max_depth}). Pretraga se prekida.")
                return []

            if current_state == goal_state:
                print(f"Rešenje pronađeno! Broj poteza: {g}")
                return self._reconstruct_path(parent, goal_state)

            for move in self.get_possible_moves(current_state, grid_size):
                new_state = self.make_move(current_state, move)
                new_g = g + 1

                if new_state in g_values and g_values[new_state] <= new_g:
                    continue

                g_values[new_state] = new_g
                node_counter += 1
                h = self.heuristic_func(new_state, goal_state)
                if self.pattern_db:
                    pattern_cost = self.pattern_db.get_cost(new_state)
                    h = max(h, pattern_cost)
                    
                heappush(pq, (new_g + h, node_counter, new_g, new_state))
                parent[new_state] = (current_state, move)

        print("Rešenje nije pronađeno.")
        return []

    def _reconstruct_path(self, parent: Dict[tuple, Tuple[tuple, int]], goal_state: tuple) -> List[int]:
        path = []
        state = goal_state
        while parent[state][0] is not None:
            prev_state, move = parent[state]
            path.append(move)
            state = prev_state
        path.reverse()
        return path