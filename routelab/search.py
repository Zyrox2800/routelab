"""Deterministic four-neighbour graph search; cost is paid on entering a cell."""
from collections import deque
from dataclasses import dataclass
from heapq import heappop, heappush
from itertools import count
from random import Random
from time import perf_counter_ns

ALGORITHMS = ('bfs', 'dijkstra', 'astar')

@dataclass(frozen=True)
class Result:
    path: list[int]
    visited: list[int]
    cost: int | None
    runtime_ms: float


def validate(grid, start, goal):
    if not isinstance(grid, list) or not 1 <= len(grid) <= 60:
        raise ValueError('Grid must contain 1–60 rows.')
    if not isinstance(grid[0], list) or not 1 <= len(grid[0]) <= 60:
        raise ValueError('Grid must contain 1–60 columns.')
    cols = len(grid[0])
    if any(not isinstance(row, list) or len(row) != cols or any(type(v) is not int or not 0 <= v <= 9 for v in row) for row in grid):
        raise ValueError('Grid must be rectangular with integer weights 0–9.')
    for node in (start, goal):
        if type(node) is not int or not 0 <= node < len(grid)*cols or grid[node//cols][node%cols] == 0:
            raise ValueError('Endpoints must be traversable cell indices.')
    return len(grid), cols


def search(grid, start, goal, algorithm):
    rows, cols = validate(grid, start, goal)
    if algorithm not in ALGORITHMS:
        raise ValueError('Unknown algorithm.')
    begin = perf_counter_ns()
    parent = {start: None}
    distance = {start: 0}
    visited = []
    settled = set()
    order = count()
    def neighbours(node):
        r, c = divmod(node, cols)
        for dr, dc in ((-1,0),(0,1),(1,0),(0,-1)):
            nr, nc = r+dr, c+dc
            if 0 <= nr < rows and 0 <= nc < cols and grid[nr][nc]:
                yield nr*cols+nc, grid[nr][nc]
    def heuristic(node):
        r,c = divmod(node,cols)
        gr,gc = divmod(goal,cols)
        return abs(r-gr)+abs(c-gc) if algorithm == 'astar' else 0
    frontier = deque([start]) if algorithm == 'bfs' else [(heuristic(start), next(order), 0, start)]
    while frontier:
        if algorithm == 'bfs':
            node = frontier.popleft()
        else:
            _, _, g, node = heappop(frontier)
            if g != distance[node] or node in settled:
                continue
        visited.append(node)
        settled.add(node)
        if node == goal:
            break
        for other, weight in neighbours(node):
            if algorithm == 'bfs':
                if other not in parent:
                    parent[other] = node
                    frontier.append(other)
            else:
                candidate = distance[node] + weight
                if candidate < distance.get(other, float('inf')):
                    distance[other] = candidate
                    parent[other] = node
                    heappush(frontier,(candidate+heuristic(other),next(order),candidate,other))
    path = []
    if goal in settled:
        node = goal
        while node is not None:
            path.append(node)
            node = parent[node]
        path.reverse()
    cost = sum(grid[n//cols][n%cols] for n in path[1:]) if path else None
    return Result(path, visited, cost, (perf_counter_ns()-begin)/1_000_000)


def generate(rows=18, cols=30, seed=42, density=.22, weighted=True):
    if type(rows) is not int or type(cols) is not int or not 2 <= rows <= 60 or not 2 <= cols <= 60:
        raise ValueError('Grid dimensions must be 2–60.')
    if not 0 <= density <= 1:
        raise ValueError('Density must be between 0 and 1.')
    rng = Random(seed)
    grid = [[0 if rng.random()<density else (5 if weighted and rng.random()<.18 else 1) for _ in range(cols)] for _ in range(rows)]
    start, goal = (rows//2)*cols+1, (rows//2)*cols+cols-2
    if start == goal: start, goal = 0, rows*cols-1
    grid[start//cols][start%cols] = grid[goal//cols][goal%cols] = 1
    return grid,start,goal
