"""Analyze a task DAG and estimate downstream rebuild impact."""
from __future__ import annotations

import argparse
import heapq
import json
import math
import sys
from collections import deque
from pathlib import Path


def analyze(tasks: list[dict], changed: list[str]) -> dict:
    """Return deterministic execution order, impact, and unlimited-worker timing."""
    if not isinstance(tasks, list) or not isinstance(changed, list):
        raise ValueError('tasks and changed must be arrays')
    dependencies: dict[str, tuple[str, ...]] = {}
    duration: dict[str, float] = {}
    for task in tasks:
        if not isinstance(task, dict):
            raise ValueError('each task must be an object')
        name = task.get('id')
        parents = task.get('depends_on', [])
        minutes = task.get('duration_minutes', 0)
        if not isinstance(name, str) or not name.strip():
            raise ValueError('task ID must be a nonempty string')
        if name in dependencies:
            raise ValueError(f'duplicate task: {name}')
        if (not isinstance(parents, list) or any(not isinstance(p, str) for p in parents)
                or len(set(parents)) != len(parents)):
            raise ValueError(f'invalid or duplicate dependencies: {name}')
        if isinstance(minutes, bool) or not isinstance(minutes, (int, float)) or not math.isfinite(minutes) or minutes < 0:
            raise ValueError(f'invalid duration: {name}')
        dependencies[name] = tuple(sorted(parents))
        duration[name] = minutes

    children: dict[str, list[str]] = {name: [] for name in dependencies}
    for name, parents in dependencies.items():
        for parent in parents:
            if parent not in dependencies:
                raise ValueError(f'unknown dependency: {parent} (referenced by {name})')
            children[parent].append(name)
    if any(not isinstance(name, str) or name not in dependencies for name in changed):
        raise ValueError('changed contains an unknown or invalid task ID')

    indegree = {name: len(parents) for name, parents in dependencies.items()}
    ready = [name for name, degree in indegree.items() if degree == 0]
    heapq.heapify(ready)
    order: list[str] = []
    while ready:
        name = heapq.heappop(ready)
        order.append(name)
        for child in children[name]:
            indegree[child] -= 1
            if indegree[child] == 0:
                heapq.heappush(ready, child)
    if len(order) != len(dependencies):
        blocked = sorted(name for name, degree in indegree.items() if degree)
        raise ValueError('cycle detected; blocked tasks: ' + ', '.join(blocked))

    changed_set = set(changed)
    affected = set(changed_set)
    queue = deque(sorted(affected))
    while queue:
        for child in children[queue.popleft()]:
            if child not in affected:
                affected.add(child)
                queue.append(child)

    def timing(selected: set[str]) -> tuple[float, list[str], dict[str, float]]:
        # Parents outside selected are assumed to have available materializations.
        finish: dict[str, float] = {}
        predecessor: dict[str, str | None] = {}
        for name in order:
            if name not in selected:
                continue
            parents = [p for p in dependencies[name] if p in selected]
            parent = min(parents, key=lambda p: (-finish[p], p)) if parents else None
            predecessor[name] = parent
            finish[name] = duration[name] + (finish[parent] if parent is not None else 0)
        if not finish:
            return 0, [], {}
        end = min(finish, key=lambda name: (-finish[name], name))
        path = []
        current: str | None = end
        while current is not None:
            path.append(current)
            current = predecessor[current]
        return finish[end], list(reversed(path)), finish

    full_minutes, full_path, _ = timing(set(dependencies))
    rebuild_minutes, rebuild_path, rebuild_finish = timing(affected)
    return {
        'task_count': len(order),
        'topological_order': order,
        'changed': sorted(changed_set),
        'downstream_affected': [name for name in order if name in affected and name not in changed_set],
        'rebuild_order': [name for name in order if name in affected],
        'full_critical_path': full_path,
        'full_lower_bound_minutes': full_minutes,
        'rebuild_critical_path': rebuild_path,
        'rebuild_lower_bound_minutes': rebuild_minutes,
        'rebuild_serial_minutes': sum(duration[name] for name in order if name in affected),
        'rebuild_earliest_finish_minutes': rebuild_finish,
    }


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('input', type=Path, help='JSON task graph and changed task IDs')
    args = parser.parse_args(argv)
    try:
        payload = json.loads(args.input.read_text(encoding='utf-8'))
        if not isinstance(payload, dict) or 'tasks' not in payload or 'changed' not in payload:
            raise ValueError('input must contain tasks and changed')
        result = analyze(payload['tasks'], payload['changed'])
        print(json.dumps(result, indent=2, allow_nan=False))
    except (OSError, ValueError, OverflowError) as exc:
        print(f'Error: {exc}', file=sys.stderr)
        return 2
    return 0


if __name__ == '__main__':
    raise SystemExit(main())
