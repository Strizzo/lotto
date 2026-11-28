"""Run the fixed-five prediction experiment from docs/protocol.md."""
import argparse
import pandas as pd

from lotto.data.loader import load_and_preprocess
from lotto.data.operator import CUTOFF, read_operator
from lotto.evaluation.prediction import evaluate


def plot_replication(scores, path):
    import matplotlib.pyplot as plt
    from matplotlib.ticker import PercentFormatter

    names = ['Hot', 'Cold', 'Overdue', 'Previous draw', 'Uniform control']
    fig, ax = plt.subplots(figsize=(7.2, 3.4), constrained_layout=True)
    for i, row in enumerate(scores.itertuples()):
        color = '#286980' if i < 4 else '#717171'
        ax.errorbar(row.rate, i, xerr=[[row.rate-row.ci_low], [row.ci_high-row.rate]],
                    fmt='o', color=color, capsize=4)
    ax.axvline(scores.chance.iloc[0], linestyle='--', color='#9b432e', label='Fair draw (25.37%)')
    ax.set_yticks(range(len(names)))
    ax.set_yticklabels(names)
    ax.invert_yaxis()
    ax.xaxis.set_major_formatter(PercentFormatter(1, decimals=0))
    ax.set_xlabel('Share of forecasts matching at least one number')
    ax.set_title('3,883 wheel-draws after the original study cutoff', loc='left')
    for edge in ('top', 'right'):
        ax.spines[edge].set_visible(False)
    ax.grid(axis='x', alpha=.2)
    ax.legend(frameon=False, loc='lower right')
    fig.savefig(path, dpi=160)
    plt.close(fig)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument('operator_zip')
    parser.add_argument('output_csv')
    parser.add_argument('--plot', help='Write a plot of replication rates and individual exact 95% intervals')
    args = parser.parse_args()
    legacy = load_and_preprocess('data/italian_lotto_results.csv')
    operator = read_operator(args.operator_zip)
    historical = evaluate(legacy).assign(period='historical')
    replication = evaluate(operator, after=CUTOFF).assign(period='replication')
    if args.plot:
        plot_replication(replication, args.plot)
    pd.concat([historical, replication]).to_csv(args.output_csv, index=False, float_format='%.9f')


if __name__ == '__main__':
    main()
