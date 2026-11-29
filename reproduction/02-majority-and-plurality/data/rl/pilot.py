"""Reproduce pilot estimates per 128 observed completions per question."""
from pathlib import Path
import csv
import numpy as np
from scipy.stats import hypergeom


def main():
    with Path(__file__).with_name("counts.csv").open() as stream:
        rows = list(csv.DictReader(stream))
    assert len({row["problem_id"] for row in rows}) == len(rows) == 500
    successes = np.array([[int(row["base_correct"]), int(row["simplerl_correct"])]
                          for row in rows])
    assert np.all((successes >= 0) & (successes <= 128))
    assert tuple(successes.sum(axis=0)) == (39291, 49877)
    rng = np.random.default_rng(104)
    weights = rng.multinomial(500, np.full(500, 1/500), size=10000)/500
    gap_one = (successes[:, 1] - successes[:, 0])/128
    print("k,base_binary,rl_binary,rl_minus_base,interaction,ci_low,ci_high,plurality_gap_low,plurality_gap_high")
    for k in range(1, 128, 2):
        binary = hypergeom.sf(k//2, 128, successes, k)
        difference = binary[:,1] - binary[:,0]
        interaction = difference - gap_one
        ci = np.quantile(weights @ interaction, [0.025, 0.975])
        upper = hypergeom.sf(1, 128, successes, k) + hypergeom.pmf(1, 128, successes, k)/k
        means = binary.mean(axis=0)
        lower_gap = means[1] - upper[:,0].mean()
        upper_gap = upper[:,1].mean() - means[0]
        fields = [*means, difference.mean(), interaction.mean(), *ci, lower_gap, upper_gap]
        print(k, *(f"{100*v:.5f}" for v in fields), sep=",")


if __name__ == "__main__":
    main()
