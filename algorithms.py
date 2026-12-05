# ==========================================================
# Project: Knight's Shortest Path Planner
# File: algorithms.py
# Description:
# BFS and DFS Search Algorithms
# Live Search Events for GUI Visualization
# ==========================================================

from collections import deque
from time import perf_counter

from board import get_valid_moves, is_valid_position


# ==========================================================
# INPUT VALIDATION
# ==========================================================

def validate_input(start, goal, obstacles=None):
    """Validate and normalize search inputs."""

    if not is_valid_position(start):
        raise ValueError("Invalid starting position!")

    if not is_valid_position(goal):
        raise ValueError("Invalid goal position!")

    start = tuple(start)
    goal = tuple(goal)

    if obstacles is None:
        obstacles = set()

    else:
        try:
            obstacle_list = list(obstacles)

        except TypeError as exc:
            raise ValueError("Invalid obstacles!") from exc

        normalized_obstacles = set()

        for obstacle in obstacle_list:

            if not is_valid_position(obstacle):
                raise ValueError(
                    f"Invalid obstacle position: {obstacle}"
                )

            normalized_obstacles.add(tuple(obstacle))

        obstacles = normalized_obstacles

    if start in obstacles:
        raise ValueError(
            "Start position cannot be an obstacle!"
        )

    if goal in obstacles:
        raise ValueError(
            "Goal position cannot be an obstacle!"
        )

    return start, goal, obstacles


# ==========================================================
# PATH RECONSTRUCTION
# ==========================================================

def reconstruct_path(parent, goal):
    """Reconstruct the path from start to goal."""

    if goal not in parent:
        return []

    path = []
    current = goal

    while current is not None:

        path.append(current)
        current = parent[current]

    path.reverse()

    return path


# ==========================================================
# RESULT BUILDER
# ==========================================================

def build_result(
    algorithm_name,
    path,
    explored,
    start_time
):
    """Build the final search result."""

    execution_time = (
        perf_counter() - start_time
    ) * 1000

    return {
        "algorithm": algorithm_name,
        "path": path,
        "found": bool(path),
        "path_length": len(path) - 1 if path else None,
        "explored": explored,
        "explored_count": len(explored),
        "execution_time": execution_time,
    }


# ==========================================================
# BREADTH FIRST SEARCH (BFS)
# ==========================================================

def bfs(start, goal, obstacles=None):
    """
    Breadth First Search.

    Uses Queue (FIFO).

    BFS finds the shortest path in an unweighted board.
    """

    start, goal, obstacles = validate_input(
        start,
        goal,
        obstacles
    )

    start_time = perf_counter()

    # Frontier: nodes waiting to be explored
    queue = deque([start])

    # Visited nodes
    visited = {start}

    # Parent tracking
    parent = {start: None}

    # Expanded nodes
    explored = []

    while queue:

        # Execute: remove first node from Frontier
        current = queue.popleft()

        # Expanded
        explored.append(current)

        # Goal reached
        if current == goal:
            break

        # Generate children
        for neighbor in get_valid_moves(
            current,
            obstacles
        ):

            if neighbor not in visited:

                visited.add(neighbor)

                parent[neighbor] = current

                queue.append(neighbor)

    path = reconstruct_path(parent, goal)

    return build_result(
        "BFS",
        path,
        explored,
        start_time
    )


# ==========================================================
# DEPTH FIRST SEARCH (DFS)
# ==========================================================

def dfs(start, goal, obstacles=None):
    """
    Depth First Search.

    Uses Stack (LIFO).
    """

    start, goal, obstacles = validate_input(
        start,
        goal,
        obstacles
    )

    start_time = perf_counter()

    # Visited nodes
    visited = {start}

    # Parent tracking
    parent = {start: None}

    # Expanded nodes
    explored = []

    # Stack stores current node and its remaining moves
    stack = [
        (
            start,
            iter(get_valid_moves(start, obstacles))
        )
    ]

    while stack:

        current, moves = stack[-1]

        if current not in explored:

            explored.append(current)

            if current == goal:
                break

        try:
            neighbor = next(moves)

        except StopIteration:

            stack.pop()
            continue

        if neighbor in visited:
            continue

        visited.add(neighbor)

        parent[neighbor] = current

        if neighbor == goal:

            # Goal discovered
            explored.append(neighbor)
            break

        stack.append(
            (
                neighbor,
                iter(
                    get_valid_moves(
                        neighbor,
                        obstacles
                    )
                )
            )
        )

    path = reconstruct_path(parent, goal)

    return build_result(
        "DFS",
        path,
        explored,
        start_time
    )


# ==========================================================
# LIVE SEARCH VISUALIZATION
# ==========================================================

def _create_visual_event(
    event_type,
    current,
    discovered,
    expanded,
    expansion_order,
    frontier,
    executing=None,
    children=None,
    parent=None
):
    """
    Create a complete snapshot for the GUI.

    event_type:
        start
        execute
        children
        expanded
        done

    frontier:
        Nodes waiting to be processed.

    executing:
        The node currently being processed.

    expanded:
        Nodes whose processing has finished.

    children:
        Newly discovered children.

    parent:
        Mapping child -> parent.
    """

    parent = parent or {}

    return {

        "type": event_type,

        "current": current,

        "executing": executing,

        "discovered": set(discovered),

        "expanded": list(expanded),

        "expansion_order": dict(expansion_order),

        "frontier": list(frontier),

        "children": list(children or []),

        "parent": dict(parent),

        "parent_edges": [
            (parent_node, child)
            for child, parent_node in parent.items()
            if parent_node is not None
        ],

    }


# ==========================================================
# LIVE SEARCH RESULT
# ==========================================================

def _create_visual_result(
    algorithm_name,
    path,
    expanded,
    execution_time,
    parent
):
    """Create the final result for live search."""

    return {

        "algorithm": algorithm_name,

        "path": path,

        "found": bool(path),

        "path_length": (
            len(path) - 1 if path else None
        ),

        "explored": list(expanded),

        "explored_count": len(expanded),

        "execution_time": execution_time * 1000,

        "parent": dict(parent),

        "parent_edges": [
            (parent_node, child)
            for child, parent_node in parent.items()
            if parent_node is not None
        ],

    }


# ==========================================================
# BREADTH FIRST SEARCH LIVE STEPS
# ==========================================================

def bfs_steps(start, goal, obstacles=None):
    """
    BFS generator for live GUI visualization.

    Each node produces:

    1. Execute
    2. Children discovered
    3. Expanded

    Uses Queue (FIFO).
    """

    start, goal, obstacles = validate_input(
        start,
        goal,
        obstacles
    )

    # Frontier
    queue = deque([start])

    # Discovered nodes
    discovered = {start}

    # Parent tracking
    parent = {start: None}

    # Expanded nodes
    expanded = []

    # Expansion order
    expansion_order = {}

    # Initial event
    yield _create_visual_event(
        "start",
        start,
        discovered,
        expanded,
        expansion_order,
        queue,
        executing=None,
        parent=parent
    )

    execution_time = 0.0

    segment_start = perf_counter()

    while queue:

        # ==========================================
        # STEP 1: EXECUTE
        # ==========================================

        current = queue.popleft()

        execution_time += (
            perf_counter() - segment_start
        )

        yield _create_visual_event(
            "execute",
            current,
            discovered,
            expanded,
            expansion_order,
            queue,
            executing=current,
            parent=parent
        )

        segment_start = perf_counter()

        # ==========================================
        # STEP 2: GENERATE CHILDREN
        # ==========================================

        children = []

        if current != goal:

            for neighbor in get_valid_moves(
                current,
                obstacles
            ):

                if neighbor not in discovered:

                    discovered.add(neighbor)

                    parent[neighbor] = current

                    queue.append(neighbor)

                    children.append(neighbor)

        execution_time += (
            perf_counter() - segment_start
        )

        yield _create_visual_event(
            "children",
            current,
            discovered,
            expanded,
            expansion_order,
            queue,
            executing=current,
            children=children,
            parent=parent
        )

        segment_start = perf_counter()

        # ==========================================
        # STEP 3: MOVE TO EXPANDED
        # ==========================================

        expanded.append(current)

        expansion_order[current] = len(expanded)

        execution_time += (
            perf_counter() - segment_start
        )

        yield _create_visual_event(
            "expanded",
            current,
            discovered,
            expanded,
            expansion_order,
            queue,
            executing=None,
            parent=parent
        )

        segment_start = perf_counter()

        # ==========================================
        # CHECK GOAL
        # ==========================================

        if current == goal:
            break

    # ==========================================
    # FINAL RESULT
    # ==========================================

    execution_time += (
        perf_counter() - segment_start
    )

    path = reconstruct_path(parent, goal)

    result = _create_visual_result(
        "BFS",
        path,
        expanded,
        execution_time,
        parent
    )

    final_event = _create_visual_event(
        "done",
        goal if path else None,
        discovered,
        expanded,
        expansion_order,
        [],
        executing=None,
        parent=parent
    )

    final_event["result"] = result

    final_event["path"] = list(path)

    yield final_event


# ==========================================================
# DEPTH FIRST SEARCH LIVE STEPS
# ==========================================================

def dfs_steps(start, goal, obstacles=None):
    """
    DFS generator for live GUI visualization.

    Each node produces:

    1. Execute
    2. Children discovered
    3. Expanded

    Uses Stack (LIFO).
    """

    start, goal, obstacles = validate_input(
        start,
        goal,
        obstacles
    )

    # Frontier
    stack = [start]

    # Discovered nodes
    discovered = {start}

    # Parent tracking
    parent = {start: None}

    # Expanded nodes
    expanded = []

    # Expansion order
    expansion_order = {}

    # Initial event
    yield _create_visual_event(
        "start",
        start,
        discovered,
        expanded,
        expansion_order,
        stack,
        executing=None,
        parent=parent
    )

    execution_time = 0.0

    segment_start = perf_counter()

    while stack:

        # ==========================================
        # STEP 1: EXECUTE
        # ==========================================

        current = stack.pop()

        execution_time += (
            perf_counter() - segment_start
        )

        yield _create_visual_event(
            "execute",
            current,
            discovered,
            expanded,
            expansion_order,
            stack,
            executing=current,
            parent=parent
        )

        segment_start = perf_counter()

        # ==========================================
        # STEP 2: GENERATE CHILDREN
        # ==========================================

        children = []

        if current != goal:

            neighbors = get_valid_moves(
                current,
                obstacles
            )

            # Reverse insertion order:
            # The first neighbor will be popped first.
            for neighbor in reversed(neighbors):

                if neighbor not in discovered:

                    discovered.add(neighbor)

                    parent[neighbor] = current

                    stack.append(neighbor)

                    children.append(neighbor)

        execution_time += (
            perf_counter() - segment_start
        )

        yield _create_visual_event(
            "children",
            current,
            discovered,
            expanded,
            expansion_order,
            stack,
            executing=current,
            children=children,
            parent=parent
        )

        segment_start = perf_counter()

        # ==========================================
        # STEP 3: MOVE TO EXPANDED
        # ==========================================

        expanded.append(current)

        expansion_order[current] = len(expanded)

        execution_time += (
            perf_counter() - segment_start
        )

        yield _create_visual_event(
            "expanded",
            current,
            discovered,
            expanded,
            expansion_order,
            stack,
            executing=None,
            parent=parent
        )

        segment_start = perf_counter()

        # ==========================================
        # CHECK GOAL
        # ==========================================

        if current == goal:
            break

    # ==========================================
    # FINAL RESULT
    # ==========================================

    execution_time += (
        perf_counter() - segment_start
    )

    path = reconstruct_path(parent, goal)

    result = _create_visual_result(
        "DFS",
        path,
        expanded,
        execution_time,
        parent
    )

    final_event = _create_visual_event(
        "done",
        goal if path else None,
        discovered,
        expanded,
        expansion_order,
        [],
        executing=None,
        parent=parent
    )

    final_event["result"] = result

    final_event["path"] = list(path)

    yield final_event