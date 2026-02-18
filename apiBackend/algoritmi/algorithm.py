from heapq import heappush, heappop
from typing import List, Tuple, Set


from heapq import heappush, heappop
from typing import List, Tuple, Set
import time


class Algorithm:
    def __init__(self):
        self.moves = []
        self.visited_states = set()

    def get_steps(self, initial_state, goal_state):
        raise NotImplementedError("Svaka klasa koja nasleđuje Algorithm mora implementirati get_steps")

    def get_possible_moves(self, state: tuple, grid_size: int) -> List[int]:
        if 0 not in state:
            raise ValueError("Prazno polje (0) nije pronađeno u stanju slagalice!")

        empty_index = state.index(0)
        row, col = empty_index // grid_size, empty_index % grid_size
        moves = []

        if col > 0:
            moves.append(empty_index - 1)  # levo
        if col < grid_size - 1:
            moves.append(empty_index + 1)  # desno
        if row > 0:
            moves.append(empty_index - grid_size)  # gore
        if row < grid_size - 1:
            moves.append(empty_index + grid_size)  # dole

        return moves

    def make_move(self, state: tuple, move: int) -> tuple:
        if 0 not in state:
            raise ValueError("Prazno polje (0) nije pronađeno u stanju slagalice!")

        empty_index = state.index(0)
        new_state = list(state)

        if move < 0 or move >= len(state):
            raise IndexError(f"Pokušaj pomeranja na nepostojeći indeks: {move}")

        new_state[empty_index], new_state[move] = new_state[move], new_state[empty_index]
        return tuple(new_state)


