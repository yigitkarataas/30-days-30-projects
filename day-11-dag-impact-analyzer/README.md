# DAG Impact Analyzer

**Portfolio project 11 | 2026-12-26**

A small command-line dependency-graph analyzer for data pipeline changes. When an ETL task changes, downstream materializations may need to be rebuilt. This tool identifies the affected tasks, rejects invalid graphs, orders the rebuild, and estimates its critical-path duration under ideal parallel execution.

## Quick start

Requires Python 3.10+; no third-party dependencies. From this directory:

```sh
python dag_impact.py example.json
python -m unittest -v
```

The supplied synthetic order/customer pipeline changes `clean_orders`. The rebuild includes `clean_orders`, `daily_revenue`, `recommendation_features`, and `dashboard`. Under unlimited workers and unchanged upstream data already available, the estimated rebuild lower bound is **15 minutes**, versus **18 minutes** if these tasks run serially.

## Input

Provide a JSON object with `tasks` (objects containing a unique string `id`, optional `depends_on` list, and optional nonnegative `duration_minutes`) and `changed` (array of existing task IDs). A dependency edge goes from a parent to its dependent task. Missing duration defaults to zero. Unknown IDs, duplicate tasks/dependencies, cycles, and negative or nonfinite runtimes are rejected. Errors exit with code 2.

## Design and output

Kahn's topological sort uses a lexical priority queue for reproducible order. A breadth-first traversal finds the transitive downstream closure without double counting diamond-shaped dependencies. Dynamic programming over the topological order calculates earliest finish times, critical paths, and total serial work. Within the rebuild subgraph, dependencies outside the impact set are assumed already materialized and healthy. Output includes full graph and rebuild critical paths plus task ordering. The graph work is O(E + V log V), with extra space O(V + E); sorting dependency lists and reporting impacts add overhead.

## Limitations

This is a deterministic planning prototype, not a scheduler or an Airflow integration. The duration estimate is an ideal lower bound, not a deadline guarantee; actual concurrency limits, queues, retries, I/O, resource contention, unstable task timings and invalid upstream caches can increase elapsed time. The model does not simulate runtime failures or check whether a materialization is fresh. The example contains only synthetic data.

## Attribution

Developed with AI assistance (OpenAI Codex/ChatGPT); the included tests verify deterministic behavior on the supplied cases. MIT license. No external API calls or proprietary data.
