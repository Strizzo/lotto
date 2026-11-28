# Can historical draws predict the Italian Lotto?

**No. None of the four rules we tested showed a reliable advantage over chance in predicting the next draw on the same wheel.**

Each rule picked five numbers and scored a hit if at least one appeared. Across the 3,883 wheel-draws after the historical cutoff, picking the five most frequent numbers from the previous 250 draws scored highest. It hit **1,015 times (26.14%)**, against **985 hits expected by chance (25.37%)**. A difference this large is compatible with chance after accounting for all four rules (Holm-adjusted *p* = 0.551). The sample leaves room for small effects.

![Hit rates and individual 95% exact intervals on 3,883 new wheel-draws, with the fair-draw probability marked at 25.37%.](reports/replication.png)

The project began with 98,712 regional wheel-draws from January 1871 to March 2025. An audit of the original experiments found same-date information leakage and an incorrect chance baseline. The revised study also replays the five original betting portfolios, tracking their hits and gross winnings against the chance expectation for their actual tickets. [Findings and limitations](docs/findings.md) · [Evaluation protocol](docs/protocol.md)

## Reproduce the results

Run from the repository root. The published run used Python 3.12.3, NumPy 2.3.3, pandas 2.3.3, SciPy 1.16.2 and Matplotlib 3.10.7.

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python -m unittest discover -s tests -v
curl -fL https://www.brightstarlottery.it/STORICO_ESTRAZIONI_LOTTO/storico.zip -o /tmp/italian-lotto-storico.zip
python -m scripts.audit_draws /tmp/italian-lotto-storico.zip > reports/draw_checks.json
python -m scripts.audit_predictions /tmp/italian-lotto-storico.zip reports/prediction_scores.csv --plot reports/replication.png
python -m scripts.audit_portfolios /tmp/italian-lotto-storico.zip reports/portfolio_dates.csv --workers 4
```

The operator appends to its ZIP. The reader selects records through **2026-11-27** and checks their normalized SHA-256, so changes to the audited history are visible. The original regional CSV remains versioned with its extraction order intact. Both inputs store five distinct integers from 1 to 90 per valid wheel and date. [Official archive](https://www.lotto-italia.it/lotto/estratti-ruote) · [Source of regional draws](https://www.lotteria-nazionale.com/lotto/estrazioni/archivio-2025)

For a short portfolio replay on the bundled data:

```bash
python -m scripts.backtest data/italian_lotto_results.csv 100 --strategy cycles --wheel Roma --past_draws 25 --end_index 125
```

The date index is zero-based and the upper bound is exclusive. The example scores 100 Rome draws after a 25-draw warmup. Monetary amounts are simulated using the project's fixed, gross payout schedule.
