"""Compare anomaly scores using synthetic, correlated transaction features."""
from pathlib import Path
import argparse
import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from sklearn.ensemble import IsolationForest
from sklearn.preprocessing import StandardScaler
from sklearn.metrics import average_precision_score, roc_auc_score, precision_score, recall_score, precision_recall_curve
from experiment_utils import save_results, comparison_plot


def generate(rng, count, anomalous=False):
    # Features: log amount, activity intensity, distance proxy, device-risk proxy.
    z = rng.normal(size=(count, 4))
    x = np.column_stack([z[:, 0], .8*z[:, 0] + .6*z[:, 1], z[:, 2], .5*z[:, 2] + .8*z[:, 3]])
    if anomalous:
        kind = rng.integers(0, 3, size=count)
        x[kind == 0, 0] += 3.5
        x[kind == 1, 2:] += 2.8
        x[kind == 2, 1] -= 3.5
    return x


def run(seeds, output):
    rows = []
    for seed in seeds:
        rng = np.random.default_rng(seed)
        train = generate(rng, 2000)
        validation = generate(rng, 1000)
        test = np.vstack([generate(rng, 1900), generate(rng, 100, anomalous=True)])
        truth = np.r_[np.zeros(1900, dtype=int), np.ones(100, dtype=int)]
        scaler = StandardScaler().fit(train)
        train, validation, test = (scaler.transform(x) for x in (train, validation, test))
        forest = IsolationForest(n_estimators=150, random_state=seed, n_jobs=1).fit(train)
        scorers = {"max_zscore": lambda x: np.abs(x).max(axis=1),
                   "isolation_forest": lambda x: -forest.score_samples(x)}
        for name, score in scorers.items():
            threshold = np.quantile(score(validation), .95)
            values = score(test)
            prediction = values > threshold
            rows.append(dict(seed=seed, model=name, average_precision=average_precision_score(truth, values),
                             roc_auc=roc_auc_score(truth, values), precision=precision_score(truth, prediction, zero_division=0),
                             recall=recall_score(truth, prediction),
                             false_positive_rate=float(prediction[truth == 0].mean()), threshold=float(threshold)))
            if seed == seeds[0]:
                precision, recall, _ = precision_recall_curve(truth, values)
                plt.plot(recall, precision, label=name)
    plt.axhline(.05, linestyle="--", color="gray", label="Anomaly prevalence")
    plt.xlabel("Recall")
    plt.ylabel("Precision")
    plt.title("Synthetic transactions: first seed")
    plt.legend()
    plt.tight_layout()
    plt.savefig(output / "precision_recall.png", dpi=160)
    plt.close()
    save_results(rows, output, {"dataset": "synthetic; not actual financial transactions", "seeds": seeds,
                              "train_normal": 2000, "validation_normal": 1000,
                              "test_normal": 1900, "test_anomalous": 100, "validation_fpr_target": .05})
    comparison_plot(rows, "average_precision", output / "comparison.png", "Anomaly detection: average precision")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--seeds", nargs="+", type=int, default=[11, 22, 33])
    parser.add_argument("--output", type=Path, default=Path(__file__).parent / "results")
    args = parser.parse_args()
    args.output.mkdir(parents=True, exist_ok=True)
    run(args.seeds, args.output)
