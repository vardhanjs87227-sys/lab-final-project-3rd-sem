# Link Prediction — Design Explanation and Test Cases

## 1. Objective

The program predicts top-ranked nonexistent undirected edges in a social network. It uses the supplied `contact-high-school-proj-graph.txt` data and generates `Jaccard.txt` and `Katz.txt`.

The project specification gives 327 nodes, 5,818 existing edges, and requires Python without graph libraries. Each input row has the form `i j w`; the weight is ignored.

## 2. Graph representation

A Python dictionary stores the adjacency list. Each node maps to a set of neighboring nodes. Sets prevent duplicate neighbors. Each input edge `(u, v)` is added in both directions because the graph is undirected. Self-edges are ignored.

## 3. Missing-edge generation

The program considers each unique node pair once, using sorted node IDs and `u < v`. If `v` is not in `graph[u]`, the pair is a nonexistent edge and is a prediction candidate.

For 327 nodes, the number of possible undirected edges is:

`327 * 326 / 2 = 53,301`

If there are 5,818 unique valid existing edges, the number of missing edges is:

`53,301 - 5,818 = 47,483`

The program prints the actual counts it reads and calculates.

## 4. Jaccard's coefficient

For each missing edge `(u, v)`:

`JC(u, v) = |N(u) intersection N(v)| / |N(u) union N(v)|`

The implementation uses set intersection (`&`) and set union (`|`). If the union is empty, it returns zero to avoid division by zero. Candidate edges are sorted by descending score, with node IDs used to make ties deterministic.

## 5. Katz's score

The required formula is:

`KS(u, v) = sum from l=2 to 6 of beta^l * number_of_paths_of_length_l(u, v)`

The program uses `beta = 0.1`. For each source node, dynamic programming repeatedly extends walks by one edge. `current[x]` stores the number of walks of the current exact length ending at node `x`. Contributions are added for lengths 2 through 6 only, and only for missing undirected edges.

**Interpretation note:** The PDF uses the word “paths” and suggests BFS but does not state whether a vertex may be revisited. This implementation counts walks, which may revisit vertices. Confirm with the instructor if simple paths (no repeated vertices) are intended.

## 6. Ranking and output

Both score lists are sorted in descending score order. Ties are resolved by ascending endpoint IDs for repeatable output. The program writes at most K rows to each file, one edge and score per line:

`node1 node2 score`

Scores are printed to six decimal places. The default K is 10, and an optional command-line argument lets the user choose another positive K. Output files are saved in the same directory as the Python program.

## 7. Usage

Place `contact-high-school-proj-graph.txt` beside `link_prediction.py`, then run:

`python link_prediction.py`

To request the top 50 edges:

`python link_prediction.py contact-high-school-proj-graph.txt 50`

Run tests with:

`python -m unittest -v test_link_prediction.py`

## 8. Test cases

| Test | Input / setup | Expected result |
|---|---|---|
| 1. Undirected edge | Input contains `1 2 9` | Node 1 lists 2 and node 2 lists 1 |
| 2. Duplicate edge | Input contains both `1 2 9` and `2 1 3` | The adjacency list stores one neighbor entry per direction |
| 3. Self-edge | Input contains `2 2 5` | The self-edge is ignored |
| 4. Missing edge | Graph has edges 1–2 and 2–3 only | Pair (1, 3) is returned as missing |
| 5. Jaccard | N(1)={2,3}; N(4)={2,3}; union size is 2 | JC(1,4)=1.0 |
| 6. Jaccard with union size 4 | N(1)={2,3}; N(4)={2,3,5,6} | JC(1,4)=2/4=0.5 |
| 7. Ranking | Several missing edges have different scores | Higher scores appear first |
| 8. Top K | Run with K=2 | Each output file contains at most two rows |
| 9. Output files | Run the program on a small graph | Both required output files are created |
| 10. Invalid K | Run with a non-integer or K less than 1 | The program displays an error instead of producing a misleading result |

## 9. Limitations / assumptions

- The supplied data file must be extracted from the provided ZIP before running.
- Node IDs are expected to be 1 through 327 for the supplied dataset; the program includes those IDs when loading the assignment dataset.
- If duplicate input rows exist, the graph stores a single undirected edge.
- The program uses only the Python standard library.
