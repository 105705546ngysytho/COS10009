"""Reproduce the paired research experiment; does not start or modify the game."""
import argparse
from collections import deque
from datetime import datetime, timezone
import csv
import gc
import hashlib
import heapq
import json
from pathlib import Path
import platform
import random
import statistics
import subprocess
import sys
import time

sys.path.insert(0, str(Path(__file__).resolve().parent / 'snapshot'))
from maze import generate_maze, get_neighbors, is_walkable
from pathfinding import bfs, astar, reconstruct_path


def oracle_distances(grid, start):
    """Independent distance-only BFS: deliberately no game neighbor helper."""
    distances = {start: 0}
    queue = deque([start])
    while queue:
        x, y = queue.popleft()
        for nx, ny in ((x-1,y), (x+1,y), (x,y-1), (x,y+1)):
            if (0 <= ny < len(grid) and 0 <= nx < len(grid[ny])
                    and grid[ny][nx] == 0 and (nx,ny) not in distances):
                distances[nx,ny] = distances[x,y] + 1
                queue.append((nx,ny))
    return distances


def profile(grid, start, goal, name):
    """Untimed replica, retaining baseline ordering and path semantics."""
    parents, distances = {start: None}, {start: 0}
    frontier = deque([start]) if name == 'bfs' else [(abs(start[0]-goal[0])+abs(start[1]-goal[1]),0,start)]
    expanded, peak, pops = 0, 1, 0
    while frontier:
        if name == 'bfs':
            current = frontier.popleft()
        else:
            _, distance, current = heapq.heappop(frontier)
            if distance != distances[current]:
                pops += 1
                continue
        pops += 1
        if current == goal:
            return reconstruct_path(parents, goal), expanded, peak, pops
        expanded += 1
        for neighbor in get_neighbors(grid, current):
            if name == 'bfs':
                if neighbor not in parents:
                    parents[neighbor] = current
                    frontier.append(neighbor)
            else:
                tentative = distance + 1
                if tentative < distances.get(neighbor, float('inf')):
                    parents[neighbor] = current
                    distances[neighbor] = tentative
                    f = tentative + abs(neighbor[0]-goal[0]) + abs(neighbor[1]-goal[1])
                    heapq.heappush(frontier, (f,tentative,neighbor))
        peak = max(peak, len(frontier))
    return [], expanded, peak, pops


def validate(grid, start, goal, path, expected):
    if expected is None:
        assert path == []
        return
    assert path[0] == start and path[-1] == goal
    assert len(path)-1 == expected
    assert all(is_walkable(grid, cell) for cell in path)
    assert all(abs(a[0]-b[0])+abs(a[1]-b[1]) == 1 for a,b in zip(path,path[1:]))


def write_csv(path, rows):
    with path.open('w', newline='') as stream:
        writer = csv.DictWriter(stream, fieldnames=list(rows[0]))
        writer.writeheader()
        writer.writerows(rows)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('--output', type=Path, default=Path(__file__).resolve().parent/'data')
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    if (args.output/'metadata.json').exists():
        parser.error('Preserve existing evidence: choose a new --output directory.')
    root = Path(__file__).resolve().parent
    started = datetime.now(timezone.utc).isoformat()
    algorithms = {'bfs': bfs, 'astar': astar}
    # Known-distance boundary cases; independent of timed corpus.
    fixture = [[0,0,0],[1,1,0],[0,1,0]]
    for fn in algorithms.values():
        for start, goal, expected in [((0,0),(2,2),4),((0,0),(0,0),0),((0,0),(0,2),None),((-1,0),(0,0),None)]:
            validate(fixture, start, goal, fn(fixture,start,goal), expected)
    grids, cases = {}, []
    for size in (11,15,19,25,31):
        for seed in range(30):
            base = generate_maze(size, seed=seed)
            rng = random.Random(10000*size+seed)
            floors = [(x,y) for y,row in enumerate(base) for x,v in enumerate(row) if v==0]
            rng.shuffle(floors)
            for local_start in floors:
                targets = sorted(p for p,d in oracle_distances(base,local_start).items() if d==6)
                if targets:
                    local_goal = rng.choice(targets)
                    break
            for density in (0.0,0.2,0.4):
                key = f'{size}-{seed}-{density:.1f}'
                grid = generate_maze(size, seed=seed, loop_density=density)
                digest = hashlib.sha256(json.dumps(grid,separators=(',',':')).encode()).hexdigest()
                grids[key] = {'size':size,'seed':seed,'density':density,'sha256':digest,'grid':grid}
                for regime,start,goal in [('corner',(1,1),(size-2,size-2)),('local',local_start,local_goal)]:
                    cases.append({'case':key+'-'+regime,'map':key,'size':size,'seed':seed,'density':density,'regime':regime,'start':start,'goal':goal})
    rng = random.Random(20261121)
    rng.shuffle(cases)
    timings, metrics = [], []
    for index, case in enumerate(cases):
        grid = grids[case['map']]['grid']
        start, goal = case['start'], case['goal']
        distance = oracle_distances(grid,start).get(goal)
        paths = {}
        stats = {}
        for name, fn in algorithms.items():
            paths[name] = fn(grid,start,goal)
            validate(grid,start,goal,paths[name],distance)
            profiled, expanded, peak, pops = profile(grid,start,goal,name)
            assert profiled == paths[name], (case['case'],name)
            stats[name] = (expanded,peak,pops)
            for _ in range(3):
                fn(grid,start,goal)
        samples = {name:[] for name in algorithms}
        for round_index in range(7):
            order = list(algorithms)
            rng.shuffle(order)
            for position,name in enumerate(order):
                fn = algorithms[name]
                enabled = gc.isenabled()
                gc.disable()
                try:
                    before = time.perf_counter_ns()
                    for _ in range(10):
                        fn(grid,start,goal)
                    elapsed = time.perf_counter_ns()-before
                finally:
                    if enabled:
                        gc.enable()
                ns = elapsed/10
                samples[name].append(ns)
                timings.append({'case':case['case'],'algorithm':name,'round':round_index,'order':position,'calls':10,'batch_ns':elapsed,'ns_per_call':ns})
        for name in algorithms:
            expanded,peak,pops = stats[name]
            metrics.append({**case,'algorithm':name,'path_steps':distance,'expanded':expanded,'frontier_peak':peak,'pops':pops,'median_ns':statistics.median(samples[name]),'min_ns':min(samples[name]),'max_ns':max(samples[name])})
        if (index+1)%150 == 0:
            print(f'{index+1}/{len(cases)} paired cases complete', flush=True)
    write_csv(args.output/'timings.csv',timings)
    write_csv(args.output/'metrics.csv',metrics)
    (args.output/'grids.json').write_text(json.dumps(grids))
    (args.output/'cases.json').write_text(json.dumps(cases,indent=2))
    sources = [root/'benchmark.py',root/'PROTOCOL.md',root/'snapshot/maze.py',root/'snapshot/pathfinding.py']
    try:
        cpu = subprocess.check_output(['sysctl','-n','machdep.cpu.brand_string'],text=True).strip()
    except (OSError,subprocess.CalledProcessError):
        cpu = platform.processor()
    metadata = {'started_utc':started,'ended_utc':datetime.now(timezone.utc).isoformat(),'python':sys.version,'os':platform.platform(),'cpu':cpu,'architecture':platform.machine(),'clock':vars(time.get_clock_info('perf_counter')),'cases':len(cases),'grids':len(grids),'rounds':7,'batch_calls':10,'timed_searches':len(timings)*10,'warmup_calls':len(cases)*2*3,'fixture_checks':8,'validated_paths':len(metrics),'profile_path_matches':len(metrics),'source_sha256':{str(p.relative_to(root)):hashlib.sha256(p.read_bytes()).hexdigest() for p in sources},'assistance':'Experiment prepared and executed by Codex at the user request. No claim of independent student execution.'}
    (args.output/'metadata.json').write_text(json.dumps(metadata,indent=2))
    print(json.dumps(metadata,indent=2))


if __name__ == '__main__':
    main()
