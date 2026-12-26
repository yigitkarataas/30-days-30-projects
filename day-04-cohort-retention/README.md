# Cohort Retention Engine

Turn user-activity events into calendar-month cohort retention vectors. Assign the first observed month as the cohort, deduplicate repeated visits, and retain true zero-activity months. No future observation is inferred.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Input: pseudonymous user IDs, ISO dates, and observation end. Output: cohort size and monthly active fractions from month zero. A partial final month can understate retention; first observed activity is not guaranteed to be signup.

Synthetic data; AI-assisted implementation. See the LICENSE file in this project directory.
