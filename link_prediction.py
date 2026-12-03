"""
Link Prediction - Chanakya University Laboratory Examination 3

Usage:
    python link_prediction.py
    python link_prediction.py contact-high-school-proj-graph.txt
    python link_prediction.py contact-high-school-proj-graph.txt 50

The input file must contain one edge per line in the format:
    node1 node2 weight

The edge weight is ignored. The graph is undirected.
No graph libraries or third-party packages are used.
"""

from pathlib import Path
import sys


# ----------------------------- Settings ------------------------------------

BETA = 0.1
DEFAULT_K = 10
EXPECTED_NODE_COUNT = 327
DEFAULT_INPUT = "contact-high-school-proj-graph.txt"


# -------------------------- Part 1: Build graph ----------------------------

def build_graph(filename, expected_node_count=None):
    """Read an edge file and return an undirected adjacency-list graph."""
    graph = {}

    with open(filename, "r", encoding="utf-8") as file:
        for line_number, line in enumerate(file, start=1):
            line = line.strip()

            # Ignore blank lines.
            if not line:
                continue

            parts = line.split()
            if len(parts) != 3:
                raise ValueError(
                    f"Line {line_number}: expected 'node1 node2 weight'."
                )

            try:
                u, v = int(parts[0]), int(parts[1])
                int(parts[2])  # Read the weight, but do not use its value.
            except ValueError as error:
                raise ValueError(
                    f"Line {line_number}: node IDs and weight must be integers."
                ) from error

            # The project does not allow self-edges.
            if u == v:
                continue

            graph.setdefault(u, set())
            graph.setdefault(v, set())

            # Sets prevent duplicate edges. Add both directions because
            # the graph is undirected.
            graph[u].add(v)
            graph[v].add(u)

    # The supplied project dataset has 327 nodes. Its node IDs are expected
    # to be 1 through 327. This also keeps isolated nodes if any are present.
    if expected_node_count is not None:
        expected_ids = set(range(1, expected_node_count + 1))
        observed_ids = set(graph)
        if observed_ids.issubset(expected_ids):
            for node in expected_ids:
                graph.setdefault(node, set())

    if not graph:
        raise ValueError("The input file did not contain any valid edges.")

    return graph


# ----------------------- Part 2: Missing edges -----------------------------

def get_missing_edges(graph):
    """Return every nonexistent undirected edge once, as (u, v) with u < v."""
    nodes = sorted(graph)
    missing = []

    for i, u in enumerate(nodes):
        for v in nodes[i + 1:]:
            if v not in graph[u]:
                missing.append((u, v))

    return missing


# ----------------------- Part 3: Jaccard score -----------------------------

def jaccard_score(graph, u, v):
    """Calculate Jaccard's coefficient for a pair of nodes."""
    common = graph[u] & graph[v]
    union = graph[u] | graph[v]

    if not union:
        return 0.0

    return len(common) / len(union)


def rank_jaccard(graph, missing_edges, k):
    """Score all missing edges and return the top k in descending order."""
    results = []

    for u, v in missing_edges:
        score = jaccard_score(graph, u, v)
        results.append(((u, v), score))

    # Break ties by node IDs to make the output repeatable.
    results.sort(key=lambda item: (-item[1], item[0][0], item[0][1]))
    return results[:k]


# ------------------------- Part 4: Katz score ------------------------------

def rank_katz(graph, missing_edges, k, beta=BETA, max_length=6):
    """
    Calculate Katz scores for missing edges using exact-length walks.

    For each source node, dynamic programming counts walks of length 1, 2,
    ..., max_length. The score adds beta**length * walk_count for lengths
    2 through max_length, as required by the assignment.
    """
    if max_length < 2:
        return []

    nodes = sorted(graph)
    missing_set = set(missing_edges)
    scores = {edge: 0.0 for edge in missing_edges}

    # Each undirected pair is stored as (u, v) where u < v.
    for source in nodes:
        # After zero steps, there is one way to be at the source.
        current = {node: 0 for node in nodes}
        current[source] = 1

        for length in range(1, max_length + 1):
            next_counts = {node: 0 for node in nodes}

            # Extend every walk by one edge.
            for node, count in current.items():
                if count == 0:
                    continue
                for neighbor in graph[node]:
                    next_counts[neighbor] += count

            current = next_counts

            # Katz starts at length 2; length 1 represents a direct edge.
            if length >= 2:
                contribution_weight = beta ** length
                for target in nodes:
                    if target <= source:
                        continue
                    edge = (source, target)
                    if edge in missing_set:
                        scores[edge] += contribution_weight * current[target]

    results = [(edge, score) for edge, score in scores.items()]
    results.sort(key=lambda item: (-item[1], item[0][0], item[0][1]))
    return results[:k]


# -------------------------- Part 5: Write files ----------------------------

def write_results(filename, results):
    """Write one ranked edge and its score per line."""
    with open(filename, "w", encoding="utf-8") as file:
        for (u, v), score in results:
            file.write(f"{u} {v} {score:.6f}\n")


# ----------------------------- Main program --------------------------------

def run_prediction(input_file, k=DEFAULT_K, output_dir=None):
    """Run both methods and create Jaccard.txt and Katz.txt."""
    if k < 1:
        raise ValueError("K must be a positive integer.")

    input_path = Path(input_file).resolve()
    if not input_path.is_file():
        raise FileNotFoundError(
            f"Cannot find input file: {input_path}\n"
            f"Extract {DEFAULT_INPUT} from the supplied ZIP file and try again."
        )

    graph = build_graph(input_path, expected_node_count=EXPECTED_NODE_COUNT)
    missing_edges = get_missing_edges(graph)

    jaccard_results = rank_jaccard(graph, missing_edges, k)
    katz_results = rank_katz(graph, missing_edges, k, beta=BETA, max_length=6)

    # By default, save both files beside this Python script.
    if output_dir is None:
        output_dir = Path(__file__).resolve().parent
    else:
        output_dir = Path(output_dir)
    output_dir.mkdir(parents=True, exist_ok=True)

    write_results(output_dir / "Jaccard.txt", jaccard_results)
    write_results(output_dir / "Katz.txt", katz_results)

    existing_edges = sum(len(neighbors) for neighbors in graph.values()) // 2
    possible_edges = len(graph) * (len(graph) - 1) // 2

    print(f"Nodes: {len(graph)}")
    print(f"Existing undirected edges: {existing_edges}")
    print(f"Missing edges considered: {len(missing_edges)}")
    print(f"Top K requested: {k}")
    print(f"Created: {output_dir / 'Jaccard.txt'}")
    print(f"Created: {output_dir / 'Katz.txt'}")


def main():
    """Read optional command-line arguments and start the program."""
    script_dir = Path(__file__).resolve().parent

    input_file = sys.argv[1] if len(sys.argv) >= 2 else script_dir / DEFAULT_INPUT

    try:
        k = int(sys.argv[2]) if len(sys.argv) >= 3 else DEFAULT_K
    except ValueError:
        print("Error: K must be an integer.")
        sys.exit(1)

    if len(sys.argv) > 3:
        print("Usage: python link_prediction.py [input_file] [K]")
        sys.exit(1)

    try:
        run_prediction(input_file, k)
    except (OSError, ValueError) as error:
        print(f"Error: {error}")
        sys.exit(1)


if __name__ == "__main__":
    main()
