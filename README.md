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
Contribution Margin (CM) = 22% × (GMV − discount) + delivery fee − rider cost − packaging cost (₹7 per order) − night store cost (₹2,300 per store-night).

The store cost is charged for all 16 night-enabled stores, including nights with zero orders.

## Key findings (since launch)
- Night CM: −₹21.52 per order, compared with ₹97.17 during the day.
- Total night contribution loss: ₹6.32 lakh across 29,343 orders.
- Only 1 of 16 night-enabled stores covered its cost.
- Night orders accounted for 16.89% of total orders.
  
## Experiment analysis
Free delivery increased night orders per assigned user by 14.85%. However, the lift declined from 36.6% in week 9 to 0% in week 16. It did not significantly increase the share of users ordering at night. Since only the delivery fee was randomised, the experiment does not establish whether night delivery itself builds better customer habits.

## Recommendation
Modify: charge the fee, keep Bengaluru, keep Mumbai on probation, pause Gurugram and Hyderabad. City outlooks are extrapolations.

## How to Run

From the project folder:

```bash
pip install -r requirements.txt
```

Execute the notebooks in filename order using Jupyter.

Then run:

```bash
python reports/build_reports.py
python tests/verify.py
streamlit run dashboard/app.py
```

The notebook execution loop is intended for macOS/Linux. On Windows, execute the notebooks individually in Jupyter.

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

## Assumptions and Decisions
- `app` timestamps are IST; `legacy_pos` timestamps are UTC.
- Modelling assumption: contribution margin follows the cost-sheet formula, which does not include refunds. Refunds still have a financial impact (about INR 12.92 per night order).
- Refunds take the parent order's time, city and store.

## AI Judgment Log (M7)

- **Stage 1 – Timezone validation:** Initially, 3,568 non-refund, non-test source rows appeared to be pre-launch night orders when UTC timestamps were interpreted as IST. After applying the correct 5-hour-30-minute timezone conversion, none met the pre-launch night-order conditions. The records were not deleted; their timestamps moved outside the defined window. An earlier AI-generated figure of 1,473 incorrectly counted refund rows instead of orders.

- **Unit economics:** Cancelled orders were excluded. Hourly groupings were defined for this analysis.

- **Stage 4 – Store cost allocation:** AI initially distributed night store costs evenly across all night orders. On reviewing the cost sheet again, I found that the cost was specified per store-night. I corrected the allocation accordingly. City-wise and overall totals remained unchanged.

