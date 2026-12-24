# Zippto Night Owl: end-to-end analytics case study

## Business problem
Zippto, a 10-minute grocery company, launched midnight-to-4 AM delivery in four cities on 28 September 2026 and randomly gave half its users free delivery. Is night delivery profitable, and does it build better habits?

## Dataset
340,249 raw order rows over 16 weeks, 42,000 customers, 28 stores (16 night-enabled), 240 riders, experiment assignment and cost sheets. See `data/README.md`.

## Technologies
Python (pandas, SciPy), SQL (SQLite), Jupyter, Streamlit, Plotly, ReportLab.

## Data cleaning
Standardise city names, convert `legacy_pos` UTC times to IST, remove 3,702 duplicates and then 900 test rows, and link refunds to parent orders. Result: 316,981 delivered orders.

## Unit economics
CM = 22% x (GMV - discount) + delivery fee - rider cost by hour - INR 7 packaging - INR 2,300 per night store per night (including any night with no orders).

## Key findings (since launch)
- Night CM is INR -21.52 per order (day INR 97.17); about INR 6.32 lakh lost in 8 weeks.
- 1 of 16 night stores covered its cost.
- Night orders are 16.89% of orders.

## Experiment analysis
Free delivery raised night orders per assigned user by 14.85%, but the lift fell from 36.6% (week 9) to 0% (week 16). It did not clearly increase the share of users ordering at night. Only the fee was randomised, so the effect of night delivery on habits is not established.

## Recommendation
Modify: charge the fee, keep Bengaluru, keep Mumbai on probation, pause Gurugram and Hyderabad. City outlooks are extrapolations.

## How to run
From the project folder, after adding the raw files:

    pip install -r requirements.txt
    for n in notebooks/0*.ipynb; do jupyter nbconvert --to notebook --execute --inplace "$n"; done
    python reports/build_reports.py
    python tests/verify.py
    streamlit run dashboard/app.py

The loop is for macOS or Linux; on Windows, run the notebooks one by one in filename order. `build_reports.py` expects DejaVu fonts in `/usr/share/fonts/truetype/dejavu/`; change that path on Windows or macOS.

## Dashboard

Live Dashboard: https://zippto-night-owl-analysis-experiment.streamlit.app/

The dashboard provides interactive analysis of night delivery performance,
unit economics, city-wise metrics and experiment results.

## Reports
- [CFO memo](reports/cfo_memo.pdf)
- [Final analysis](reports/final_analysis.pdf)

## Assumptions and decisions
- `app` timestamps are IST; `legacy_pos` timestamps are UTC.
- Refunds are not deducted from contribution margin.
- Refunds take the parent order's time, city and store.

## AI judgment log (for M7)
- Stage 1: the AI reported that 1,473 night orders appeared before launch when timestamps were read as-is. That figure was really the count after conversion, including refund and test rows. Caught when the cleaning notebook recomputed both. Corrected check: real order rows only.
- Unit economics: cancelled orders excluded; hour bands are our own grouping.
- Stage 4: the AI first spread night store cost evenly across all night orders; the cost sheet says per store-night. Caught on re-reading the sheet's note and corrected (city and overall totals unchanged).

