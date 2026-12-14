# Exact calendar risk — prospective study

## Question
Does expectation-preserving assortment de-randomization also preserve the mean of the worst20% of revenue outcomes in a finite authored MNL cohort? The source proves a mean guarantee and reports empirical tail gains; it does not promise a tail guarantee. A counterexample would illustrate that boundary, not refute the paper. A useful extension is an exact mean/tail Pareto review of deterministic calendars.

## Source and implementation boundary
Full29-page paper/electronic companion read: Fadin/Topaloglu,24June2026, source URL/hash in sources/ACQUISITION.json. The source says its code was submitted to Manuscript Central. No author code acquired. Implement the stated model/formulas independently; do not call this a full54-instance reproduction. No GPU/model inference, clinical/account/security experiments, private data or paid API.

## Frozen cohort
Two products, one customer type, outside weight1. Preference vectors (1,1),(1,3),(3,1),(3,3); revenue vectors (1,2),(2,1),(1,5),(5,1); initial inventories (1,1),(1,2),(2,1),(2,2); horizons3,4,5. Full Cartesian product192 worlds, no seed selection. Each period has one independent customer; MNL p_i=v_i/(1+sum offered weights). Products have the specified integer revenue, capacity decremented on sale only.

Enumerate every deterministic assortment calendar (mask0..3 each period). There are64,256,1024 calendars at the respective horizons,86016 world-calendar pairs overall. Preserve all distributions and exact rational outputs; do not discard ties or unfavorable cases. Duplicate values at different horizons remain labelled distinct authored worlds, not independent empirical samples.

## Execution semantics
Primary: inventory-agnostic. The selected assortment is fixed regardless of inventory; a selected sold-out product causes no sale. Secondary: inventory-aware counterpart removes sold-out products before recomputing MNL probabilities. Keep these modes separate. The source’s per-product Bernoulli DP gives means under primary semantics, not the joint distribution or aware result.

## Baselines and de-randomization
Two independent-per-period baseline mixtures: (A) uniform over the source’s revenue-ordered prefixes up to its myopic-best prefix; descending revenue, product-index tie break; choose smallest prefix length among equal myopic means; (B) uniform over all three nonempty assortments. B is an authored baseline allowed by the general theorem, not one of the paper’s published numeric baselines. Empty mask is available to global search.

For each baseline, reproduce one chronological conditional-expectation sweep, fixing each period to the candidate with largest exact total inventory-agnostic mean. Support arm restricts candidates to that baseline’s support. Global arm allows all four masks. If multiple masks maximize the mean, use smallest integer mask. No MonteCarlo optimizer, local-repeat tuning, or favorable order search. Record every fixing step and objective before/after. The final global path is not assumed to dominate the support path; the paper itself states otherwise.

## Risk-review extension and endpoints
Compute exact terminal revenue distributions with rational arithmetic and sum worst20% revenue mass, including a fractional boundary atom; CVaR is that sum divided by.2. It is not a percentile. Primary endpoint: number of global-versus-random comparisons where mean is weakly improved but lower-tail mean strictly falls; report counts, exact mean/tail differences and all ties for each baseline and mode.192x2=384 global comparisons per mode. Also report support/global comparisons without hiding losses.

For each completed global calendar, identify the highest-CVaR deterministic calendar among all calendars whose mean is at least the global calendar’s mean; tie-break highest mean then lexicographically smallest mask sequence. This is an exponential finite enumeration and calibrated-model upper envelope, not a scalable new algorithm or a general guarantee. Show retained mean, exact tail gain/loss/tie, number of feasible calendars and the full mean/tail Pareto frontier. Keep the original greedy point visible. No inferential confidence interval: cohort is fully authored and exhaustively enumerated, not sampled real demand.

## Validation, failures and runtime
Before first outcomes, commit this protocol and the runner. Primary mass sums exactly1 and expected revenue from every calendar’s joint distribution must equal independently computed per-product capped Bernoulli expectation. An independent checker must verify full cohort/calendar coverage, means, tail-boundary arithmetic, all coordinate monotonicity traces and frontier/feasible choice. At every baseline and selected support/global/risk-review endpoint, independently enumerate complete categorical purchase paths in both execution modes and compare full terminal distributions. Record separately any checks not performed; do not call sampled checks complete.

First results written once, no overwrite. Stop on unexpected runtime/check failure and retain first failure; no ad-hoc seed/domain changes or silent fallback. Fresh reproduction must use a separate empty directory and match first rational outputs. Performance timing is observational, no speedup claim. The eventual application must label saved results versus custom hypothetical scenarios and never imply demand estimates are verified in a real shop.
