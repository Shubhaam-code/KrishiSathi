"""Pure-Python regression metrics for model benchmark result files."""
from __future__ import annotations
import math

def regression_metrics(actual: list[float], predicted: list[float]) -> dict[str, float]:
    if not actual or len(actual) != len(predicted): raise ValueError("actual and predicted must have equal non-zero lengths")
    errors = [p-a for a,p in zip(actual,predicted)]
    mae = sum(abs(e) for e in errors)/len(errors)
    rmse = math.sqrt(sum(e*e for e in errors)/len(errors))
    mean = sum(actual)/len(actual); total = sum((a-mean)**2 for a in actual)
    r2 = 1 - sum(e*e for e in errors)/total if total else (1.0 if all(e == 0 for e in errors) else 0.0)
    return {"mae": round(mae, 6), "rmse": round(rmse, 6), "r2": round(r2, 6)}

def classification_metrics(actual: list[int], predicted: list[int]) -> dict[str, float]:
    if not actual or len(actual) != len(predicted): raise ValueError("actual and predicted must have equal non-zero lengths")
    labels = sorted(set(actual) | set(predicted)); precisions=[]; recalls=[]; f1s=[]
    for label in labels:
        tp=sum(a==label and p==label for a,p in zip(actual,predicted)); fp=sum(a!=label and p==label for a,p in zip(actual,predicted)); fn=sum(a==label and p!=label for a,p in zip(actual,predicted))
        precision=tp/(tp+fp) if tp+fp else 0; recall=tp/(tp+fn) if tp+fn else 0
        precisions.append(precision); recalls.append(recall); f1s.append(2*precision*recall/(precision+recall) if precision+recall else 0)
    return {"accuracy": sum(a==p for a,p in zip(actual,predicted))/len(actual), "macro_precision": sum(precisions)/len(labels), "macro_recall": sum(recalls)/len(labels), "macro_f1": sum(f1s)/len(labels)}
