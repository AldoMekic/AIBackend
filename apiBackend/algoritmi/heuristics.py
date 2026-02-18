from heapq import heappush, heappop
from typing import List, Tuple, Set


class Heuristics:
    @staticmethod
    def hamming_distance(current_state: tuple, goal_state: tuple) -> int:
        if sorted(current_state) != sorted(goal_state):
            raise ValueError("Invalid states: Current state and goal state must contain the same elements.")
        
        return sum(1 for i, j in zip(current_state, goal_state) if i != j and i != 0)

    @staticmethod
    def manhattan_distance(current_state: tuple, goal_state: tuple) -> int:
        if sorted(current_state) != sorted(goal_state):
            raise ValueError("Invalid states: Current state and goal state must contain the same elements.")

        n = int(len(current_state) ** 0.5)
        distance = 0
        linear_conflicts = 0

        for i, tile in enumerate(current_state):
            if tile != 0:
                curr_row, curr_col = i // n, i % n
                goal_row, goal_col = (tile-1) // n, (tile-1) % n
                distance += abs(curr_row - goal_row) + abs(curr_col - goal_col)

                # Linear conflict detection for 4x4 puzzles
                if n == 4 and curr_row == goal_row:
                    for j, other_tile in enumerate(current_state):
                        if other_tile != 0 and i != j:
                            if j // n == curr_row:
                                other_goal_row = (other_tile-1) // n
                                if other_goal_row == curr_row:
                                    if (i % n < j % n) != ((tile-1) % n < (other_tile-1) % n):
                                        linear_conflicts += 2

        return distance + linear_conflicts



