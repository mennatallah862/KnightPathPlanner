# ==========================================================
# Project: Knight's Shortest Path Planner
# File: test_live_search.py
# Description: Testing Live BFS and DFS Events
# ==========================================================

import unittest

from algorithms import bfs_steps, dfs_steps


class TestLiveSearch(unittest.TestCase):

    def check_valid_path(self, path, start, goal, obstacles):

        self.assertTrue(path)

        self.assertEqual(path[0], start)
        self.assertEqual(path[-1], goal)

        for current, next_position in zip(path, path[1:]):

            row_diff = abs(current[0] - next_position[0])
            col_diff = abs(current[1] - next_position[1])

            self.assertIn(
                (row_diff, col_diff),
                [(1, 2), (2, 1)]
            )

            self.assertNotIn(next_position, obstacles)

    # Test 1: BFS live events

    def test_bfs_events(self):

        events = list(
            bfs_steps((0, 0), (7, 7))
        )

        self.assertEqual(events[0]["type"], "start")
        self.assertEqual(events[-1]["type"], "done")

        result = events[-1]["result"]

        self.assertTrue(result["found"])

        self.check_valid_path(
            result["path"],
            (0, 0),
            (7, 7),
            set()
        )

    # Test 2: DFS live events

    def test_dfs_events(self):

        events = list(
            dfs_steps((0, 0), (7, 7))
        )

        self.assertEqual(events[0]["type"], "start")
        self.assertEqual(events[-1]["type"], "done")

        result = events[-1]["result"]

        self.assertTrue(result["found"])

        self.check_valid_path(
            result["path"],
            (0, 0),
            (7, 7),
            set()
        )

    # Test 3: BFS returns the shortest path

    def test_bfs_shortest_path(self):

        bfs_result = list(
            bfs_steps((0, 0), (7, 7))
        )[-1]["result"]

        dfs_result = list(
            dfs_steps((0, 0), (7, 7))
        )[-1]["result"]

        self.assertLessEqual(
            bfs_result["path_length"],
            dfs_result["path_length"]
        )

    # Test 4: Obstacles are respected

    def test_obstacles(self):

        start = (0, 0)
        goal = (7, 7)

        obstacles = {
            (1, 2),
            (2, 1)
        }

        for algorithm in (bfs_steps, dfs_steps):

            events = list(
                algorithm(start, goal, obstacles)
            )

            result = events[-1]["result"]

            for position in result["path"]:
                self.assertNotIn(position, obstacles)

    # Test 5: No path available

    def test_no_path(self):

        obstacles = {
            (1, 2),
            (2, 1)
        }

        for algorithm in (bfs_steps, dfs_steps):

            events = list(
                algorithm((0, 0), (7, 7), obstacles)
            )

            result = events[-1]["result"]

            self.assertFalse(result["found"])
            self.assertEqual(result["path"], [])

    # Test 6: Start equals Goal

    def test_start_equals_goal(self):

        for algorithm in (bfs_steps, dfs_steps):

            events = list(
                algorithm((3, 3), (3, 3))
            )

            result = events[-1]["result"]

            self.assertTrue(result["found"])
            self.assertEqual(result["path"], [(3, 3)])
            self.assertEqual(result["path_length"], 0)

    # Test 7: Expansion order

    def test_expansion_order(self):

        events = list(
            bfs_steps((0, 0), (7, 7))
        )

        for event in events:

            if event["type"] == "expand":

                self.assertEqual(
                    len(event["expanded"]),
                    len(event["expansion_order"])
                )

                self.assertEqual(
                    event["expansion_order"][event["current"]],
                    len(event["expanded"])
                )

    # Test 8: Execution time is valid

    def test_execution_time(self):

        for algorithm in (bfs_steps, dfs_steps):

            events = list(
                algorithm((0, 0), (7, 7))
            )

            result = events[-1]["result"]

            self.assertGreaterEqual(
                result["execution_time"],
                0
            )


if __name__ == "__main__":

    unittest.main(verbosity=2)