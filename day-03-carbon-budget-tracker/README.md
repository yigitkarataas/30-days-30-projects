# Carbon Budget Tracker

Aggregate electricity consumption into an indicative CO2e budget across sites. Accepts user-supplied factors in kg CO2e/kWh and refuses unknown regions rather than assigning a hidden default. Intended for a transparent prototype, not certified corporate reporting.

Run `python main.py example.json`; test `python -m unittest -v`. Python 3.10+, no dependencies. Input records contain site, region, and kWh; input also specifies factors and budget. Output gives emissions by site, total, and remaining budget. Factors are synthetic, not official emission factors; excludes non-electricity sources and market-based accounting.

AI-assisted implementation. See the LICENSE file in this project directory.
