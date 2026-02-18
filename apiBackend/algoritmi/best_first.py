from heapq import heappush, heappop
from typing import List, Tuple, Set
from .algorithm import Algorithm

class BestFirstSearch(Algorithm):
    def __init__(self, heuristic_func):
        super().__init__()
        self.heuristic_func = heuristic_func
        
    def get_steps(self, initial_state: tuple, goal_state: tuple, grid_size: int) -> List[int]:
        
        if len(initial_state) != len(goal_state):
            return {"status": "failure", "reason": "Invalid input states"}
        
        # Priority queue čuva torke (heuristička_vrednost, node_id, stanje, putanja)
        pq = []
        node_counter = 0  # Za jedinstvenu identifikaciju čvorova sa istom heurističkom vrednošću
        
        # Inicijalno stanje
        initial_h = self.heuristic_func(initial_state, goal_state)
        heappush(pq, (initial_h, node_counter, initial_state, []))
        self.visited_states = {initial_state}
        
        while pq:
            _, _, current_state, path = heappop(pq)
            
            if current_state == goal_state:
                return path  # Rešenje pronađeno
            
            # Generišemo sve moguće poteze
            for move in self.get_possible_moves(current_state, grid_size):
                new_state = self.make_move(current_state, move)
                
                if new_state not in self.visited_states:
                    node_counter += 1
                    self.visited_states.add(new_state)
                    h = self.heuristic_func(new_state, goal_state)
                    heappush(pq, (h, node_counter, new_state, path + [move]))
        
        return {"status": "failure", "reason": "No solution found"}  # Ako rešenje nije pronađeno
