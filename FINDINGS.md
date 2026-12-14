# Shelf Horizon — exact calendar risk

## Primary result

The preregistered192 authored two-product MNL worlds produce384 baseline/global-calendar comparisons under inventory-agnostic execution. Expected revenue never falls. The worst20% mean falls in146 comparisons:130/192 for uniform-myopic prefixes,16/192 for uniform nonempty assortments. It rises in206 and ties in32. These are census counts of authored settings and baselines, not independent empirical observations or estimates of real-shop prevalence.

The exact mean-constrained risk review finds a deterministic calendar with a strictly better lower-tail mean and at least the greedy calendar’s mean in100/384 comparisons (56myopic,44nonempty). In the remaining284 it ties. This is an enumerated model-specific option, not a scalable algorithm or a general theorem.

## Source interpretation

The source guarantees expected-revenue preservation, not tail preservation in every world. Its reported tail improvements are empirical. The finite adverse examples do not contradict its theorem. Our implementation follows its formulas; author code was not acquired. The source’s54 larger instances and published numeric results were not reproduced.

A uniform-myopic “mixture” can have singleton support. Do not describe these as removing assortment randomness: when support has one assortment, the global sweep can still change its offered subsets, but there is no original assortment randomness. Both preregistered baselines remain in the primary result; post-result descriptive stratification by support size is shown separately.

## Concrete first-cohort example

World0 has weights(1,1), revenues(1,2), capacity(1,1), three periods. Uniform-myopic selects only product2 in every period (singleton support). Mean7/4 and lower-tail3/4 become2 and3/8 after the global sweep’s calendar[product1,product2,product2]. The exact mean-feasible review picks[both,both,both], mean19/9 and lower-tail22/27. The improvement concerns this known-demand finite model; no customer data were fitted or verified.

## Secondary inventory-aware execution

The same greedily constructed calendars are also evaluated after dropping stocked-out products before recomputing MNL probabilities. There are138 tail losses out of384, zero mean losses versus the corresponding randomized counterpart, and268 risk-review tail improvements at retained-or-higher mean. These are separate secondary results. A source inventory-agnostic comparison does not by itself prove an aware baseline-versus-calendar ordering.

## Exactness and independent validation

All86016 deterministic world/calendar pairs in each of two execution modes are retained as exact rational joint-revenue distributions:172032 rows. Each distribution conserves probability exactly. The independent checker validates full cohort/calendar coverage, all mean/tail arithmetic, full frontiers and risk-feasible choices. Every one of86016 inventory-agnostic means agrees with an independently implemented per-product Bernoulli polynomial calculation. All3072 baseline/selected-endpoint distributions are independently recomputed by complete categorical purchase-path enumeration in both execution modes.18432 coordinate candidate means and monotonicity/tie-breaks are checked independently. This does not claim independent path enumeration of every one of172032 full distributions.

First runner completed all192 worlds in about22seconds on this machine; this is not a speed comparison. First outputs are preserved. Fresh reproduction and publication remain separate gates.
