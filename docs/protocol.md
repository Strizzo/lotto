# Evaluation protocol

The regional CSV ends on 2025-03-20. Its outcomes were available when the original strategies were developed. Use it as exploratory history. For a temporal replication, use the operator archive after that cutoff, scored separately. Keep all available wheels in each source. Use the operator series from 1939 for replication training, including the national wheel. Fix the following choices before inspecting replication scores.

## Predicting five numbers

For each wheel and every draw after 250 valid prior draws on that wheel, predict five distinct numbers. Use four rules: the most frequent and the least frequent in the last 250 draws, the longest absent in that window (unseen numbers tie), and the five numbers in the previous draw. Break ties by ascending number. Include an independent seeded uniform ticket as a reproducibility control. Use only earlier dates. Update the history after each forecast. Include every eligible draw irrespective of the forecast.

The primary endpoint is at least one match. Under independent uniform five-of-90 draws its probability is exactly 1 − C(85,5)/C(90,5). The number of successes has a binomial null even for history-dependent tickets: the next success probability is constant conditional on the past. Test for improvement with one-sided exact binomial tests. Adjust the four replication p-values by Holm's procedure at 5%. Report the control separately and give unadjusted two-sided 95% exact intervals. Use the same summaries on the original sample as exploratory context. Do not tune the window or choose a winner using the replication scores.

## Re-evaluating the five original portfolios

Use the standard, hot/cold, cycles, properties and combined strategies with a shared EUR 100 nominal budget per draw date and a 0.25 Kelly multiplier. For a window comparable to the original 250 pooled wheel rows, use 25 complete earlier dates. Across the regional CSV score every tenth eligible date, starting at the first date with a full window. Across the newer operator dates score every eligible date, using earlier operator history for warmup. Settle all positive tickets on wheels drawn that date, record abstentions, and report actual hits and gross returns against the exact chance expectations for the identical ticket sizes, stakes and payout multipliers. Portfolio results are descriptive: several bets can win on a single draw. Treat the fixed-five experiment above as the inferential test. The original code contains historical betting heuristics and no implementation for reconstructing a generator or its state.
