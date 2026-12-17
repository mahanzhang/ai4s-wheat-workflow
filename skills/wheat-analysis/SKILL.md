---
name: wheat-analysis
version: 1.0.0
description: >
  面向作物籽粒/种子表型数据的可复用 AI4S 分析工作流。当用户提供一份
  "形态特征 + 品种标签" 的表格数据（如 UCI Seeds/Wheat 数据集），并希望
  完成描述统计、相关性分析、 PCA 降维、品种分类建模与特征贡献评估，最终
  产出可交互的 HTML 可视化报告时，应使用本 SKILL。典型触发词：小麦籽粒
  分类、种子品种鉴别、形态特征统计、作物表型分析、复现小麦分类论文。
author: mahanzhang
license: CC BY 4.0
tags: [AI4S, agriculture, plant-protection, classification, visualization]
---

# Wheat Analysis SKILL — 作物籽粒表型分析与分类工作流

## 1. 任务目标 (Goal)

将一份"形态特征 + 类别标签"的作物籽粒表格数据，转化为一套**严谨、可复现、
可直接展示**的分析成果：

1. 对数据做校验与描述统计，刻画不同品种的形态差异；
2. 用相关性分析与 PCA 揭示特征间结构与主要变异方向；
3. 用多种机器学习模型完成品种分类，并评估特征组合的贡献；
4. 产出结构化 JSON 结果与一个**自包含、可交互**的 HTML 可视化报告。

本 SKILL 面向真实科研需求，默认对标并复现已发表论文的方法与结论，确保
分析服务于明确的科学问题（此处为"小麦品种的准确鉴别"）。

## 2. 输入数据规范 (Input Contract)

| 项目 | 要求 |
| --- | --- |
| 文件格式 | 纯文本，列之间以空白/制表符分隔（`.txt` / `.data`），或 `.csv` |
| 列结构 | 前 N 列为数值型形态特征，最后一列为类别标签 |
| 默认特征 | `area, perimeter, compactness, kernel_length, kernel_width, asymmetry, kernel_groove` |
| 默认标签 | `1=Kama, 2=Rosa, 3=Canadian`（可通过配置映射覆盖） |
| 样本量 | ≥ 30；本 SKILL 在 210 样本上验证 |
| 缺失值 | 不允许；若存在须在预处理阶段显式处理并记录 |
| 单位/量纲 | 特征量纲不一致，必须标准化（默认 Min-Max） |

输入路径：`data/seeds_dataset.txt`。若更换数据集，需同步更新 `FEATURES`
与 `CLASS_NAMES` 常量，并重新核对 `docs/analysis_results.json` 结构。

## 3. 分析与绘图步骤 (Workflow)

严格按顺序执行，每步都要留下可追溯的产物。

### Step 1 — 数据校验
- 读取表格，断言样本数、特征数；
- 检查缺失值与非法标签；
- 记录数据规模、类别分布到 `meta`。

### Step 2 — 描述统计
- 按类别分组，计算每个特征的**均值 ± 标准差**；
- 输出 `describe`，用于回答"哪些形态指标能区分品种"。

### Step 3 — 相关性分析
- 计算 Pearson 相关矩阵；
- 输出带中文标签的 `correlation`，供热力图使用；
- 标记 |r|>0.8 的强相关特征对（多重共线性提示）。

### Step 4 — PCA 降维
- Min-Max 标准化后做 PCA，取前 2 主成分；
- 输出样本投影坐标 `scatter.points` 与方差解释率 `scatter.pca_var`。

### Step 5 — 分类建模
- 预处理：**Min-Max 标准化** + **分层 60/40 划分**（`random_state=42`）；
- 模型：Random Forest / Gaussian Naive Bayes / SVM(RBF)；
- 指标：测试集准确率 + 5 折分层交叉验证均值±标准差；
- 输出混淆矩阵与逐类别 precision/recall/F1。

### Step 6 — 特征贡献实验
- 单特征分类：逐一评估 7 个特征的判别力；
- 组合实验：面积+沟槽、宽度+沟槽、周长+沟槽、紧密度+不对称；
- 用于验证论文结论："沟槽长度是关键判别特征，紧密度/不对称判别力弱"。

### Step 7 — 结果落盘
- 所有结果写入 `docs/analysis_results.json`（UTF-8，缩进 2）；
- 严禁硬编码数值，所有统计量必须由数据真实计算得出。

## 4. 质量检查标准 (Quality Gates)

执行完成后，逐条核对；任一不满足则视为失败，需回到对应步骤修复：

- [ ] 样本数、特征数、类别数与数据实际一致（210 / 7 / 3）；
- [ ] 无缺失值、无非法标签；
- [ ] 三模型准确率均在合理区间（60%–100%），交叉验证与测试集差距 < 15%；
- [ ] 混淆矩阵对角线之和 == 测试集样本数；
- [ ] 特征组合实验能复现"沟槽类组合优于紧密度/不对称"的趋势；
- [ ] JSON 可被 `json.load` 正常解析，中文字段无乱码；
- [ ] 网页所有数字均来自 JSON，与脚本控制台输出一致。

## 5. 输出格式 (Output Contract)

**结构化结果** `docs/analysis_results.json`，顶层字段：

```
meta          数据元信息、来源、论文、预处理说明
describe      按品种的描述统计（均值/标准差）
correlation   Pearson 相关矩阵（含中文标签）
scatter       PCA 投影点与方差解释率
full_feature  全特征三模型准确率、CV、混淆矩阵、分类报告
experiments   单特征与组合特征实验
```

**可视化报告** `index.html`：自包含单页，读取上述 JSON，包含
描述统计、相关性热力图、PCA 散点、模型对比、特征贡献等交互图表。

## 6. 调用记录 (Invocation Log)

> 本节由 AI 在真实调用本 SKILL 后填写，用于满足"过程与产物可追溯"。

- **调用时间**：2026-12-17
- **调用者**：mahanzhang
- **执行命令**：`python3.11 analysis/analyze.py`
- **输入**：`data/seeds_dataset.txt`（210×8）
- **产物**：`docs/analysis_results.json`、`index.html`
- **关键结果**：全特征 RF 86.90% / SVM 84.52% / NB 82.14%；
  周长+沟槽组合 RF 达 95.24%；PCA 前两主成分解释 91.8% 方差。
- **质检**：7 项 Quality Gates 全部通过（详见 docs/QUALITY_CHECK.md）。
