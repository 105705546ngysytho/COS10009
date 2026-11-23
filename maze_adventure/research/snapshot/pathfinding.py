"""Reusable shortest-path searches, without GUI dependencies."""

from collections import deque
import heapq

from maze import get_neighbors, is_walkable


def reconstruct_path(parents, goal):
    """Follow parent links and return a start-to-goal path, endpoints included."""
    path = []
    while goal is not None:
        path.append(goal)
        goal = parents[goal]
    return path[::-1]


def bfs(maze, start, goal):
    """Find a shortest unweighted path using a FIFO queue, or return []."""
    if not is_walkable(maze, start) or not is_walkable(maze, goal):
        return []
    start, goal = tuple(start), tuple(goal)
    queue = deque([start])
    parents = {start: None}
    while queue:
        current = queue.popleft()
        if current == goal:
            return reconstruct_path(parents, goal)
        for neighbor in get_neighbors(maze, current):
            if neighbor not in parents:
                parents[neighbor] = current
                queue.append(neighbor)
    return []


def astar(maze, start, goal):
    """Find a shortest path using Manhattan distance and a priority queue."""
    if not is_walkable(maze, start) or not is_walkable(maze, goal):
        return []
    start, goal = tuple(start), tuple(goal)
    parents = {start: None}
    g_score = {start: 0}
    f_score = {start: abs(start[0] - goal[0]) + abs(start[1] - goal[1])}
    queue = [(f_score[start], 0, start)]
    while queue:
        _, distance, current = heapq.heappop(queue)
        if distance != g_score[current]:
            continue
        if current == goal:
            return reconstruct_path(parents, goal)
        for neighbor in get_neighbors(maze, current):
            tentative = distance + 1
            if tentative < g_score.get(neighbor, float('inf')):
                parents[neighbor] = current
                g_score[neighbor] = tentative
                f_score[neighbor] = (tentative + abs(neighbor[0] - goal[0])
                                     + abs(neighbor[1] - goal[1]))
                heapq.heappush(queue, (f_score[neighbor], tentative, neighbor))
    return []
