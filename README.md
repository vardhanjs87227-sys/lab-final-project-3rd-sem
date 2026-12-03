# Link Prediction — Lab Examination 3

## Files in this project

- `link_prediction.py` — complete Python implementation.
- `test_link_prediction.py` — small automated tests using Python's built-in `unittest`.
- `DESIGN_AND_TESTS.md` — design explanation, formulas, test cases, and usage.

No graph libraries or third-party packages are used.

## Before running

1. Extract `contact-high-school-proj-graph.txt` from the university-supplied ZIP file.
2. Put the text file in the same folder as `link_prediction.py`.

## Run

Open a terminal in this folder and run:

```bash
python link_prediction.py
```

The default is `K = 10`.

To select a different K:

```bash
python link_prediction.py contact-high-school-proj-graph.txt 50
```

The program writes `Jaccard.txt` and `Katz.txt` beside `link_prediction.py`.

## Run the tests

```bash
python -m unittest -v test_link_prediction.py
```

## Important Katz interpretation

The implementation counts **walks** of exact lengths 2 through 6 (a walk may revisit vertices), using dynamic programming. The PDF calls these objects “paths” and permits BFS but does not define whether repeated vertices are allowed. If the instructor specifically intends simple paths, the Katz counting logic must be adjusted accordingly.
