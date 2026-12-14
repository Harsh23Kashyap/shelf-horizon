# Shelf Horizon

An exact calendar review related to Mikhail Fadin and Huseyin Topaloglu’s *Killing the Case for Randomization in Dynamic Assortment Optimization*. Inspect expected revenue and the mean of the worst20% of outcomes before choosing an assortment calendar.

[Open the review](https://harsh23kashyap.github.io/shelf-horizon/)

## Finding

In192 small authored worlds, the genuinely randomized nonempty-assortment baseline loses lower-tail mean in16 cases after a global mean-greedy sweep, despite retaining or improving its mean in every case.176 improve the lower tail. The source-inspired myopic-prefix baseline is **deterministic in this entire cohort**; its130 tail losses are labelled assortment expansion, not removal of starting randomness.

Across both baselines, a complete model-specific mean-constrained risk review finds better lower-tail calendars in100/384 primary comparisons without reducing the greedy mean. The remaining284 tie. This is exponential enumeration in a small known-demand model, not a scalable new optimizer or empirical retail result. Read [FINDINGS.md](FINDINGS.md) for both execution modes and denominators.

## What was done

Full29-page paper and electronic companion read; prospective protocol committed before the runner or outcomes. Independent formula-based implementation, exact rational revenue distributions for all86,016 deterministic world/calendar pairs in each of two execution modes, and every first result preserved. The authors’ code was not acquired and their54 larger numeric instances were not reproduced. The source proves a mean guarantee; our adverse tail examples do not contradict it.

Private study chronology retained in the source record:6c2effa protocol;17e4d62 frozen runner;1d20a47 independent checker;9ca5606 first outputs and findings. Public history is deliberately curated to exclude private contact records and paper text.

## Use the review

Select a world, starting policy and execution mode. Compare the starting, support-only, mean-greedy and mean-constrained risk-review policies. Inspect the scatter, exact-distribution display, and all unique mean/tail points with calendar multiplicities. Use the accessible point selector as an alternative to clicking the chart. Copy/edit a calendar period; the browser recomputes that saved world. Trace the offers with a finite animation or static Next. Add an optional local note and export a JSON review receipt. Nothing is uploaded, mailed or persisted to a server.

Primary inventory-agnostic execution leaves stocked-out items in the offer; choosing one makes no sale. Secondary inventory-aware execution removes those items and recomputes MNL probabilities. The greedy calendar is still constructed with the source’s primary mean objective.

## Reproduce on a CPU

Python3.12+ and Node20+, no packages, model, credentials or GPU:

```sh
python check_results.py
node check_browser_math.mjs
python verify_release.py
python -m http.server 4656 --directory site
```

`study.py` refuses to overwrite first results. `verify_release.py` checks seals, independent validation, browser projection and full data projection; it runs a new study in a temporary empty directory and compares all194 deterministic scientific result bodies (uncompressed archive payloads; gzip container headers may vary by Python version). Observational elapsed-time metadata is excluded from byte-identity comparison. All192 exact raw world archives remain in `results/` with uncompressed hashes.

The browser uses rounded values and ordinary floating point for custom calculations. All172,032 browser distributions were checked against exact saved distributions to1e-12; maximum probability discrepancy was2.220446049250313e-16. The website’s unique-point projection preserves all mean/tail points and their calendar multiplicities; raw per-calendar distributions remain in the repository.

## Interpretation and validation limits

No fitted demand, customer data, population prevalence, confidence interval or real-shop performance claim. Two products, one customer type and horizons3–5 are a bounded sensitivity cohort. The best exact model-specific calendar need not remain best under uncertain demand. Soft risk constraints, model misspecification, switching costs and larger instances were not evaluated.

The independent checker verifies full calendar/cohort coverage and all distribution mass/mean/tail arithmetic; all86,016 agnostic means against per-product Bernoulli polynomials;3,072 baseline/selected distributions by full categorical purchase-path enumeration in both modes;18,432 fixing candidate means; all risk-feasible choices and nondominated frontiers. It does not separately path-enumerate all172,032 distributions.

Scoped native UI checks and manual gaps are recorded in [QA.md](QA.md). Successful CI and hosted-byte evidence are separate publication gates.

## Source

Fadin and Topaloglu,24June2026, [paper and electronic companion](https://people.orie.cornell.edu/huseyin/publications/derandomized_assort.pdf). Source attribution is retained; no paper PDF, fiction text or private contact records are redistributed. New study and application code by Harsh Kashyap. This independent companion is not an endorsed project.
