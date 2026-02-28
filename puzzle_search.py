from collections import deque
import heapq
import time


# ---------------- INPUT PARSER ----------------
def parse_input(filename):
    with open(filename, "r") as f:
        lines = [line.strip() for line in f if line.strip()]

    # Remove labels safely
    start_part = lines[0].replace("Start state:", "").strip()
    start_part = start_part.replace(";", "")
    goal_part = lines[1].replace("Goal state:", "").strip()

    start = tuple(start_part)
    goal = tuple(goal_part)

    return start, goal


# ---------------- PUZZLE CLASS ----------------
class Puzzle:
    def __init__(self, start, goal):
        self.start = start
        self.goal = goal

    def get_neighbors(self, state):
        neighbors = []
        index = state.index('B')
        row, col = divmod(index, 3)

        moves = [(-1,0),(1,0),(0,-1),(0,1)]

        for dr, dc in moves:
            r, c = row+dr, col+dc
            if 0 <= r < 3 and 0 <= c < 3:
                new_index = r*3+c
                new_state = list(state)
                new_state[index], new_state[new_index] = new_state[new_index], new_state[index]
                neighbors.append(tuple(new_state))

        return neighbors


# ---------------- HEURISTICS ----------------
def misplaced_tiles(state, goal):
    return sum(1 for i in range(9)
               if state[i] != 'B' and state[i] != goal[i])


def manhattan_distance(state, goal):
    distance = 0
    for num in '12345678':
        curr_index = state.index(num)
        goal_index = goal.index(num)

        cr, cc = divmod(curr_index, 3)
        gr, gc = divmod(goal_index, 3)

        distance += abs(cr-gr) + abs(cc-gc)

    return distance


# ---------------- BFS ----------------
def bfs(puzzle):
    start_time = time.time()
    queue = deque([(puzzle.start, [])])
    visited = set([puzzle.start])
    states_explored = 0

    while queue:
        state, path = queue.popleft()
        states_explored += 1

        if state == puzzle.goal:
            return {
                "Status": "SUCCESS",
                "Moves": len(path),
                "Path": path + [state],
                "States Explored": states_explored,
                "Time Taken": time.time() - start_time
            }

        for neighbor in puzzle.get_neighbors(state):
            if neighbor not in visited:
                visited.add(neighbor)
                queue.append((neighbor, path + [state]))

    return {"Status": "FAILURE"}


# ---------------- DFS ----------------
def dfs(puzzle, max_depth=20):
    start_time = time.time()
    stack = [(puzzle.start, [], 0)]
    visited = set([puzzle.start])
    states_explored = 0

    while stack:
        state, path, depth = stack.pop()
        states_explored += 1

        if state == puzzle.goal:
            return {
                "Status": "SUCCESS",
                "Moves": len(path),
                "Path": path + [state],
                "States Explored": states_explored,
                "Time Taken": time.time() - start_time
            }

        if depth < max_depth:
            for neighbor in puzzle.get_neighbors(state):
                if neighbor not in visited:
                    visited.add(neighbor)
                    stack.append((neighbor, path + [state], depth + 1))

    return {"Status": "FAILURE"}


# ---------------- GREEDY ----------------
def greedy(puzzle, heuristic):
    start_time = time.time()
    pq = [(heuristic(puzzle.start, puzzle.goal), puzzle.start, [])]
    visited = set([puzzle.start])
    states_explored = 0

    while pq:
        _, state, path = heapq.heappop(pq)
        states_explored += 1

        if state == puzzle.goal:
            return {
                "Status": "SUCCESS",
                "Heuristic": heuristic.__name__,
                "Moves": len(path),
                "Path": path + [state],
                "States Explored": states_explored,
                "Time Taken": time.time() - start_time
            }

        for neighbor in puzzle.get_neighbors(state):
            if neighbor not in visited:
                visited.add(neighbor)
                heapq.heappush(pq, (
                    heuristic(neighbor, puzzle.goal),
                    neighbor,
                    path + [state]
                ))

    return {"Status": "FAILURE"}


# ---------------- A* ----------------
def a_star(puzzle, heuristic):
    start_time = time.time()
    pq = [(heuristic(puzzle.start, puzzle.goal), 0, puzzle.start, [])]
    visited = set()
    states_explored = 0

    while pq:
        f, g, state, path = heapq.heappop(pq)
        states_explored += 1

        if state == puzzle.goal:
            return {
                "Status": "SUCCESS",
                "Heuristic": heuristic.__name__,
                "Moves": len(path),
                "Path": path + [state],
                "States Explored": states_explored,
                "Time Taken": time.time() - start_time
            }

        if state not in visited:
            visited.add(state)
            for neighbor in puzzle.get_neighbors(state):
                new_g = g + 1
                new_f = new_g + heuristic(neighbor, puzzle.goal)
                heapq.heappush(pq, (new_f, new_g, neighbor, path + [state]))

    return {"Status": "FAILURE"}


# ---------------- MAIN ----------------
if __name__ == "__main__":

    start, goal = parse_input("input.txt")
    puzzle = Puzzle(start, goal)

    print("Start State:", start)
    print("Goal State:", goal)

    print("\n--- BFS ---")
    print(bfs(puzzle))

    print("\n--- DFS ---")
    print(dfs(puzzle))

    print("\n--- Greedy (Misplaced Tiles) ---")
    print(greedy(puzzle, misplaced_tiles))

    print("\n--- A* (Manhattan Distance) ---")
    print(a_star(puzzle, manhattan_distance))