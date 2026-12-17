#!/usr/bin/env python3
# -*- coding: utf-8 -*-
"""
AI4S 工作流：小麦籽粒品种形态统计与分类复现
对标论文：Sun et al. (2025) Research on Wheat Seed Classification Based on
          Machine Learning Algorithms and Data Analysis Visualization
数据源：UCI Seeds Dataset (210 samples, 7 morphological features, 3 varieties)

本脚本由 SKILL (skills/wheat-analysis/SKILL.md) 驱动执行，输出结构化 JSON 结果，
供可视化网页读取。所有统计量均为真实计算，无硬编码。
"""

import json
import numpy as np
import pandas as pd
from pathlib import Path
from sklearn.model_selection import train_test_split, cross_val_score, StratifiedKFold
from sklearn.preprocessing import MinMaxScaler, StandardScaler
from sklearn.ensemble import RandomForestClassifier
from sklearn.naive_bayes import GaussianNB
from sklearn.svm import SVC
from sklearn.metrics import accuracy_score, classification_report, confusion_matrix
from sklearn.decomposition import PCA

ROOT = Path(__file__).resolve().parents[1]
DATA = ROOT / "data" / "seeds_dataset.txt"
OUT = ROOT / "docs" / "analysis_results.json"

FEATURES = [
    "area", "perimeter", "compactness", "kernel_length",
    "kernel_width", "asymmetry", "kernel_groove",
]
FEATURES_CN = {
    "area": "面积", "perimeter": "周长", "compactness": "紧密度",
    "kernel_length": "籽粒长度", "kernel_width": "籽粒宽度",
    "asymmetry": "不对称系数", "kernel_groove": "籽粒沟槽长度",
}
CLASS_NAMES = {1: "Kama", 2: "Rosa", 3: "Canadian"}


def load_data():
    df = pd.read_csv(DATA, sep=r"\s+", header=None, names=FEATURES + ["class"])
    df["variety"] = df["class"].map(CLASS_NAMES)
    return df


def describe(df):
    """按品种的描述统计：每个特征的均值与标准差。"""
    result = {}
    for label, name in CLASS_NAMES.items():
        sub = df[df["class"] == label]
        result[name] = {
            "n": int(len(sub)),
            "features": {
                f: {"mean": round(float(sub[f].mean()), 4),
                    "std": round(float(sub[f].std()), 4)}
                for f in FEATURES
            },
        }
    return result


def correlation(df):
    corr = df[FEATURES].corr(method="pearson")
    return {
        "labels": [FEATURES_CN[f] for f in FEATURES],
        "keys": FEATURES,
        "matrix": [[round(float(corr.iloc[i, j]), 3) for j in range(len(FEATURES))]
                   for i in range(len(FEATURES))],
    }


def scatter_samples(df):
    """导出散点样本（前两个主成分 + 原始二维），用于交互散点图。"""
    X = df[FEATURES].values
    Xs = MinMaxScaler().fit_transform(X)
    pca = PCA(n_components=2)
    pcs = pca.fit_transform(Xs)
    points = []
    for i, row in df.iterrows():
        points.append({
            "area": round(float(row["area"]), 3),
            "groove": round(float(row["kernel_groove"]), 3),
            "pc1": round(float(pcs[i, 0]), 4),
            "pc2": round(float(pcs[i, 1]), 4),
            "variety": row["variety"],
        })
    return {
        "points": points,
        "pca_var": [round(float(v) * 100, 1) for v in pca.explained_variance_ratio_],
    }


def build_models():
    return {
        "Random Forest": RandomForestClassifier(n_estimators=200, random_state=42),
        "Naive Bayes": GaussianNB(),
        "SVM": SVC(kernel="rbf", C=1.0, gamma="scale", random_state=42),
    }


def classify(df, feat_subset=None, scaling="minmax"):
    """按论文设置：Min-Max 标准化，60/40 分层划分，返回三模型准确率。"""
    feats = feat_subset or FEATURES
    X = df[feats].values
    y = df["class"].values
    scaler = MinMaxScaler() if scaling == "minmax" else StandardScaler()
    Xs = scaler.fit_transform(X)
    Xtr, Xte, ytr, yte = train_test_split(
        Xs, y, test_size=0.4, random_state=42, stratify=y
    )
    scores = {}
    cm = None
    reports = None
    for name, model in build_models().items():
        model.fit(Xtr, ytr)
        pred = model.predict(Xte)
        acc = accuracy_score(yte, pred)
        cv = cross_val_score(build_models()[name], Xs, y, cv=StratifiedKFold(5, shuffle=True, random_state=42))
        scores[name] = {
            "accuracy": round(float(acc) * 100, 2),
            "cv_mean": round(float(cv.mean()) * 100, 2),
            "cv_std": round(float(cv.std()) * 100, 2),
        }
        if name == "SVM":
            cm = confusion_matrix(yte, pred).tolist()
            reports = classification_report(
                yte, pred, target_names=[CLASS_NAMES[i] for i in [1, 2, 3]],
                output_dict=True, zero_division=0,
            )
    return {"features": [FEATURES_CN[f] for f in feats], "scores": scores,
            "confusion_matrix": cm, "report": reports, "n_train": len(ytr), "n_test": len(yte)}


def feature_experiments(df):
    """单特征分类实验：验证论文'粒沟长度是关键判别特征'的结论。"""
    out = {}
    for f in FEATURES:
        r = classify(df, feat_subset=[f])
        out[FEATURES_CN[f]] = {
            "SVM": r["scores"]["SVM"]["accuracy"],
            "Random Forest": r["scores"]["Random Forest"]["accuracy"],
            "Naive Bayes": r["scores"]["Naive Bayes"]["accuracy"],
        }
    # 论文最佳组合：面积+粒沟，宽度+粒沟，周长+粒沟
    combos = {
        "面积+沟槽": ["area", "kernel_groove"],
        "宽度+沟槽": ["kernel_width", "kernel_groove"],
        "周长+沟槽": ["perimeter", "kernel_groove"],
        "紧密度+不对称": ["compactness", "asymmetry"],
    }
    combo_out = {}
    for label, feats in combos.items():
        r = classify(df, feat_subset=feats)
        combo_out[label] = {k: v["accuracy"] for k, v in r["scores"].items()}
    return {"single": out, "combo": combo_out}


def main():
    df = load_data()
    assert len(df) == 210, f"样本数异常: {len(df)}"
    assert df[FEATURES].isnull().sum().sum() == 0, "存在缺失值"

    results = {
        "meta": {
            "dataset": "UCI Seeds Dataset (Wheat)",
            "n_samples": int(len(df)),
            "n_features": len(FEATURES),
            "classes": list(CLASS_NAMES.values()),
            "source": "https://archive.ics.uci.edu/dataset/278/seeds",
            "paper": "Sun et al. (2025), Research on Wheat Seed Classification Based on "
                     "Machine Learning Algorithms and Data Analysis Visualization",
            "preprocessing": "Min-Max 标准化 + 分层 60/40 划分 (random_state=42)",
        },
        "describe": describe(df),
        "correlation": correlation(df),
        "scatter": scatter_samples(df),
        "full_feature": classify(df),
        "experiments": feature_experiments(df),
    }

    OUT.parent.mkdir(parents=True, exist_ok=True)
    with open(OUT, "w", encoding="utf-8") as fh:
        json.dump(results, fh, ensure_ascii=False, indent=2)

    # 控制台摘要
    print("=== 数据概览 ===")
    print(df.groupby("variety").size())
    print("\n=== 全特征分类准确率(%) ===")
    for k, v in results["full_feature"]["scores"].items():
        print(f"  {k:15s}: {v['accuracy']:5.2f}%  (5折CV {v['cv_mean']:.2f}±{v['cv_std']:.2f}%)")
    print("\n=== 单特征 SVM 准确率(%) ===")
    for k, v in results["experiments"]["single"].items():
        print(f"  {k:12s}: {v['SVM']:5.2f}%")
    print(f"\n结果已写入: {OUT}")


if __name__ == "__main__":
    main()
