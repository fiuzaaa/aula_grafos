import unittest
from collections import deque

import server


def final_step(steps):
    return steps[-1]


def path_labels(step):
    return [server.label(node) for node in step["path"]]


def unweighted_distance(graph, start, target):
    adjacency = server.build_adjacency(graph)
    queue = deque([(start, 0)])
    visited = {start}
    while queue:
        current, distance = queue.popleft()
        if current == target:
            return distance
        for neighbor in adjacency[current]:
            if neighbor["to"] not in visited:
                visited.add(neighbor["to"])
                queue.append((neighbor["to"], distance + 1))
    return None


class GraphSearchTests(unittest.TestCase):
    def test_bfs_finds_shortest_number_of_edges(self):
        sample = server.get_sample_graph("layers")
        graph = sample["graph"]
        steps = server.run_bfs(graph, sample["start"], sample["target"])
        path = final_step(steps)["path"]

        self.assertEqual(path_labels(final_step(steps)), ["A", "B", "E", "I"])
        self.assertEqual(len(path) - 1, unweighted_distance(graph, sample["start"], sample["target"]))

    def test_bfs_stops_when_target_is_discovered(self):
        sample = server.get_sample_graph("shortcut")
        graph = sample["graph"]
        steps = server.run_bfs(graph, sample["start"], sample["target"])

        self.assertEqual(path_labels(final_step(steps)), ["A", "G"])
        self.assertIn("Destino descoberto", [step["title"] for step in steps])

    def test_dfs_uses_lifo_depth_first_order(self):
        sample = server.get_sample_graph("deep_branch")
        steps = server.run_dfs(sample["graph"], sample["start"], sample["target"])
        explored = [step["current"] for step in steps if step["title"] == "Entra no no"]

        self.assertEqual([server.label(node) for node in explored[:5]], ["A", "B", "C", "D", "E"])
        self.assertEqual(path_labels(final_step(steps)), ["A", "B", "C", "D", "E", "J"])

    def test_dfs_does_not_pre_discover_sibling_before_descending(self):
        graph = {
            "nodes": [{"id": index, "label": server.label(index)} for index in range(4)],
            "edges": [
                {"a": 0, "b": 1, "weight": 1},
                {"a": 0, "b": 2, "weight": 1},
                {"a": 1, "b": 2, "weight": 1},
                {"a": 2, "b": 3, "weight": 1},
            ],
        }
        steps = server.run_dfs(graph, 0, 2)

        self.assertEqual(path_labels(final_step(steps)), ["A", "B", "C"])

    def test_dijkstra_finds_minimum_weight_path(self):
        sample = server.get_sample_graph("weighted")
        steps = server.run_dijkstra(sample["graph"], sample["start"], sample["target"])
        final = final_step(steps)

        self.assertEqual(path_labels(final), ["A", "B", "D", "F", "G", "H"])
        self.assertEqual(final["cost"], 10)

    def test_dijkstra_rejects_negative_weights(self):
        graph = {
            "nodes": [{"id": index, "label": server.label(index)} for index in range(3)],
            "edges": [
                {"a": 0, "b": 1, "weight": 2},
                {"a": 1, "b": 2, "weight": -5},
            ],
        }

        with self.assertRaises(ValueError):
            server.run_dijkstra(graph, 0, 2)


if __name__ == "__main__":
    unittest.main()
