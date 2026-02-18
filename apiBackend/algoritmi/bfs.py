from typing import List, Tuple, Set
from collections import deque
from .algorithm import Algorithm


class BreadthFirstSearch(Algorithm):
    def get_steps(self, initial_state: tuple, goal_state: tuple, grid_size: int) -> List[int]:
        # Proveri validnost ulaznih podataka
        if len(initial_state) != len(goal_state):
            raise ValueError("Initial and goal states must have the same length.")

        # Red čuva torke (trenutno_stanje, putanja)
        queue = deque([(initial_state, [])])
        self.visited_states = {initial_state}

        while queue:
            current_state, path = queue.popleft()

            # Ako je rešenje pronađeno
            if current_state == goal_state:
                return path
            
            # Generiši sve moguće poteze
            for move in self.get_possible_moves(current_state, grid_size):
                new_state = self.make_move(current_state, move)

                if new_state not in self.visited_states:
                    self.visited_states.add(new_state)
                    queue.append((new_state, path + [move]))

        # Ako rešenje nije pronađeno
        return []