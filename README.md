# 乳腺肿块良恶性分类中的特征减量

从 30 个细胞核特征减少到 5 个，分类判断会发生什么变化？项目使用课程提供的 WDBC 数据，以恶性为正类，固定数据划分、逻辑回归参数和 0.5 分类阈值。模型只在训练折内学习标准化参数和特征名单。

[公开版报告](public_report/main.pdf) · [交互项目页](docs/project/index.html) · [分析 Notebook](notebooks/analysis.ipynb) · [数据与软件来源](DATA_AND_SOFTWARE.md)

## 主要结果

| 模型 | 开发集五折平均 AUC | 测试 AUC | 漏判恶性 | 误报良性 |
|---|---:|---:|---:|---:|
| LR30 | 0.9958 | 0.9960 | 3 | 1 |
| LR10 | 0.9851 | 0.9974 | 4 | 1 |
| LR5 | 0.9850 | 0.9957 | 3 | 1 |
| RF30 | 0.9870 | 0.9940 | 4 | 0 |
| 类别比例基线 | 0.5000 | 0.5000 | 42 | 0 |

测试集含 42 条恶性、72 条良性记录。LR5 和 LR30 在 3,024 个良恶性组合中分别排错 13 和 12 对。按固定阈值分类时，两者各错 4 条，错判对象完全不同。LR5 相对 LR30 的测试 AUC 差为 −0.0003，配对 bootstrap 95% 区间为 [−0.0103, 0.0093]。

## 补充分析

原开发集包含 455 条记录。在这些记录上另做 20 轮分层五折验证，每轮分别对 LR30、LR10 和 LR5 重拟合。相同轮次、相同折的三个模型使用相同的训练和验证记录。

| 模型 | 每轮五折平均 AUC 的中位数 | 每轮漏判数中位数 | 每轮漏判数范围 |
|---|---:|---:|---:|
| LR30 | 0.9935 | 9 | 7–13 |
| LR10 | 0.9849 | 14.5 | 12–18 |
| LR5 | 0.9848 | 16 | 14–17 |

LR5 每轮平均 AUC 均低于 LR30，每轮与 LR30 共同错判 5 至 9 条。这些轮次复用同一批记录，用于描述分折敏感性。最终选择沿用主分析五折平均 AUC 最高的 LR30。

## 在本地运行

使用 Python 3.12，在项目根目录依次执行以下命令。

~~~bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python run_analysis.py
python scripts/verify_results.py
~~~

Windows 激活命令为 `.venv\Scripts\activate`。分析从 `data/raw/` 读取本地数据，重建 `data/processed/` 和 `outputs/`。独立复核程序读取此次运行生成的模型、分区和预测文件，核对混淆计数、排序、区间与 300 次补充拟合。

- [主分析](src/analysis.py)负责数据读取、预处理、统计分析、拟合和成对抽样。
- [重复验证](src/stability.py)输出逐折、逐轮、入选频次和预测差异表。
- [逐轮结果](outputs/tables/repeated_cv_rounds.csv)中每行对应一轮五折验证。AUC 按折取算术平均，漏判与误报在该轮五个验证折中求和。
- [预测差异表](outputs/tables/discordant_cases.csv)的 record 从 1 开始，对应无表头原始 CSV 的行号。
- [验证说明](LEARNING_GUIDE.md)用具体数值解释报告中的三个关键比较。

## 重建报告和展示页

主分析完成后，使用下列命令生成公开版。编译需要 Tectonic 或支持 Fandol 的 XeLaTeX 环境。

~~~bash
python -m pip install -r requirements-report.txt
python scripts/build_report.py --public
tectonic public_report/main.tex
python scripts/package_reports.py --public-only
python scripts/build_site.py --project-only
~~~

[公开版源码包](public_report/overleaf_source.zip)可独立编译。使用 Overleaf 时选择 XeLaTeX，主文件选择 main.tex。项目页可在浏览器中直接打开，切换输入数量时使用已保存的计算结果。

课程提交版另从本地私人配置加载署名。报告模板为 `scripts/report_template.tex`，数字由生成器从分析结果读取。项目页的源码位于 `scripts/project/`。生成项目页不会对外发布。

## 辅助说明

使用 Codex 辅助编写和核查代码、整理图表、制作页面及修改报告。数据和统计诊断代码的出处见 [DATA_AND_SOFTWARE.md](DATA_AND_SOFTWARE.md)。
