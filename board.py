# ==================================================
# Project: Knight's Shortest Path Planner
# File: board.py
# Description: Chessboard rules and Knight movements
# ==================================================


# Chessboard configuration
BOARD_SIZE = 8


# All possible Knight movements
# Each movement = (row_change, column_change)

KNIGHT_MOVES = [
    (-2, -1),
    (-2,  1),
    (-1, -2),
    (-1,  2),
    ( 1, -2),
    ( 1,  2),
    ( 2, -1),
    ( 2,  1)
]


# --------------------------------------------------
# Function 1: Check if a position is inside the board
# --------------------------------------------------

def is_valid_position(position):

    if not isinstance(position, (tuple, list)):
        return False

    if len(position) != 2:
        return False

    row, col = position

    if not all(
        isinstance(value, int) and not isinstance(value, bool)
        for value in (row, col)
    ):
        return False

    return (
        0 <= row < BOARD_SIZE and
        0 <= col < BOARD_SIZE
    )


# --------------------------------------------------
# Function 2: Get all valid Knight movements
# --------------------------------------------------

def get_valid_moves(position, obstacles=None):

    # Validate the current position
    if not is_valid_position(position):
        raise ValueError("Invalid Knight position!")

    # Convert position to tuple
    position = tuple(position)

    # Handle obstacles
    if obstacles is None:
        obstacles = set()
    else:
        try:
            obstacles = set(obstacles)
        except TypeError:
            raise ValueError("Invalid obstacles!")

    # Validate all obstacles
    for obstacle in obstacles:

        if not is_valid_position(obstacle):
            raise ValueError(
                f"Invalid obstacle position: {obstacle}"
            )

    row, col = position

    valid_moves = []

    # Check all eight possible movements
    for row_change, col_change in KNIGHT_MOVES:

        new_row = row + row_change
        new_col = col + col_change

        new_position = (new_row, new_col)

        # Check board boundaries
        if not is_valid_position(new_position):
            continue

        # Check obstacles
        if new_position in obstacles:
            continue

        # Add valid movement
        valid_moves.append(new_position)

    return valid_moves


# --------------------------------------------------
# Function 3: Display the valid moves
# --------------------------------------------------

def display_moves(position, obstacles=None):

    moves = get_valid_moves(position, obstacles)

    print(f"Knight Position: {position}")

    print("Available Moves:")

    if not moves:
        print("No valid moves available.")

    else:
        for move in moves:
            print(move)

    print(f"Total Valid Moves: {len(moves)}")