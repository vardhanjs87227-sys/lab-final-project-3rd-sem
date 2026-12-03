"""Small, dependency-free tests for the Link Prediction project."""

import tempfile
import unittest
from pathlib import Path

from link_prediction import (
    build_graph,
    get_missing_edges,
    jaccard_score,
    rank_jaccard,
    rank_katz,
    run_prediction,
)


class LinkPredictionTests(unittest.TestCase):
    def make_graph_file(self, folder, content):
        path = Path(folder) / "small_graph.txt"
        path.write_text(content, encoding="utf-8")
        return path

    def test_undirected_edges_and_duplicate_handling(self):
        with tempfile.TemporaryDirectory() as folder:
            path = self.make_graph_file(
                folder,
                "1 2 9\n2 1 3\n2 2 5\n2 3 1\n"
            )
            graph = build_graph(path)
            self.assertEqual(graph[1], {2})
            self.assertEqual(graph[2], {1, 3})
            self.assertEqual(graph[3], {2})

    def test_missing_edges_are_unique(self):
        graph = {1: {2}, 2: {1, 3}, 3: {2}}
        self.assertEqual(get_missing_edges(graph), [(1, 3)])

    def test_jaccard_score(self):
        graph = {
            1: {2, 3},
            2: {1, 3, 4},
            3: {1, 2, 4},
            4: {2, 3},
        }
        # Nodes 1 and 4 have the same two neighbors, so intersection and union are both size 2.
        self.assertAlmostEqual(jaccard_score(graph, 1, 4), 1.0)

    def test_jaccard_ranking(self):
        graph = {1: {2}, 2: {1, 3}, 3: {2, 4}, 4: {3}}
        missing = get_missing_edges(graph)
        results = rank_jaccard(graph, missing, 2)
        self.assertEqual(len(results), 2)
        self.assertGreaterEqual(results[0][1], results[1][1])

    def test_katz_returns_ranked_missing_edges(self):
        graph = {1: {2}, 2: {1, 3}, 3: {2, 4}, 4: {3}}
        missing = get_missing_edges(graph)
        results = rank_katz(graph, missing, 10, beta=0.1, max_length=6)
        self.assertEqual({edge for edge, score in results}, set(missing))
        self.assertTrue(all(score >= 0 for edge, score in results))
        self.assertEqual(
            results,
            sorted(results, key=lambda item: (-item[1], item[0][0], item[0][1]))
        )

    def test_output_files_created(self):
        with tempfile.TemporaryDirectory() as folder:
            input_path = self.make_graph_file(
                folder, "1 2 1\n2 3 1\n3 4 1\n"
            )
            output_dir = Path(folder) / "output"
            run_prediction(input_path, k=2, output_dir=output_dir)
            self.assertTrue((output_dir / "Jaccard.txt").is_file())
            self.assertTrue((output_dir / "Katz.txt").is_file())
            self.assertLessEqual(
                len((output_dir / "Jaccard.txt").read_text().splitlines()), 2
            )
            self.assertLessEqual(
                len((output_dir / "Katz.txt").read_text().splitlines()), 2
            )


if __name__ == "__main__":
    unittest.main(verbosity=2)
