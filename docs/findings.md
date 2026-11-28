# Italian Lotto experiment audit

Four fixed rules for choosing five numbers yielded hit rates between 25.03% and 26.14% in the temporal replication. A fair draw gives a 25.365% chance of at least one match. None of the four rules cleared the prespecified 5% threshold. This result concerns these rules and this endpoint. The intervals below show the size of improvements still compatible with the sample.

## Forecast accuracy

For each wheel, the hot rule picked the five most frequent numbers in its previous 250 draws, the cold rule picked the five least frequent, and the overdue rule picked the five absent longest. The fourth rule repeated the wheel's last draw. Ties went to the smaller number. Every rule made one five-number forecast per eligible wheel-draw. Each forecast could use only earlier dates.

| Rule | Historical hits / 96,212 | Replication hits / 3,883 | Replication rate | Individual 95% interval | Adjusted one-sided p |
| --- | ---: | ---: | ---: | ---: | ---: |
| Hot | 24,262 | 1,015 | 26.14% | 24.76–27.55% | 0.551 |
| Cold | 24,362 | 995 | 25.62% | 24.26–27.03% | 0.774 |
| Overdue | 24,570 | 1,003 | 25.83% | 24.46–27.24% | 0.774 |
| Repeat previous draw | 24,446 | 972 | 25.03% | 23.68–26.43% | 0.774 |
| Seeded uniform control | 24,441 | 945 | 24.34% | 22.99–25.72% | Separate control |

The expected number of successes in the replication is 984.92 per rule. Under the null, draws are uniform without replacement and independent across wheels and dates. For any five-number ticket the conditional probability of at least one hit is 1 − C(85,5)/C(90,5). This stays constant when the forecast adapts to past results. The replication used one-sided exact binomial tests, with Holm adjustment over the four predictive rules. The intervals are individual, two-sided Clopper–Pearson intervals. The control used NumPy PCG64 and a fixed seed per wheel. The study did not identify a PRNG or reconstruct a seed from lottery outcomes. [Score and match-count table](../reports/prediction_scores.csv) · [Hypergeometric distribution](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.hypergeom.html) · [Binomial test](https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.binomtest.html)

The historical scores used the regional CSV. They include every draw after a 250-draw warmup on each of ten wheels. The replication covered every wheel on all 353 draw dates from 2025-03-21 to 2026-11-27, including Nazionale, using earlier operator data for warmup. The rules, primary outcome, cutoff and multiplicity adjustment were specified before the replication was scored. This was a retrospective temporal replication using already published outcomes. [Protocol](protocol.md)

## The five original portfolios

The first experiment estimated the frequency of each pair, triple and quadruple on each wheel, increased its estimate when a combination had been absent longer than usual, and used fractional Kelly sizing. The prototype dropped bets below EUR 1. The March 2025 run placed zero bets, leaving its ROI undefined.

An early comparison on the first 10,000 regional rows produced EUR 100 in winnings on EUR 247.39 staked for both standard and combined. The October 2 comparison recorded the same totals for standard but EUR 132.50 on EUR 320.94 for combined. Differences in the early configurations are undocumented, so the results are reported separately. In the October 10 full-history run all five portfolios lost money, with ROI ranging from −30.49% to −75.06%. That evaluation pooled wheel rows, could include other results from the target date, and lacked a matched fair-draw benchmark. It could not answer whether a rule forecast more accurately than chance. [Results from the 2025 experiments](../reports/2025_portfolio_results.csv)

The original code simulated stakes on exact pairs, triples and quadruples. The revised replay generated each entire portfolio before the target date and settled all its active wheels together. We used 25 complete prior draw dates, an approximation to the original window of 250 pooled rows, a EUR 100 budget per date and a 0.25 Kelly multiplier. Each ticket of size *k* has null hit probability C(5,*k*) / C(90,*k*). Summing those probabilities gives expected hits. Weighting each by its stake and gross multiplier gives expected winnings, including for overlapping tickets.

| Period | Strategy | Active / scored dates | Tickets | Hits / expected | Stake (€) | Gross winnings / expected (€) |
| --- | --- | ---: | ---: | ---: | ---: | ---: |
| Historical | Standard | 1,060 / 1,060 | 16,863 | 50 / 40.52 | 1,825.76 | 1,340.00 / 1,118.55 |
| Historical | Hot/cold | 687 / 1,060 | 1,365 | 4 / 3.22 | 193.03 | 102.50 / 109.92 |
| Historical | Cycles | 1,060 / 1,060 | 26,520 | 74 / 63.94 | 103,465.95 | 71,957.50 / 63,764.98 |
| Historical | Properties | 1,060 / 1,060 | 529,305 | 0 / 1.04 | 105,799.93 | 0 / 24,843.54 |
| Historical | Combined | 1,060 / 1,060 | 543,248 | 35 / 34.57 | 104,561.85 | 14,060.00 / 33,047.37 |
| Replication | Standard | 106 / 353 | 115 | 1 / 0.29 | 14.20 | 32.50 / 8.86 |
| Replication | Hot/cold | 7 / 353 | 7 | 0 / 0.02 | 0.84 | 0 / 0.52 |
| Replication | Cycles | 353 / 353 | 10,991 | 26 / 26.57 | 35,274.08 | 21,187.50 / 21,753.70 |
| Replication | Properties | 353 / 353 | 176,500 | 0 / 0.35 | 35,300.00 | 0 / 8,289.01 |
| Replication | Combined | 353 / 353 | 187,356 | 25 / 26.63 | 35,156.41 | 10,000.00 / 14,932.91 |

The historical replay scores every tenth eligible date. The replication scores every date. Standard's positive replication ROI (+128.87%) came entirely from one winning ticket, returning EUR 32.50 on EUR 14.20 staked across the period. Properties had 176,500 replication tickets and only 0.35 hits expected. Several tickets share numbers or target the same draw, so a binomial test on the ticket count would give misleading uncertainty. These results are descriptive. Stakes can be fractions of a euro, the same budget resets each date, and the gross payout multipliers stay fixed across eras. ROI here measures the rules of this simulation. [Date-level portfolio ledger](../reports/portfolio_dates.csv)

## What changed after the audit

| Original experiment | Consequence and correction |
| --- | --- |
| Training and scoring moved through wheel rows, with a stride of ten rows across changing wheel schedules. | Training could include outcomes from the target date. Only one wheel of a multi-wheel portfolio was settled each time. The revised unit is a complete calendar draw date with a strict earlier-date boundary. |
| Some strategies abstained. The reports called evaluated rows “total bets” and included rows with zero stake on the target wheel. | The revised ledger distinguishes scored dates, active dates, actual tickets, and hits. Negative ROI alone cannot establish whether forecasts beat chance. |
| Theoretical ticket probabilities used 1/C(90,k) as a fallback. Stake sizing divided expected net gain by the gross payout multiplier. | A draw contains C(5,k) winning combinations. Binary Kelly sizing uses the net multiplier, and the implementation caps total stakes after cent rounding. Frequency boosts and the historical payout schedule remain heuristic assumptions. |
| The wheel-overlap test used 5/90 for the event that two five-number draws share any number. | In 414,661 same-day comparisons, 104,663 shared a number (25.24%). The correct reference is 25.37%. Pairs within one date can share wheels, so the comparison is reported descriptively. |
| Gap lengths came from CSV row labels with inactive wheels interleaved. A continuous-null KS test was applied to discrete, pooled, fitted gaps. | The revised analysis counts completed waiting intervals per number within each wheel. The mean is 17.97 wheel-draws. The theoretical uncensored geometric mean is 18. Boundary censoring and dependence among numbers matter for inference. |
| A runs-test multiplication overflowed, lags were pooled across wheels, and the summary supplied a fixed p-value for autocorrelation. The marginal count test treated the five extracted balls as independent. | The checks now use wheel-specific first-ball sequences, Python integer counts, and a finite-population correction for sampling five distinct numbers. The marginal-frequency test gives raw asymptotic p = 0.0195. Across the exploratory family of one marginal, ten runs and 500 lag tests, the smallest Bonferroni-adjusted p is 0.130. |
| The decade analysis used draws/90 as the expected occurrence count. It described the resulting roughly +400% deviations as bias. | The correct expected count per number is draws × 5/90. Number 81 was above expectation in 11 of 16 decades and number 36 in 3 of 16. The mean adjacent-decade correlation across the 90 numbers is 0.052, reported descriptively. |

The original Sharpe ratios assumed 252 independent investment days per year. The old drawdown used the sum of all future stakes as initial capital. The maintained comparison labels its return-to-volatility ratio per active date and its drawdown relative to prefunded stakes. Neither measure is used for the forecast-accuracy conclusion. [Recomputed draw checks](../reports/draw_checks.json)

## What the data cover

The historical CSV was collected on 2025-03-21 from 155 yearly pages of regional draws. The collection excluded the national wheel. Of 106,160 rows, 7,448 contained five zeros. The remaining 98,712 have unique date/wheel keys and five distinct integers in range. They span 10,616 dates from 1871-01-07 to 2025-03-20. The CSV has SHA-256 `22c6291d0821d14b017cc827ba1e9f44e3423d85460657f035774e492911ab57`. [Source of regional draws](https://www.lotteria-nazionale.com/lotto/estrazioni/archivio-2025)

The operator file supplies 77,561 wheel-draws from 1939-01-07 to 2026-11-27. Over the shared regional coverage before the original cutoff, 70,495 date/wheel keys occur in both archives. Five shared keys contain different number sets. Six keys occur only in each source, including four same-wheel draws with identical numbers recorded on different dates. The historical results preserve the data available to the original experiment. The replication uses operator records for both history and outcomes. The pre-1939 records have no cross-check against this operator file. [Operator archive](https://www.lotto-italia.it/lotto/estratti-ruote) · [Source comparison](../reports/draw_checks.json)
