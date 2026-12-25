# Zippto Night Owl: end-to-end analytics case study

## Business problem
Zippto, a 10-minute grocery company, launched midnight-to-4 AM delivery in four cities on 28 September 2026 and randomly gave half its users free delivery. Is night delivery profitable, and does it build better habits?

## Dataset
340,249 raw order rows across the 16-week analysis window (3 August–22 November 2026), 42,000 customers, 28 stores (16 night-enabled), 240 riders, experiment assignment and cost sheets. The night-delivery launch window is 28 September–22 November (8 weeks). See `data/README.md`.

## Technologies
Python (pandas, SciPy), SQL (SQLite), Jupyter, Streamlit, Plotly, ReportLab.

## Data cleaning
Standardise city names, convert `legacy_pos` UTC times to IST, remove 3,702 duplicates and then 900 test rows, and link refunds to parent orders. Result: 316,981 delivered orders.

## Unit economics
CM = 22% x (GMV - discount) + delivery fee - rider cost by hour - INR 7 packaging - INR 2,300 per night store per night (including any night with no orders).

## Key findings (since launch)
- Night CM is INR -21.5218 per order (day INR 97.17); INR 631,513 lost across 29,343 night orders in the 8-week launch window (about INR 6.32 lakh).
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

The loop is for macOS or Linux; on Windows, run the notebooks one by one in filename order. `build_reports.py` uses Matplotlib's bundled DejaVu fonts and supports running as a script or from a notebook.

## Dashboard

**Live Dashboard:** https://zippto-night-owl-analysis-experiment.streamlit.app/

The interactive Streamlit dashboard explores Zippto's midnight-to-4 AM delivery performance.

### Dashboard Contents
- **Executive Summary:** Key performance indicators.
- **Order Analysis:** Order trends and day vs night comparison.
- **City-wise Analysis:** Performance across four cities.
- **Unit Economics:** Revenue, costs and contribution margins.
- **Customer Analysis:** Repeat orders and refund rates.
- **Experiment Analysis:** Free vs paid delivery comparison.
- **Recommendations:** Key findings and business suggestions.

### Interactive Features
- City and time-based filters.
- Interactive charts and comparisons.
- Customer and order trend analysis.

### Screenshots
<img width="1912" height="851" alt="image" src="https://github.com/user-attachments/assets/d2efdd26-f065-49de-ae4d-3d8e59a76b01" />
<img width="1917" height="768" alt="image" src="https://github.com/user-attachments/assets/3da8b138-6df6-460c-8031-6dd3cf4217c1" />
<img width="1911" height="802" alt="image" src="https://github.com/user-attachments/assets/ac27ad11-1feb-496f-9f90-aabf2ef7e98a" />
<img width="1897" height="815" alt="image" src="https://github.com/user-attachments/assets/093a4ce5-6d3c-4dd1-9eab-554c83e53f3e" />
<img width="1507" height="732" alt="image" src="https://github.com/user-attachments/assets/116bf09e-d4b1-4386-820f-fa5303b01bf7" />


## Reports
- [CFO memo](reports/cfo_memo.pdf)
- [Final analysis](reports/final_analysis.pdf)

## Assumptions and decisions
- `app` timestamps are IST; `legacy_pos` timestamps are UTC.
- Modelling assumption: contribution margin follows the cost-sheet formula, which does not include refunds. Refunds still have a financial impact (about INR 12.92 per night order).
- Refunds take the parent order's time, city and store.
## AI Judgment Log (M7)

- **Stage 1 – Timezone validation:** Initially, 3,568 non-refund, non-test source rows appeared to be pre-launch night orders when UTC timestamps were interpreted as IST. After applying the correct 5-hour-30-minute timezone conversion, none met the pre-launch night-order conditions. The records were not deleted; their timestamps moved outside the defined window. An earlier AI-generated figure of 1,473 incorrectly counted refund rows instead of orders.

- **Unit economics:** Cancelled orders were excluded. Hourly groupings were defined for this analysis.

- **Stage 4 – Store cost allocation:** AI initially distributed night store costs evenly across all night orders. On reviewing the cost sheet again, I found that the cost was specified per store-night. I corrected the allocation accordingly. City-wise and overall totals remained unchanged.

