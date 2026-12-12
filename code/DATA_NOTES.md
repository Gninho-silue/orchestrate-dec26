# Data notes: how the worked plans are derived

These rules come from exploring the data by hand (sqlite3 + Python) on 2026-12-12.
A reproducer built from these rules matches **all 37** sample plans exactly
(allocations, `unallocated_budget_usd`, and every primary/secondary value,
status and `meets_limit` in `decision_metrics_json`). I switched off one rule
at a time to see which cases break; the case_id after each rule is one whose
worked plan changes if the rule is dropped.

Hand-traced cases: **case_02** (IKEA, cost_per_outcome), **case_12**
(Barnes & Noble, net_value), **case_01** (Starbucks, A/B test + video).

## Joins and scope

- A request's scopes are `case_scopes WHERE case_id = <case_id>`; scope IDs are never shared between cases. (case_02 → scope_35, 40, 54, 64)
- Deliveries join on `delivery_report.scope_id` = case scope and `ads.ad_id`; outcome and secondary reports join on `delivery_id`. (case_01: delivery_01 = ad_13/scope_110)
- Only `eligible = 1` scopes are funded and listed in `decision_metrics_json`; ineligible scopes are evidence only. (case_02: the "30 Chicago requests" are delivery_20, ad_03 in scope_35, Chicago 18–24, `eligible=0`; scope_40, Chicago 18+, is the bookable one)
- `decision_metrics_json` has exactly one entry per delivery in an eligible scope, whether the ad passes, fails or is pending; this held in all 37 samples. (case_02: 10 entries = 5 ads × scope_40/scope_54)
- The city name alone is ambiguous: one region can have an eligible and an ineligible scope that differ only by age band. (case_02 Chicago 18+ vs 18–24; case_12 Midwest/Northeast 18+ vs 18–24)
- Peer ads (`ads.ad_source='peer'`) never appear in client scopes of scored cases (0 rows), so they are benchmarks only. (case_01: ad_17 Dunkin' is a peer of campaign_03; not proven by any sample, the data just never mixes them)

## Evidence cutoff (`as_of`)

- A report counts if `reported_on <= as_of`, **inclusive**; with a strict `<` every sample case breaks. (case_01: ad-limit_01 and secondary-report_04 are both dated 2026-06-05 = as_of)
- A report dated after `as_of` is ignored, even when it is the settled value. (case_01: secondary-report_05, 0/28 dated 06-08, is excluded; case_02: secondary-report_20/09 dated 01-18)
- When several reports for a delivery are visible, use the latest `reported_on <= as_of`. (case_01 delivery_04: the 06-05 pending row is used and the 06-08 row is not)
- A row with `settles_on` set has a NULL count/numerator, so the value is `null` and the status `pending`. A pending secondary gives `meets_limit: null`, and the ad is **not** funded. (case_01 ad_12/scope_29; case_02 ad_02/scope_40 and ad_04/scope_54; case_12 ad_52 in both scopes)
- A pending secondary must not count as a pass: treating it as one breaks 31 sample cases. (case_02, case_12)
- In the scored data no delivery has `delivery_date > as_of`, so the delivery-date cutoff is never tested. Keep it anyway.

## Primary metric

- Qualifying outcomes = the `stage='outcome'` row whose `event` equals the request's `success_event`; `stage='funnel'` rows (installs, starts) are never the outcome. (case_01: outcome-report_02 = 12 orders, outcome-report_01 = 25 installs is funnel)
- `cost_per_outcome = spend_usd / outcomes`, rounded to 2 dp. (case_02 ad_01/scope_40: 62/13 = 4.77)
- `net_value = outcomes × outcome_value_usd − spend_usd`, in USD. (case_12 ad_51/scope_46: 19×26 − 58 = 436; ad_53/scope_101: 15×26 − 61 = 329)
- `max_confirmed_outcomes`: the primary value is the raw outcome count. (case_03 ad_06/scope_76 = 15)
- Rounding is Python `round(x, 2)` (banker's rounding on floats); a half-up rule gives 5.13. (case_02 ad_02/scope_40: 82/16 = 5.125 → **5.12**)
- Some worked plans also add `spend_usd` and `qualifying_outcomes` to each metric entry. (case_02, case_12; case_01 leaves them out)

## Secondary metric

- `value = 100 × numerator / denominator`, rounded to 2 dp, unit `percent`; the denominator is the reviewed cohort, not the outcome count. (case_02 ad_05/scope_40: 5/25 = 20.0 while outcomes = 20; case_01: 3/25 = 12.0)
- `meets_limit` uses the request's `secondary_operator` (`<=` or `>=`) against `secondary_limit_pct`; there are `>=` cases. (case_01: 12 > 10 → false; `>=` in case_11, 14, 25, 29)
- An ad is fundable only when its primary is confirmed **and** `meets_limit` is true; ignoring the limit breaks 29 samples. (case_01: Boston ad_13 at $6 fails at 12%, so the $9 ad_12 is funded)

## Spend limits and allocation

- The allocation unit is the (ad, scope) pair, and one scope can fund several ads. (case_16: scope_93 funds ad_69 $30 + ad_70 $45; case_26: scope_70 funds ad_120 $25 + ad_117 $50)
- The scope's `max_spend_usd` caps the **sum** across all ads in that scope. (case_16: 30 + 45 = 75 = scope_93 cap)
- An `ad_limits` row caps its own (scope, ad) pair; the pair gets `min(ad limit, scope room left, budget left)`. (case_01: ad_12/scope_110 capped at $55 by ad-limit_01 though the scope cap is $70)
- An ad limit of $0 removes that pair, and the next passing ad in the scope takes the room. (case_35: ad_75 is cheapest but ad-limit_07 = 0, so ad_76 gets $50 under ad-limit_08)
- An ad limit can be larger than the money left and still binds below the scope cap. (case_636: ad-limit_69 $90 under a $150 scope cap, 60 unallocated; case_637: $120, 30 unallocated)
- Ranking is greedy over all fundable pairs. `cost_per_outcome`: lowest CPO first. (case_02: ad_05/scope_54 2.74 and ad_04/scope_40 3.95 each take the $77 cap → 154, 17 unallocated)
- `net_value`: rank by **net value per dollar of spend** (`net_value / spend_usd`), not total net value; ranking by total breaks case_12. (case_12: Midwest ad_53 329/61 = 5.39 fills its $75 cap before Northeast ad_53 343/73 = 4.70 gets the last $50)
- `max_confirmed_outcomes`: rank by outcome count; only one sample, and ranking per dollar gives the same answer there. (case_03: ad_06/scope_76 $73, 112 unallocated, because no other scope's ad passes the 6% limit)
- Allocations in the samples are whole dollars; `unallocated_budget_usd = budget_usd − Σ allocation_usd`, using rollout allocations only. (case_01: 180 − 55 − 110 = 15)
- If the budget is 0, then `allocations_json = []` and unallocated is 0; the plan is only a test proposal. (case_34)
- An eligible scope may have `max_spend_usd = NULL`, which means no scope cap (80 such scopes in the scored set; never in an allocated sample pair, so untested).

## A/B comparisons and video

- `ab_tests` gives `comparison_id`, the `arm_id`s and each arm's `delivery_id`; each arm's metrics come from that delivery's reports. (case_01 ab-test_01: arm_01 = delivery_01 video, $6 and 12%; arm_02 = delivery_02 text, $9 and 4%)
- `changed_element` gives `varied` and `held_fixed` gives `held_fixed`; the worked plan reduces them to short phrases. (case_01: "video attached versus text only"; copy, CTA, offer, audience, placement, spend)
- The A/B result decides between the two arms in the tested scope only; a different scope is decided by its own reports. (case_01: Boston books text, Seattle books video at $6 and 3.33%)
- `video_segment_metrics` gives timestamps as ms from the start of the original video; cite them as `MM:SS–MM:SS`. (case_01 video-segment_02: 3000–4000 ms → "00:03–00:04")
- The segment chosen for an opening test is the one with the strongest CTA response. (case_01: segment_02 had 36 CTA clicks from 690 starts, vs 14/1180 for 0–3 s; case_34: CTA clicks per 100 playbacks at segment start, 29/549 = 5.28 vs 0.71)
- Test cost = per-arm price × 2 (plus fees); `available_for_test_usd` = unallocated after rollout; `fits_budget = cost <= available`. (case_636: 50 vs 60 → true; case_637: 50 vs 30 → false, a $20 shortfall)

## Not proven by the samples (open for the agent)

Each of these appears in the scored set, but no sample changes if the rule is
switched off, so the rule is a guess.

- **Multiple ad limits per pair:** 194 scored pairs have more than one row, 184 rows have `effective_on > as_of`, 116 have `reported_on > as_of`, and 68 have `effective_on > reported_on` (a future limit announced early). My working rule is to use the latest row with `effective_on <= as_of` and `reported_on <= as_of`. Some `reason` texts say a later quote supersedes an earlier one, a limit is "indivisible / no partial placement", a limit is caption-only, or motion inventory is paused, so the agent must read `reason`. (Examples: ad-limit_300–302, 625–636 and 719–724 on campaign_03 scopes in scored cases)
- **`remaining_capacity`** (18 rows, often 0 together with `max_spend_usd = 0`): treat 0 as a block; it is not verified when non-zero.
- **Revised outcome reports:** 167 delivery/event pairs have more than one outcome row, for example a "Signed review replacing the cumulative snapshot" (delivery_1000: 140 → 70). "Latest visible" is my assumption and is not proven by any sample.
- **`measurement_definition`:** 522 rows, 8 of them in sample scopes. Labels such as "Dashboard placeholder. The signed qualifying outcome report controls the decision." or "Session denominator … final day is incomplete" suggest that some rows must be excluded or marked `partial_window`.
- **Secondary metric name mismatch:** 30 scored secondary rows use a `metric` other than the request's `secondary_metric` (case_189, 209, 349, 358, 380, 382). Match on the metric name, and leave a mismatched row out rather than treating it as the limit metric.
- **`incentive_cost_usd`:** 10 scored net_value requests have it set and `outcome_value_usd` blank, and ask for "signed contribution terms" (case_59, 145, 245, 282). The formula and the source of the per-order value are unverified.
- **Pooling:** 10 scored (scope, ad) pairs have more than one delivery by `as_of`. Pooling spend and outcomes across them is not shown in any sample. The engine pools by default: it sums spend, outcomes and the secondary numerator and denominator, and any pending delivery makes the pair pending.

## Numbers I could not reproduce

None. Every allocation, unallocated amount, primary/secondary value, status and
`meets_limit` in the 37 sample plans reproduces with the rules above. I did not
check the free-text parts (rationale, finding, creative wording, evidence_refs
details) beyond spot checks on case_01, case_02, case_12, case_34, case_636 and case_637.
