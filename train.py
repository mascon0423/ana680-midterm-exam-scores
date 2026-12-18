"""Reproduce the midterm model from Kaggle's StudentsPerformance.csv."""
import csv
import hashlib
import pickle
from pathlib import Path

from sklearn.linear_model import LogisticRegression
from sklearn.metrics import confusion_matrix
from sklearn.model_selection import StratifiedKFold, cross_val_score, train_test_split
from sklearn.pipeline import make_pipeline
from sklearn.preprocessing import StandardScaler

ROOT = Path(__file__).resolve().parent
FIELDS = ("math score", "reading score", "writing score")
GROUPS = tuple("group " + letter for letter in "ABCDE")


def train():
    path = ROOT / "StudentsPerformance.csv"
    if hashlib.sha256(path.read_bytes()).hexdigest() != "ade5869dba8b2d3e2b96379359fb2f61cb0308e8394d9b1ba37e174cfe3bee69":
        raise ValueError("Expected the original Kaggle version 1 CSV, unedited.")
    with path.open(newline="", encoding="utf-8") as source:
        rows = list(csv.DictReader(source))
    scores = [[int(row[name]) for name in FIELDS] for row in rows]
    labels = [row["race/ethnicity"] for row in rows]
    x_train, x_test, y_train, y_test = train_test_split(
        scores, labels, test_size=0.2, stratify=labels, random_state=42
    )
    model = make_pipeline(StandardScaler(), LogisticRegression(max_iter=1000))
    folds = StratifiedKFold(5, shuffle=True, random_state=42)
    print(f"Mean training-fold validation accuracy: {cross_val_score(model, x_train, y_train, cv=folds).mean():.2%}")
    model.fit(x_train, y_train)
    majority = max(GROUPS, key=y_train.count)
    print(f"Majority baseline ({majority}): {y_test.count(majority)/len(y_test):.2%}")
    print(f"Test accuracy: {model.score(x_test, y_test):.2%}")
    matrix = confusion_matrix(y_test, model.predict(x_test), labels=GROUPS)
    print("Rows actual, columns predicted, groups A through E:")
    print(matrix)
    (ROOT / "model.pkl").write_bytes(pickle.dumps(model, protocol=5))


if __name__ == "__main__":
    train()
