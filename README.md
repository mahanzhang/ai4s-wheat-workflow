# AI4S 工作流与数据分析项目 · 小麦籽粒品种形态统计与智能分类复现

> 面向真实科研需求的可复用 AI4S 项目：自建 `wheat-analysis` SKILL 驱动完整分析流程，
> 基于 UCI Seeds 数据集复现已发表论文 Sun et al. (2025) 的核心结论，并以交互式网页发布到 GitHub Pages。

## 📌 项目概览

| 项目 | 内容 |
| --- | --- |
| 科研需求 | 小麦品种的准确鉴别（粮食供应链质量评价 / 种子检验） |
| 数据集 | [UCI Seeds Dataset](https://archive.ics.uci.edu/dataset/278/seeds)，210 样本 × 7 形态特征 × 3 品种 |
| 对标论文 | Sun K., Bai W., Feng J., Yang Z., Li Y. (2025). *Research on Wheat Seed Classification Based on Machine Learning Algorithms and Data Analysis Visualization* |
| 自建 SKILL | [`skills/wheat-analysis/SKILL.md`](skills/wheat-analysis/SKILL.md) |
| 在线报告 | <https://mahanzhang.github.io/ai4s-wheat-workflow/> |

## 🗂 目录结构

```
ai4s-wheat-workflow/
├── index.html                      # GitHub Pages 可视化报告（自包含）
├── README.md                       # 项目说明
├── skills/
│   └── wheat-analysis/
│       └── SKILL.md                # 自建可复用 SKILL（工作流核心）
├── data/
│   └── seeds_dataset.txt           # 分析数据（UCI Seeds，CC BY 4.0）
├── analysis/
│   ├── analyze.py                  # SKILL 驱动的分析脚本（产出真实结果）
│   ├── build_site.py               # 结果内联到网页的构建脚本
│   └── template.html               # 网页模板
└── docs/
    ├── analysis_results.json       # 结构化分析结果（网页唯一数据源）
    ├── QUALITY_CHECK.md            # 质量检查记录
    └── PROJECT_NOTE.md             # 提交用的项目说明（20–2000字）
```

## ⚙️ 如何复现

```bash
# 1. 安装依赖
pip install numpy pandas scikit-learn scipy

# 2. 调用自建 SKILL：执行分析脚本，生成 analysis_results.json
python3.11 analysis/analyze.py

# 3. 构建可视化网页
python3.11 analysis/build_site.py

# 4. 本地预览
python3.11 -m http.server 8000
# 浏览器打开 http://localhost:8000/
```

## 🔬 核心结果（真实计算）

- **全特征分类**：随机森林测试集 **86.90%**（CV 91.43%）、SVM 测试集 84.52%（CV **92.38%**）、朴素贝叶斯 82.14%。
- **特征贡献**：周长+沟槽组合随机森林达 **95.24%**；紧密度+不对称组合仅 55.95%–67.86%。
- **PCA**：前两主成分解释 **91.8%** 方差，三品种呈可分簇结构。
- **结论**：成功复现论文核心定性结论——粒沟长度是关键判别特征，紧密度/不对称判别力弱。

## ✅ 工作流四维对齐

| 评价维度 | 对应产物 |
| --- | --- |
| 工作流建立 | `skills/wheat-analysis/SKILL.md`：目标/输入契约/7步流程/质检标准/输出契约 |
| 工作流调用 | `analysis/analyze.py` + SKILL 内「调用记录」+ `docs/QUALITY_CHECK.md`，过程可追溯 |
| 分析与可视化 | 严谨预处理、三模型+交叉验证、6 类交互图表，复现论文结论 |
| Pages 展示 | 自包含交互单页，结构完整、响应式、可直接在线访问 |

## 📄 许可与致谢

数据来自 UCI Machine Learning Repository（CC BY 4.0）。本项目仅用于课程作业，所有分析结果由数据真实计算得出。
