"""
DecodeLabs Data Analytics - Project 4: Data Visualization
Builds 6 "boardroom-ready" charts (PNG) and a 8-slide PDF deck from the orders dataset.

Design rules followed (from the Project 4 playbook):
  * action titles that state the conclusion      * zero-baseline bars, no 3D
  * grey for context, ONE accent colour to spotlight the insight
  * direct labels instead of legends             * one slide = one message
Run from the repo root:  python scripts/make_charts.py
"""
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
import pandas as pd

ROOT = Path(__file__).resolve().parent.parent
df = pd.read_excel(ROOT / "data" / "Dataset_for_Data_Analytics.xlsx")
OUT = ROOT / "charts"
OUT.mkdir(exist_ok=True)

# ---------- style ----------
ACCENT = "#0B5FD8"      # the single spotlight colour
GREY = "#B4BAC1"        # context
DARK = "#2B3640"        # text / dark grey
MID = "#5B6672"
SOURCE = "Source: DecodeLabs orders dataset (1,200 orders, Jan 2023 - Jun 2025)"
plt.rcParams.update({"font.family": "DejaVu Sans", "axes.edgecolor": MID})
W, H = 13.33, 7.5       # 16:9 slide


def k(v):
    return f"{v / 1000:,.1f}K"


def base(title, subtitle, note=None):
    """Blank slide with action title, subtitle and footnote."""
    fig = plt.figure(figsize=(W, H), facecolor="white")
    fig.text(0.05, 0.95, title, fontsize=23, fontweight="bold", color=DARK, va="top", linespacing=1.15)
    sub_y = 0.95 - 0.052 * (title.count("\n") + 1) - 0.04
    fig.text(0.05, sub_y, subtitle, fontsize=14, color=MID, va="top")
    fig.text(0.05, 0.035, (note + "   |   " if note else "") + SOURCE, fontsize=10, color=MID)
    return fig


def clean(ax, keep_left=True):
    for s in ("top", "right", "bottom"):
        ax.spines[s].set_visible(False)
    ax.spines["left"].set_visible(keep_left)
    ax.tick_params(length=0)


def hbar(title, subtitle, labels, values, highlight, fmt, note=None, ref=None):
    fig = base(title, subtitle, note)
    ax = fig.add_axes([0.20, 0.10, 0.72, 0.60])
    colors = [ACCENT if l in highlight else GREY for l in labels]
    y = range(len(labels))
    ax.barh(y, values, color=colors, height=0.62)
    ax.set_yticks(list(y))
    ax.set_yticklabels(labels, fontsize=15, color=DARK)
    ax.invert_yaxis()
    ax.set_xlim(0, max(values) * 1.22)
    ax.set_xticks([])
    clean(ax)
    for i, (l, v) in enumerate(zip(labels, values)):
        bold = l in highlight
        ax.text(v + max(values) * 0.012, i, fmt(v), va="center", fontsize=15, zorder=5,
                fontweight="bold" if bold else "normal", color=ACCENT if bold else DARK,
                bbox=dict(facecolor="white", edgecolor="none", pad=2.5))
    if ref is not None:
        ax.axvline(ref[0], color=MID, linestyle=(0, (4, 4)), linewidth=1.3, zorder=1)
        ax.text(ref[0], -0.75, ref[1], ha="center", va="bottom", fontsize=12, color=MID)
    return fig


def vbar(title, subtitle, labels, values, highlight, fmt, note=None, ylim_pad=1.22):
    fig = base(title, subtitle, note)
    ax = fig.add_axes([0.08, 0.15, 0.84, 0.55])
    colors = [ACCENT if l in highlight else GREY for l in labels]
    ax.bar(range(len(labels)), values, color=colors, width=0.55)
    ax.set_xticks(range(len(labels)))
    ax.set_xticklabels(labels, fontsize=15, color=DARK)
    ax.set_ylim(0, max(values) * ylim_pad)
    ax.set_yticks([])
    clean(ax, keep_left=False)
    ax.spines["bottom"].set_visible(True)
    for i, (l, v) in enumerate(zip(labels, values)):
        bold = l in highlight
        ax.text(i, v + max(values) * 0.015, fmt(v), ha="center", va="bottom", fontsize=16,
                fontweight="bold" if bold else "normal", color=ACCENT if bold else DARK)
    return fig, ax


figs = []
total = df.TotalPrice.sum()
n = len(df)

# ---------- 1. where does the money go? (parts of a whole) ----------
lost_v = df[df.OrderStatus.isin(["Cancelled", "Returned"])].TotalPrice.sum()
real_v = df[df.OrderStatus.isin(["Delivered", "Shipped"])].TotalPrice.sum()
pend_v = df[df.OrderStatus == "Pending"].TotalPrice.sum()
fig = base("41% of order value is lost to cancellations and returns",
           f"Cancelled + Returned orders account for {k(lost_v)} of {k(total)} total order value. Pending orders (20%) are still open.",
           "Order value = Quantity x UnitPrice")
ax = fig.add_axes([0.05, 0.27, 0.90, 0.38])
parts = [("Cancelled + Returned", lost_v, ACCENT, "white"),
         ("Delivered + Shipped", real_v, MID, "white"),
         ("Pending", pend_v, "#D5D9DE", DARK)]
left = 0
for name, v, col, tcol in parts:
    pct = 100 * v / total
    ax.barh(0, pct, left=left, color=col, edgecolor="white", linewidth=3, height=0.9)
    ax.text(left + pct / 2, 0.08, f"{pct:.1f}%", ha="center", va="center", fontsize=30, fontweight="bold", color=tcol)
    ax.text(left + pct / 2, -0.22, k(v), ha="center", va="center", fontsize=16, color=tcol)
    ax.text(left + pct / 2, 0.62, name, ha="center", va="bottom", fontsize=16,
            fontweight="bold" if col == ACCENT else "normal", color=ACCENT if col == ACCENT else DARK)
    left += pct
ax.set_xlim(0, 100); ax.set_ylim(-0.6, 1.1); ax.axis("off")
figs.append(("01_revenue_lost_to_cancellations_returns", fig))

# ---------- 2. revenue by product ----------
p = df.groupby("Product").TotalPrice.sum().sort_values(ascending=False)
fig = hbar("Chair and Printer lead on revenue, each with 15.5% of the total",
           f"Revenue is spread fairly evenly: the gap between the top and the bottom product is only {100*(p.iloc[0]-p.iloc[-1])/total:.1f} percentage points.",
           list(p.index), list(p.values), {"Chair", "Printer"},
           lambda v: f"{k(v)}  ({100*v/total:.1f}%)")
figs.append(("02_revenue_by_product", fig))

# ---------- 3. Jan-Jun revenue by year (like-for-like) ----------
h1 = df[df.Date.dt.month <= 6].groupby(df.Date.dt.year).TotalPrice.sum()
fig, ax = vbar("Jan-Jun revenue has fallen about 10% every year since 2023",
               f"Revenue for the first six months: {k(h1[2023])} in 2023, {k(h1[2024])} in 2024, {k(h1[2025])} in 2025 (down {100*(1-h1[2025]/h1[2023]):.0f}% in two years).",
               [str(y) for y in h1.index], list(h1.values), {"2025"}, k,
               note="Only Jan-Jun is compared because the 2025 data ends in June", ylim_pad=1.25)
top = max(h1.values)
for i in (0, 1):
    chg = 100 * (h1.values[i + 1] / h1.values[i] - 1)
    ax.text(i + 0.5, top * 1.12, f"\u25BC {abs(chg):.1f}%", ha="center", va="center", fontsize=20,
            fontweight="bold", color=ACCENT)
figs.append(("03_jan_jun_revenue_trend", fig))

# ---------- 4. referral source ----------
r = df.groupby("ReferralSource").TotalPrice.sum().sort_values(ascending=False)
fig = hbar("Instagram is the top revenue channel; Referral is the weakest",
           f"Instagram brings about {100*(r.iloc[0]/r.iloc[-1]-1):.0f}% more revenue than Referral ({k(r.iloc[0])} vs {k(r.iloc[-1])}).",
           list(r.index), list(r.values), {"Instagram"}, lambda v: k(v))
figs.append(("04_revenue_by_referral_source", fig))

# ---------- 5. cancel/return rate by product ----------
lost = (df.assign(lost=df.OrderStatus.isin(["Cancelled", "Returned"])).groupby("Product").lost.mean() * 100).sort_values(ascending=False)
overall = 100 * df.OrderStatus.isin(["Cancelled", "Returned"]).mean()
fig = hbar("Monitors have the highest cancel/return rate, but every\nproduct loses about 4 in 10 orders",
           f"Share of orders Cancelled or Returned, by product. The range is {lost.min():.1f}% to {lost.max():.1f}%.",
           list(lost.index), list(lost.values), {"Monitor"}, lambda v: f"{v:.1f}%",
           ref=(overall, f"All products: {overall:.1f}%"))
figs.append(("05_cancel_return_rate_by_product", fig))

# ---------- 6. coupons vs average order value ----------
c = df.assign(c=df.CouponCode.fillna("No Coupon")).groupby("c").TotalPrice.mean()
order = ["No Coupon", "FREESHIP", "SAVE10", "WINTER15"]
c = c[order]
fig, ax = vbar("Coupons do not visibly lift order value",
               f"Average order value is {c.min():,.0f} to {c.max():,.0f} for every coupon type, all within about {100*(c.max()/c.min()-1):.0f}% of each other.",
               order, list(c.values), {"No Coupon"}, lambda v: f"{v:,.0f}",
               note="Coupon cost is not in the dataset, so check it before cutting any coupon")
figs.append(("06_coupons_vs_order_value", fig))

# ---------- save PNGs ----------
for name, fig in figs:
    fig.savefig(OUT / f"{name}.png", dpi=150)

# ---------- cover + next-steps slides, then the PDF deck ----------
cover = plt.figure(figsize=(W, H), facecolor="white")
cover.text(0.05, 0.90, "Where does our revenue go?", fontsize=38, fontweight="bold", color=DARK, va="top")
cover.text(0.05, 0.80, "Data storytelling on 1,200 orders  |  DecodeLabs Data Analytics, Project 4", fontsize=16, color=MID, va="top")
kpis = [(f"{n:,}", "orders"), (k(total), "total order value"), (f"{df.TotalPrice.mean():,.0f}", "average order value")]
for i, (big, small) in enumerate(kpis):
    x = 0.05 + i * 0.30
    cover.text(x, 0.62, big, fontsize=44, fontweight="bold", color=ACCENT, va="top")
    cover.text(x, 0.50, small, fontsize=16, color=DARK, va="top")
cover.text(0.05, 0.34, "Situation:  sales are spread evenly across 7 products and 5 marketing channels.", fontsize=16, color=DARK)
cover.text(0.05, 0.27, "Complication:  41% of order value is cancelled or returned, and Jan-Jun revenue is falling about 10% a year.", fontsize=16, color=DARK)
cover.text(0.05, 0.20, "Resolution:  fix cancellations first, back what works (Instagram), and re-check coupon spend.", fontsize=16, color=DARK)
cover.text(0.05, 0.035, "Viraj Jadhav  |  " + SOURCE, fontsize=10, color=MID)

nxt = plt.figure(figsize=(W, H), facecolor="white")
nxt.text(0.05, 0.95, "Next steps: fix cancellations first, then double down on what works", fontsize=23, fontweight="bold", color=DARK, va="top")
steps = [("1", "Investigate cancellations and returns", "41% of order value is lost. Start with Monitor, Tablet and Laptop, which have the highest rates."),
         ("2", "Back Instagram, review the Referral channel", "Instagram earns the most revenue; Referral earns the least."),
         ("3", "Re-check coupon spend", "Coupon orders are not larger than non-coupon orders. Compare against coupon cost before deciding."),
         ("4", "Find out why Jan-Jun revenue keeps falling", "About 10% lower each year. Check whether order count or order value is driving it.")]
for i, (num, head, body) in enumerate(steps):
    y = 0.74 - i * 0.17
    nxt.text(0.05, y, num, fontsize=34, fontweight="bold", color=ACCENT, va="top")
    nxt.text(0.10, y, head, fontsize=20, fontweight="bold", color=DARK, va="top")
    nxt.text(0.10, y - 0.055, body, fontsize=15, color=MID, va="top")
nxt.text(0.05, 0.035, "These are suggestions based on patterns in the data; the dataset cannot prove why they happen.   |   " + SOURCE, fontsize=10, color=MID)

out_pdf = ROOT / "presentation" / "DecodeLabs_P4_Data_Storytelling.pdf"
with PdfPages(out_pdf) as pdf:
    for f in [cover] + [f for _, f in figs] + [nxt]:
        pdf.savefig(f)
print("Saved", len(figs), "charts and", out_pdf.name)
