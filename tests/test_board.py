# ==================================================
# Project: Knight's Shortest Path Planner
# File: test_board.py
# Description: Testing chessboard functions
# ==================================================

import unittest
from io import StringIO
from contextlib import redirect_stdout

from board import (
    is_valid_position,
    get_valid_moves,
    display_moves
)


class TestBoard(unittest.TestCase):

    # ----------------------------------------------
    # Test 1: Valid positions
    # ----------------------------------------------

    def test_valid_positions(self):

        self.assertTrue(is_valid_position((0, 0)))
        self.assertTrue(is_valid_position((7, 7)))
        self.assertTrue(is_valid_position((4, 4)))
        self.assertTrue(is_valid_position((0, 7)))


    # ----------------------------------------------
    # Test 2: Invalid positions
    # ----------------------------------------------

    def test_invalid_positions(self):

        invalid_positions = [
            (-1, 0),
            (0, -1),
            (8, 0),
            (0, 8),
            (10, 10),
            (1.5, 2),
            (True, 0),
            (1,),
            "A1",
            None
        ]

        for position in invalid_positions:

            with self.subTest(position=position):

                self.assertFalse(
                    is_valid_position(position)
                )


    # ----------------------------------------------
    # Test 3: Knight at a corner
    # ----------------------------------------------

    def test_corner_moves(self):

        moves = get_valid_moves((0, 0))

        expected_moves = [
            (1, 2),
            (2, 1)
        ]

        self.assertEqual(moves, expected_moves)


    # ----------------------------------------------
    # Test 4: Knight at the center
    # ----------------------------------------------

    def test_center_moves(self):

        moves = get_valid_moves((4, 4))

        self.assertEqual(len(moves), 8)


    # ----------------------------------------------
    # Test 5: All moves follow Knight rules
    # ----------------------------------------------

    def test_knight_movement_rules(self):

        start = (4, 4)

        moves = get_valid_moves(start)

        for row, col in moves:

            row_difference = abs(row - start[0])
            col_difference = abs(col - start[1])

            self.assertIn(
                (row_difference, col_difference),
                [(1, 2), (2, 1)]
            )


    # ----------------------------------------------
    # Test 6: Single obstacle
    # ----------------------------------------------

    def test_single_obstacle(self):

        obstacles = {(1, 2)}

        moves = get_valid_moves(
            (0, 0),
            obstacles
        )

        self.assertEqual(moves, [(2, 1)])


    # ----------------------------------------------
    # Test 7: Multiple obstacles
    # ----------------------------------------------

    def test_multiple_obstacles(self):

        obstacles = {
            (1, 2),
            (2, 1)
        }

        moves = get_valid_moves(
            (0, 0),
            obstacles
        )

        self.assertEqual(moves, [])


    # ----------------------------------------------
    # Test 8: Invalid starting position
    # ----------------------------------------------

    def test_invalid_start_position(self):

        with self.assertRaises(ValueError):

            get_valid_moves((8, 0))


    # ----------------------------------------------
    # Test 9: Invalid obstacle position
    # ----------------------------------------------

    def test_invalid_obstacle(self):

        with self.assertRaises(ValueError):

            get_valid_moves(
                (0, 0),
                {(8, 0)}
            )


    # ----------------------------------------------
    # Test 10: Display moves
    # ----------------------------------------------

    def test_display_moves(self):

        output = StringIO()

        with redirect_stdout(output):

            display_moves((0, 0))

        result = output.getvalue()

        self.assertIn("Knight Position", result)
        self.assertIn("Total Valid Moves: 2", result)


# ==============================================
# Run all tests
# ==============================================

if __name__ == "__main__":

    unittest.main(verbosity=2)