import os, pickle
import pandas as pd
from sklearn.ensemble import RandomForestClassifier
from sklearn.calibration import CalibratedClassifierCV
from sklearn.model_selection import StratifiedKFold, cross_val_predict
from sklearn.metrics import accuracy_score, roc_auc_score, recall_score, precision_score

FEATURES = ["G1", "G2", "absences", "studytime", "failures"]
PASS_PERCENTAGES = (33, 35, 40, 50)

# Uses student-mat.csv, and also student-por.csv if you put it in the same folder (more data = better model)
files = [f for f in ["student-mat.csv", "student-por.csv"] if os.path.exists(f)]
if not files:
    raise SystemExit("student-mat.csv not found in this folder.")
df = pd.concat([pd.read_csv(f, sep=";") for f in files], ignore_index=True)
print("Files used:", files, "| Records:", len(df))


def make_X(d):
    X = d[FEATURES].copy()
    X["trend"] = X["G2"] - X["G1"]
    return X


X = make_X(df)
bundle = {"models": {}, "metrics": {}, "n_records": len(df), "files": files, "importance": {}}

for pct in PASS_PERCENTAGES:
    cut = pct / 100 * 20                      # grades in the dataset are out of 20
    y = (df["G3"] < cut).astype(int)          # 1 = fails the final exam

    rf = RandomForestClassifier(n_estimators=400, min_samples_leaf=2, random_state=42)
    model = CalibratedClassifierCV(rf, method="sigmoid", cv=5)   # makes the percentages realistic

    # Honest test: every student is predicted by a model that never saw that student
    skf = StratifiedKFold(5, shuffle=True, random_state=42)
    proba = cross_val_predict(model, X, y, cv=skf, method="predict_proba")[:, 1]
    pred = (proba >= 0.5).astype(int)
    m = {"accuracy": accuracy_score(y, pred),
         "auc": roc_auc_score(y, proba),
         "recall": recall_score(y, pred),
         "precision": precision_score(y, pred, zero_division=0),
         "fail_rate": float(y.mean())}
    bundle["metrics"][pct] = m
    print(f"Pass {pct}%: accuracy={m['accuracy']:.3f}  AUC={m['auc']:.3f}  "
          f"recall={m['recall']:.3f}  precision={m['precision']:.3f}  fail_rate={m['fail_rate']:.2f}")

    model.fit(X, y)
    bundle["models"][pct] = model

    if pct == 50:
        base = RandomForestClassifier(n_estimators=400, min_samples_leaf=2, random_state=42).fit(X, y)
        bundle["importance"] = dict(zip(X.columns, base.feature_importances_))

pickle.dump(bundle, open("models.pkl", "wb"))
print("Saved models.pkl")
