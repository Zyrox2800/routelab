# RouteLab

[![Tests](https://github.com/Zyrox2800/routelab/actions/workflows/ci.yml/badge.svg)](https://github.com/Zyrox2800/routelab/actions/workflows/ci.yml)

An interactive graph-search laboratory that compares breadth-first search (BFS), Dijkstra's algorithm and A* on editable weighted grids. Built with Python's standard library and vanilla JavaScript, with no runtime dependencies, accounts or API keys.

## Application preview

![RouteLab running A* on a weighted grid, with a comparison of BFS, Dijkstra and A*](docs/screenshot.png)

Captured by the Chromium integration test on a reproducible example grid (seed 42).

## Quick start

Requires Python 3.10 or newer. Extract or clone this repository, open a terminal in its root, and run:

```sh
python -m routelab.server
```

Open **http://127.0.0.1:8000** in your browser. Use `--port 8080` if port 8000 is occupied. Stop the server with Ctrl+C. On Windows, `py` can replace `python`.

## What you can do

- Draw walls, weighted terrain, and move the start/goal cells using the mouse or keyboard (arrow keys and Enter/Space).
- Generate seeded terrain, or clear the board for controlled experiments.
- Compare path cost, number of moves, expanded nodes and computation time.
- Animate exploration for each algorithm and export results as CSV.
- Run repeatable benchmarks on seeded Python-generated grids.

BFS optimises the number of moves; Dijkstra and A* optimise total cost. Movement is four-directional, walls have weight zero, traversable cells have positive integer entry costs, and the start cell is free. A* uses Manhattan distance, an admissible and consistent heuristic because each move costs at least one. Ties are broken deterministically.

## Example benchmark

100 weighted grids (18 × 30, seeds 42–141, default wall probability 22%); 96 had a route. Actual results measured during development:

| Algorithm | Mean route cost (reachable grids) | Mean expanded nodes (all grids) |
| --- | ---: | ---: |
| BFS | 56.58 | 372.75 |
| Dijkstra | 42.69 | 365.55 |
| A* | 42.69 | 206.13 |

A* and Dijkstra agreed on minimum cost in these experiments. A* expanded about 44% fewer nodes than Dijkstra on average. This is not a universal performance guarantee: results depend on terrain and endpoints. Runtime varies by hardware. Raw measurements are in [docs/sample-benchmark.csv](docs/sample-benchmark.csv).

```sh
python -m routelab.benchmark --trials 100 --seed 42 --output benchmark.csv
python -m routelab.benchmark --trials 100 --unweighted --output benchmark.csv
```

The browser and Python benchmark use separate seeded terrain generators; the same numeric seed is reproducible within each generator, not necessarily across both.

## Architecture

```text
Browser UI (HTML/CSS/JS)
    | POST /api/search (JSON)
Local Python HTTP server (127.0.0.1)
    | validate and dispatch
Graph search engine (BFS / Dijkstra / A*)
    | path, expansion order, cost, runtime
Browser animation and comparison table
```

The server only serves known static files and binds to loopback. It is intended for local experimentation, not public production hosting. No browsing data or other personal data is collected by the application.

## Tests

```sh
python -m unittest discover -s tests -v
node --check routelab/static/app.js  # optional; Node.js required
```

The 11 Python tests cover weighted detours, unreachable targets, equal endpoints, invalid inputs, reproducibility, agreement on seeded grids, path validity and local HTTP endpoint behaviour. The supplied GitHub Actions workflow runs these checks across three Python versions after upload. Python tests and JS syntax checks passed during development. A separate Chromium browser smoke test now runs in CI and captures a real application screenshot as a workflow artifact; see [Actions](https://github.com/Zyrox2800/routelab/actions/workflows/ci.yml) for the latest result and screenshot download. Playwright is a development-only dependency, not required to run RouteLab.

## Further work

Potential extensions: bidirectional search, maze generation, step-by-step frontier inspection, and visual regression tests. These are not implemented in v1.0.

## Development note

This is an AI-assisted starter project. Review the implementation, experiment with the algorithms and add your own improvements before representing it in a portfolio or interview.
