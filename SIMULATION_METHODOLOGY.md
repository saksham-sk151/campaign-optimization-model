# Simulation methodology

**This dataset is simulated, not real.** Real, campaign-level Search/Display advertising data —
daily cost, clicks, conversions, and revenue broken out by platform, campaign, and bid strategy —
is not available anywhere publicly. Advertisers and ad platforms treat this data as commercially
sensitive (it reveals margin, customer acquisition cost, and competitive strategy), so it is never
released. This is a real constraint, not a corner cut: every public "campaign performance" dataset
found for this project was either explicitly synthetic or of unverifiable origin.

Rather than presenting an unlabeled synthetic file as if it were real (the wrong move), or picking
a genuinely real but unsuitable dataset just to be able to say "real data" (Avazu's real
click-log dataset was considered and rejected — see below), the data here is built from scratch and
grounded in real, cited, sourced 2026 industry benchmarks. The generation script
(`scripts/generate_campaign_data.py`) is fully reproducible — fixed random seed, every parameter
documented inline.

## Why not a real dataset instead

**Avazu Click-Through Rate Prediction** (a real Kaggle competition using actual production logs
from a real mobile ad exchange, ~40M rows over 11 days) was the closest real alternative. It was
rejected for this specific project because it contains click/no-click event data only — no cost,
no conversions, no revenue — so it cannot support a budget-allocation or ROAS question at all. It
would be the right choice for a *CTR-prediction modeling* project, which is a different project
than this one.

## What's simulated vs. what's real

| Element | Status |
|---|---|
| Daily cost, clicks, impressions, conversions, revenue per campaign | Simulated |
| The specific advertiser and its 11 campaigns | Simulated |
| CTR, CPC, and conversion-rate benchmark ranges used to parameterize the simulation | Real, cited (below) |
| The mechanism that creates a genuine budget-reallocation story (some campaigns modeled as already past efficient scale, with cost drifting up over the period; others modeled as still efficient) | A deliberate simulation design choice, documented below — not organic, but not arbitrary either |

## Benchmark sources (real, fetched 2026-08-02)

- **Google Ads 2026 benchmarks** (Search + Display, by industry) —
  [digitalapplied.com/blog/google-ads-benchmarks-2026-cpc-ctr-cvr-industry](https://www.digitalapplied.com/blog/google-ads-benchmarks-2026-cpc-ctr-cvr-industry).
  Retail/eCommerce row used as the anchor: Search CPC $1.16, CTR 3.82%, conversion rate 3.09%.
  Cross-industry Display Network: CPC $0.44, CTR 0.39%, conversion rate 0.72%.
- **Meta (Facebook/Instagram) 2026 benchmarks** —
  [webfx.com/blog/social-media/meta-benchmarks](https://www.webfx.com/blog/social-media/meta-benchmarks/).
  Facebook: CTR 0.72–1.49%, CPC $1.06–1.72, ROAS ~2.79x average. Instagram Feed: CTR 0.22–0.88%,
  CPC $3.35. Instagram Stories: CTR 0.33–0.54%, CPC $1.83.

Bing and Naver don't have their own 2026 benchmark reports as easily available as Google/Meta, so
they're parameterized relative to Google's numbers using well-documented general patterns (Bing
Ads CPC typically runs 25–35% below Google's for the same query intent; Naver is modeled as a
smaller, Korea-focused market at roughly Google-generic-search pricing).

## Generation logic (see `scripts/generate_campaign_data.py` for the exact code)

1. **11 campaigns** across 5 platforms (Google, Bing, Naver for Search; Facebook, Instagram for
   Display), each assigned a bid strategy (Manual CPC, Maximize Conversions, Target ROAS, Target
   CPA) and a base daily impression volume, CTR, CPC, conversion rate, and average order value
   (AOV), each set within or near the cited benchmark ranges above.
2. **181 days** (Feb 1 – Jul 31, 2026) of daily rows per campaign.
3. **Seasonality**: a month-level multiplier rising from 0.90x (February) to 1.20x (July),
   modeling a travel-booking business building toward peak summer travel season, plus a 1.10x
   weekend multiplier (more browsing/research on weekends) — both are modeling assumptions, not
   derived from a specific external source.
4. **Daily noise**: impressions, CTR, CPC, conversion rate, and AOV are each drawn from a normal
   distribution centered on the campaign's base parameter, so no two days are identical and the
   data behaves like a real, noisy time series rather than a smooth curve.
5. **Diminishing returns (the mechanism that makes budget reallocation a real exercise, not a
   trivial one)**: each campaign is tagged internally as `efficient` or `saturated`. Saturated
   campaigns' CPC drifts upward ~18% over the 6-month window (rising marginal cost, consistent
   with a campaign that's already spending past its efficient scale); efficient campaigns hold
   roughly flat CPC (~3% drift, noise only). This tag is a simulation input, not something the
   analysis "discovers" — the point is that the resulting cost/ROAS patterns are internally
   consistent and directionally realistic, not that the finding is a surprise to the person who
   built the simulation. The Excel analysis re-derives the same story independently from the
   output data (ROAS, marginal-return ranking), the way it would from real data.

## Reproducing this dataset

```bash
python3 scripts/generate_campaign_data.py
```

Fixed seed (42) — reruns produce a byte-identical CSV.
