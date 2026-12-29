# 运行分析 Notebook

选择已安装项目 requirements.txt 的 Python 3.12 内核，在项目根目录或 notebooks 目录打开 analysis.ipynb，按顺序运行全部单元格。Notebook 从原始 CSV 重建分区并重新拟合五个模型，读取保存的 bootstrap 结果和补充验证明细进行复核。

| 单元 | 操作 |
|---|---|
| 1–2 | 核对无表头 CSV、标签和分层划分 |
| 3 | 计算 Mann–Whitney U、Holm 校正与单变量 F 值排名 |
| 4–5 | 重新拟合五折模型和最终模型，检查训练折的标准化参数 |
| 6–7 | 从良恶性记录对重算 AUC，比较错误对象和配对区间 |
| 8–10 | 汇总逐轮结果，检查入选频次和相关性，显示三幅图 |

完整重跑 1,000 次配对 bootstrap 和 300 次补充拟合，可在项目根目录执行 `python run_analysis.py`。随后执行 `python scripts/verify_results.py`。
