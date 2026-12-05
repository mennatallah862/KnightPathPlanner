# ==========================================================
# Project: Knight's Shortest Path Planner
# File: test_algorithms.py
# Description: Testing BFS and DFS algorithms
# ==========================================================

import unittest

from algorithms import bfs, dfs


class TestAlgorithms(unittest.TestCase):

    # ------------------------------------------------------
    # Helper: Check whether a path follows Knight movements
    # ------------------------------------------------------

    def assert_valid_path(
        self, path, start, goal, obstacles=None
    ):

        obstacles = obstacles or set()

        self.assertTrue(path)

        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)

        for current, next_position in zip(
            path, path[1:]
        ):

            row_difference = abs(
                current[0] - next_position[0]
            )

            col_difference = abs(
                current[1] - next_position[1]
            )

            self.assertIn(
                (row_difference, col_difference),
                [(1, 2), (2, 1)]
            )

            self.assertNotIn(next_position, obstacles)


    # ------------------------------------------------------
    # Test 1: BFS finds a valid path
    # ------------------------------------------------------

    def test_bfs_finds_path(self):

        start = (0, 0)
        goal = (7, 7)

        result = bfs(start, goal)

        self.assertTrue(result["found"])

        self.assert_valid_path(
            result["path"], start, goal
        )


    # ------------------------------------------------------
    # Test 2: DFS finds a valid path
    # ------------------------------------------------------

    def test_dfs_finds_path(self):

        start = (0, 0)
        goal = (7, 7)

        result = dfs(start, goal)

        self.assertTrue(result["found"])

        self.assert_valid_path(
            result["path"], start, goal
        )


    # ------------------------------------------------------
    # Test 3: BFS finds the shortest path
    # ------------------------------------------------------

    def test_bfs_is_not_longer_than_dfs(self):

        start = (0, 0)
        goal = (7, 7)

        bfs_result = bfs(start, goal)

        dfs_result = dfs(start, goal)

        self.assertTrue(bfs_result["found"])
        self.assertTrue(dfs_result["found"])

        self.assertLessEqual(
            bfs_result["path_length"],
            dfs_result["path_length"]
        )


    # ------------------------------------------------------
    # Test 4: Both algorithms respect obstacles
    # ------------------------------------------------------

    def test_obstacles(self):

        start = (0, 0)
        goal = (1, 2)

        obstacles = {(2, 1)}

        for algorithm in (bfs, dfs):

            with self.subTest(
                algorithm=algorithm.__name__
            ):

                result = algorithm(
                    start, goal, obstacles
                )

                self.assertTrue(result["found"])

                self.assert_valid_path(
                    result["path"],
                    start,
                    goal,
                    obstacles
                )


    # ------------------------------------------------------
    # Test 5: No path is available
    # ------------------------------------------------------

    def test_no_path_available(self):

        start = (0, 0)
        goal = (7, 7)

        # Block both possible moves from the start
        obstacles = {
            (1, 2),
            (2, 1)
        }

        for algorithm in (bfs, dfs):

            with self.subTest(
                algorithm=algorithm.__name__
            ):

                result = algorithm(
                    start, goal, obstacles
                )

                self.assertFalse(result["found"])
                self.assertEqual(result["path"], [])
                self.assertIsNone(result["path_length"])


    # ------------------------------------------------------
    # Test 6: Start equals Goal
    # ------------------------------------------------------

    def test_start_equals_goal(self):

        start = (3, 3)

        for algorithm in (bfs, dfs):

            with self.subTest(
                algorithm=algorithm.__name__
            ):

                result = algorithm(start, start)

                self.assertTrue(result["found"])

                self.assertEqual(
                    result["path"], [start]
                )

                self.assertEqual(
                    result["path_length"], 0
                )


    # ------------------------------------------------------
    # Test 7: Algorithm result information
    # ------------------------------------------------------

    def test_result_information(self):

        start = (0, 0)
        goal = (7, 7)

        for algorithm in (bfs, dfs):

            with self.subTest(
                algorithm=algorithm.__name__
            ):

                result = algorithm(start, goal)

                self.assertIn("algorithm", result)
                self.assertIn("path", result)
                self.assertIn("found", result)
                self.assertIn("path_length", result)
                self.assertIn("explored", result)
                self.assertIn("explored_count", result)
                self.assertIn("execution_time", result)

                self.assertEqual(
                    result["explored_count"],
                    len(result["explored"])
                )

                self.assertGreaterEqual(
                    result["execution_time"], 0
                )


    # ------------------------------------------------------
    # Test 8: Invalid start position
    # ------------------------------------------------------

    def test_invalid_start(self):

        with self.assertRaises(ValueError):

            bfs((8, 0), (7, 7))

        with self.assertRaises(ValueError):

            dfs((8, 0), (7, 7))


    # ------------------------------------------------------
    # Test 9: Invalid goal position
    # ------------------------------------------------------

    def test_invalid_goal(self):

        with self.assertRaises(ValueError):

            bfs((0, 0), (8, 7))

        with self.assertRaises(ValueError):

            dfs((0, 0), (8, 7))


    # ------------------------------------------------------
    # Test 10: Start cannot be an obstacle
    # ------------------------------------------------------

    def test_start_cannot_be_obstacle(self):

        obstacles = {(0, 0)}

        for algorithm in (bfs, dfs):

            with self.subTest(
                algorithm=algorithm.__name__
            ):

                with self.assertRaises(ValueError):

                    algorithm(
                        (0, 0),
                        (7, 7),
                        obstacles
                    )


    # ------------------------------------------------------
    # Test 11: Invalid obstacle
    # ------------------------------------------------------

    def test_invalid_obstacle(self):

        obstacles = {(8, 0)}

        for algorithm in (bfs, dfs):

            with self.subTest(
                algorithm=algorithm.__name__
            ):

                with self.assertRaises(ValueError):

                    algorithm(
                        (0, 0),
                        (7, 7),
                        obstacles
                    )


# ==========================================================
# Run all tests
# ==========================================================

if __name__ == "__main__":

    unittest.main(verbosity=2)