# DecodeLabs Data Analytics | Project 4: Data Visualization

**Intern:** Viraj Jadhav | **Batch:** 2026 | **Tools:** Python (pandas, matplotlib)

## Goal
Turn the orders data into clear visuals that answer business questions: choose the right chart for each question and highlight the key insight.

**Deck (PDF, 8 slides):** [`presentation/DecodeLabs_P4_Data_Storytelling.pdf`](presentation/DecodeLabs_P4_Data_Storytelling.pdf)

## The story (Situation, Complication, Resolution)
- **Situation:** 1,200 orders worth 1,264.8K in total (average order value 1,054) are spread fairly evenly across 7 products and 5 referral channels.
- **Complication:** 41% of order value is lost to cancellations and returns, and Jan-Jun revenue has fallen about 10% every year since 2023.
- **Resolution:** fix cancellations first, back the channel that works (Instagram), and re-check coupon spend.

## Charts

### 1. Parts of a whole: where the order value goes
![Revenue lost to cancellations and returns](charts/01_revenue_lost_to_cancellations_returns.png)

### 2. Comparison across categories: revenue by product
![Revenue by product](charts/02_revenue_by_product.png)

### 3. Trend over time: Jan-Jun revenue by year
![Jan-Jun revenue trend](charts/03_jan_jun_revenue_trend.png)

### 4. Comparison across categories: revenue by referral source
![Revenue by referral source](charts/04_revenue_by_referral_source.png)

### 5. Comparison with a reference line: cancel/return rate by product
![Cancel and return rate by product](charts/05_cancel_return_rate_by_product.png)

### 6. Comparison: do coupons lift order value?
![Coupons vs order value](charts/06_coupons_vs_order_value.png)

## Why each chart type was chosen
| Business question | Chart | Reason |
|---|---|---|
| What share of order value is lost? | Single stacked bar | Shows parts of a whole without a pie chart |
| Which product earns the most? | Horizontal sorted bar | Comparing categories; long labels read better horizontally |
| Is revenue growing? | Column chart, same months each year | Like-for-like comparison (2025 ends in June) |
| Which channel earns the most? | Horizontal sorted bar | Comparing categories |
| Which product loses the most orders? | Horizontal bar + average line | The reference line shows who is above or below average |
| Do coupons change order value? | Column chart | Four values, compared side by side |

## Design rules applied (from the Project 4 playbook)
- **Action titles:** every title states the conclusion, not just the topic.
- **Axis integrity:** all bars start at zero, no 3D effects, no truncated axes.
- **Spotlight colour:** grey for context, one blue accent for the insight.
- **Direct labels:** values sit on the bars, so no legends are needed.
- **One slide, one message**, with whitespace and a source footnote on each chart.
- **No pie charts.**
- **Honest titles:** where the differences are small (for example products and coupons), the subtitle says so instead of exaggerating.

## Repository structure
```
.
├── README.md
├── data/Dataset_for_Data_Analytics.xlsx
├── scripts/make_charts.py          # builds all charts and the PDF deck
├── charts/                         # 6 PNG charts (1:1 slides, 16:9)
└── presentation/DecodeLabs_P4_Data_Storytelling.pdf
```

## How to run
```bash
pip install pandas openpyxl matplotlib
python scripts/make_charts.py
```

## Notes
- The dataset is the same 1,200-row orders file used in Project 3.
- 2025 data ends in June, so the trend chart compares Jan-Jun of each year.
- The recommendations are suggestions based on patterns in the data. The dataset cannot prove why cancellations, returns or the revenue decline happen.
