"""
Simulated Search & Display campaign performance data generator.

THIS DATA IS SIMULATED, NOT REAL. See SIMULATION_METHODOLOGY.md for the full explanation of why
(no publicly available dataset contains real campaign-level cost/conversion/ROAS data -- that
information is commercially sensitive and platforms/advertisers do not release it) and exactly how
each parameter below was chosen. Every benchmark cited here is a real, sourced 2026 industry figure;
only the day-to-day figures and the specific advertiser are simulated.

Sources (fetched 2026-08-02):
- Google Ads 2026 benchmarks (Search + Display), retail/eCommerce row:
  https://www.digitalapplied.com/blog/google-ads-benchmarks-2026-cpc-ctr-cvr-industry
- Meta (Facebook/Instagram) 2026 benchmarks:
  https://www.webfx.com/blog/social-media/meta-benchmarks/

Random seed is fixed for reproducibility -- rerunning this script produces byte-identical output.
"""
import numpy as np
import pandas as pd
from datetime import date, timedelta

rng = np.random.default_rng(seed=42)

# ---------------------------------------------------------------------------
# 1. Campaign roster
# ---------------------------------------------------------------------------
# Each campaign carries:
#   - channel / platform
#   - bid_strategy (one of the 4 the JD-relevant scenario should showcase)
#   - base_daily_impressions: rough daily impression volume
#   - ctr_mean: click-through rate, grounded in the benchmark ranges above
#   - cpc_mean: cost per click in USD
#   - cvr_mean: conversion rate (of clicks)
#   - aov_mean: average order/booking value in USD, drives revenue -> ROAS
#   - regime: "efficient" (flat marginal cost) or "saturated" (marginal cost
#     drifts up over the period -- i.e. this campaign is already spending past
#     its efficient scale, a genuine "move budget away from here" signal)
CAMPAIGNS = [
    # --- Search: Google (retail/eCommerce benchmark row: CPC $1.16, CTR 3.82%, CVR 3.09%) ---
    dict(channel="Search", platform="Google", campaign="Google - Brand Search",
         bid_strategy="Manual CPC", base_daily_impressions=3200, ctr_mean=0.112, cpc_mean=0.78,
         cvr_mean=0.068, aov_mean=132, regime="efficient"),
    dict(channel="Search", platform="Google", campaign="Google - Generic Search (Hotels)",
         bid_strategy="Target ROAS", base_daily_impressions=21000, ctr_mean=0.0382, cpc_mean=1.16,
         cvr_mean=0.0309, aov_mean=118, regime="saturated"),
    dict(channel="Search", platform="Google", campaign="Google - Generic Search (Flights)",
         bid_strategy="Maximize Conversions", base_daily_impressions=15500, ctr_mean=0.0351,
         cpc_mean=1.24, cvr_mean=0.0268, aov_mean=210, regime="efficient"),

    # --- Search: Bing (typically ~25-35% cheaper CPC than Google, lower volume) ---
    dict(channel="Search", platform="Bing", campaign="Bing - Brand Search",
         bid_strategy="Manual CPC", base_daily_impressions=780, ctr_mean=0.098, cpc_mean=0.51,
         cvr_mean=0.061, aov_mean=129, regime="efficient"),
    dict(channel="Search", platform="Bing", campaign="Bing - Generic Search",
         bid_strategy="Target CPA", base_daily_impressions=5200, ctr_mean=0.0301, cpc_mean=0.84,
         cvr_mean=0.0279, aov_mean=121, regime="efficient"),

    # --- Search: Naver (Korea-focused, smaller, local-market pricing) ---
    dict(channel="Search", platform="Naver", campaign="Naver - Brand + Generic (Korea)",
         bid_strategy="Manual CPC", base_daily_impressions=2600, ctr_mean=0.045, cpc_mean=0.69,
         cvr_mean=0.0247, aov_mean=104, regime="saturated"),

    # --- Display: Facebook (CTR 0.72-1.49%, CPC $1.06-1.72, ROAS ~2.79x) ---
    dict(channel="Display", platform="Facebook", campaign="Facebook - Retargeting (Cart Abandoners)",
         bid_strategy="Target ROAS", base_daily_impressions=9800, ctr_mean=0.0149, cpc_mean=1.06,
         cvr_mean=0.081, aov_mean=125, regime="efficient"),
    dict(channel="Display", platform="Facebook", campaign="Facebook - Prospecting (Lookalike)",
         bid_strategy="Maximize Conversions", base_daily_impressions=42000, ctr_mean=0.0091,
         cpc_mean=1.42, cvr_mean=0.0186, aov_mean=115, regime="saturated"),
    dict(channel="Display", platform="Facebook", campaign="Facebook - Prospecting (Interest-Based)",
         bid_strategy="Manual CPC", base_daily_impressions=31000, ctr_mean=0.0072, cpc_mean=1.72,
         cvr_mean=0.0141, aov_mean=112, regime="saturated"),

    # --- Display: Instagram (Feed CTR 0.22-0.88%, CPC $3.35; Stories CTR 0.33-0.54%, CPC $1.83) ---
    dict(channel="Display", platform="Instagram", campaign="Instagram - Feed Prospecting",
         bid_strategy="Maximize Conversions", base_daily_impressions=26000, ctr_mean=0.0055,
         cpc_mean=3.35, cvr_mean=0.0164, aov_mean=119, regime="saturated"),
    dict(channel="Display", platform="Instagram", campaign="Instagram - Stories Retargeting",
         bid_strategy="Target ROAS", base_daily_impressions=7400, ctr_mean=0.0044, cpc_mean=1.83,
         cvr_mean=0.073, aov_mean=127, regime="efficient"),
]

# ---------------------------------------------------------------------------
# 2. Date range: 6 months daily
# ---------------------------------------------------------------------------
START = date(2026, 2, 1)
END = date(2026, 7, 31)
all_dates = [START + timedelta(days=i) for i in range((END - START).days + 1)]

# Simple seasonality: a travel-booking business sees a lift heading into peak
# summer travel booking season (May-July build), and a modest weekday/weekend
# browsing bump (people research travel on weekends).
def seasonality_multiplier(d):
    month_factor = {2: 0.90, 3: 0.95, 4: 1.00, 5: 1.08, 6: 1.15, 7: 1.20}[d.month]
    weekend_factor = 1.10 if d.weekday() >= 5 else 1.00
    return month_factor * weekend_factor

# ---------------------------------------------------------------------------
# 3. Generate rows
# ---------------------------------------------------------------------------
rows = []
n_days = len(all_dates)

for camp in CAMPAIGNS:
    # Saturated campaigns drift CPC upward ~18% over the period (rising marginal
    # cost from already spending past efficient scale); efficient campaigns hold
    # roughly flat CPC (mild noise only).
    total_drift = 0.18 if camp["regime"] == "saturated" else 0.03

    for day_idx, d in enumerate(all_dates):
        drift_factor = 1.0 + total_drift * (day_idx / (n_days - 1))
        season = seasonality_multiplier(d)

        impressions = max(0, int(rng.normal(
            camp["base_daily_impressions"] * season, camp["base_daily_impressions"] * 0.08)))

        ctr = max(0.0005, rng.normal(camp["ctr_mean"], camp["ctr_mean"] * 0.10))
        clicks = int(round(impressions * ctr))

        cpc = max(0.05, rng.normal(camp["cpc_mean"] * drift_factor, camp["cpc_mean"] * 0.07))
        cost = round(clicks * cpc, 2)

        cvr = max(0.0005, rng.normal(camp["cvr_mean"], camp["cvr_mean"] * 0.12))
        conversions = int(round(clicks * cvr))

        aov = max(20, rng.normal(camp["aov_mean"], camp["aov_mean"] * 0.15))
        revenue = round(conversions * aov, 2)

        rows.append(dict(
            date=d.isoformat(),
            channel=camp["channel"],
            platform=camp["platform"],
            campaign=camp["campaign"],
            bid_strategy=camp["bid_strategy"],
            impressions=impressions,
            clicks=clicks,
            cost=cost,
            conversions=conversions,
            revenue=revenue,
        ))

df = pd.DataFrame(rows)
df.to_csv("/home/claude/campaign-optimization-project/data/campaign_performance_simulated.csv", index=False)

print(f"Generated {len(df):,} rows across {len(CAMPAIGNS)} campaigns, "
      f"{START.isoformat()} to {END.isoformat()} ({n_days} days).")
print(f"Total simulated spend: ${df['cost'].sum():,.2f}")
print(f"Total simulated revenue: ${df['revenue'].sum():,.2f}")
print(f"Blended ROAS: {df['revenue'].sum() / df['cost'].sum():.2f}x")
print()
print(df.groupby(["channel", "platform", "campaign", "bid_strategy"]).agg(
    total_cost=("cost", "sum"), total_revenue=("revenue", "sum"),
    total_clicks=("clicks", "sum"), total_conversions=("conversions", "sum"),
).assign(roas=lambda x: (x.total_revenue / x.total_cost).round(2)).to_string())
