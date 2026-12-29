#!/usr/bin/env python3
"""Generate the Chinese LaTeX report strictly from the saved analysis outputs.

This script formats existing results; it never trains models or replaces missing
results with illustrative numbers. Compile report/main.tex with XeLaTeX twice.
"""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
from pathlib import Path
import shutil

ROOT = Path(__file__).resolve().parents[1]
REPORT = ROOT / "report"
MODEL_KEYS = ["DUMMY", "LR30", "LR10", "LR5", "RF30"]
FEATURE_ZH = {
    "mean_radius": "平均半径", "mean_texture": "平均纹理",
    "mean_smoothness": "平均平滑度", "mean_perimeter": "平均周长",
    "mean_area": "平均面积", "mean_compactness": "平均紧致度",
    "mean_concavity": "平均凹度", "mean_concave_points": "平均凹点数",
    "mean_symmetry": "平均对称性", "mean_fractal_dimension": "平均分形维数",
}


def tex(value: object) -> str:
    mapping = {"\\": r"\textbackslash{}", "&": r"\&", "%": r"\%", "$": r"\$",
               "#": r"\#", "_": r"\_", "{": r"\{", "}": r"\}",
               "~": r"\textasciitilde{}", "^": r"\textasciicircum{}"}
    return "".join(mapping.get(c, c) for c in str(value))


def number(value, places=3) -> str:
    if value is None:
        return "未定义"
    v = float(value)
    return f"{v:.{places}f}" if math.isfinite(v) else "未定义"


def pvalue(value) -> str:
    if value is None:
        return "未计算"
    v = float(value)
    if v < 0.001:
        return "$<0.001$"
    return f"{v:.3f}"


def read_csv(path: Path) -> list[dict]:
    with path.open(encoding="utf-8-sig", newline="") as f:
        return list(csv.DictReader(f))


def compare_test_errors(path: Path, models: dict, test: dict) -> dict:
    """Describe paired errors from saved predictions, checking summary agreement."""
    rows = read_csv(path)
    if len(rows) != test["n"]:
        raise ValueError("Prediction row count differs from the reported test size")
    labels = [int(row["true_label"]) for row in rows]
    if set(labels) != {0, 1}:
        raise ValueError("Test labels must contain benign=0 and malignant=1")
    if labels.count(0) != test["benign"] or labels.count(1) != test["malignant"]:
        raise ValueError("Prediction label counts differ from the summary")
    predictions, errors = {}, {}
    for key in ("LR30", "LR5"):
        predictions[key] = [int(row[f"{key}_prediction"]) for row in rows]
        if not set(predictions[key]).issubset({0, 1}):
            raise ValueError(f"Nonbinary prediction in {key}")
        actual = {"tn": 0, "fp": 0, "fn": 0, "tp": 0}
        errors[key] = set()
        for index, (truth, pred) in enumerate(zip(labels, predictions[key])):
            actual[{(0, 0): "tn", (0, 1): "fp", (1, 0): "fn", (1, 1): "tp"}[(truth, pred)]] += 1
            if truth != pred:
                errors[key].add(index)
        if any(actual[k] != models[key]["test"][k] for k in actual):
            raise ValueError(f"Prediction confusion counts differ from summary for {key}")
    disagreements = sum(a != b for a, b in zip(predictions["LR30"], predictions["LR5"]))
    return {
        "models": ["LR30", "LR5"], "test_n": len(rows),
        "errors": {key: len(value) for key, value in errors.items()},
        "common_errors": len(errors["LR30"] & errors["LR5"]),
        "disagreements": disagreements,
        "disagreement_percent": 100 * disagreements / len(rows),
        "identical_fp_fn_counts": all(models["LR30"]["test"][k] == models["LR5"]["test"][k] for k in ("fp", "fn")),
        "interpretation": "exploratory description under the planned error analysis; no model reselection",
    }


def write_table(name: str, columns: str, header: list[str], rows: list[list[str]], note=""):
    if any(len(row) != len(header) for row in rows):
        raise ValueError(f"Table {name}: every row must have {len(header)} cells")
    out = [r"\par\begingroup\centering", r"\small", r"\setlength{\tabcolsep}{4pt}",
           r"\renewcommand{\arraystretch}{1.25}", r"\begin{tabular*}{\linewidth}{@{\extracolsep{\fill}}" + columns + "@{}}",
           r"\toprule", " & ".join(header) + r" \tabularnewline", r"\midrule"]
    out += [" & ".join(row) + r" \tabularnewline" for row in rows]
    out += [r"\bottomrule", r"\end{tabular*}\par", r"\endgroup"]
    if note:
        out.append(r"\noteText{" + note + "}")
    (REPORT / "tables" / name).write_text("\n".join(out) + "\n", encoding="utf-8")


def interval(lo, hi, places=3):
    return f"[{number(lo, places)}, {number(hi, places)}]"


def url_or_pending(value):
    if isinstance(value, str) and value.startswith(("https://", "http://")):
        return r"\url{" + value.replace("{", "%7B").replace("}", "%7D") + "}"
    return "待发布并核验公开访问地址"


def build(summary_file: Path, public: bool = False):
    global REPORT
    REPORT = ROOT / ("public_report" if public else "report")
    s = json.loads(summary_file.read_text(encoding="utf-8"))
    for k in ("source", "split", "statistics", "models", "comparisons", "default_model", "figures"):
        if k not in s:
            raise KeyError(f"Required summary key missing: {k}")
    models = s["models"]
    for k in MODEL_KEYS:
        if k not in models:
            raise KeyError(f"Required model missing: {k}")
    REPORT.mkdir(parents=True, exist_ok=True)
    (REPORT / "tables").mkdir(exist_ok=True)
    (REPORT / "figures").mkdir(exist_ok=True)
    profile_path = ROOT / "profile.json"
    profile = json.loads(profile_path.read_text(encoding="utf-8")) if profile_path.exists() else {}
    private = {}
    if public:
        # Deliberately do not inspect or read the private profile in public mode.
        if profile.get("public_report_approved") is not True:
            raise ValueError("Public report requires explicit approval in profile.json")
        author = profile.get("public_report_author", "").strip()
        if not author:
            raise ValueError("Public report author must be set in profile.json")
        student_id = institution = ""
    else:
        private_path = ROOT / "profile.private.json"
        private = json.loads(private_path.read_text(encoding="utf-8")) if private_path.exists() else {}
        author = private.get("name") or profile.get("name") or profile.get("author") or profile.get("name_zh") or "署名待确认"
        student_id = private.get("student_id", "待确认")
        institution = private.get("institution", "待确认")
    homepage = profile.get("homepage_url", "")
    project_url = profile.get("project_url", "")
    repository = profile.get("repository_url", "")
    blockers = []
    if author == "署名待确认":
        blockers.append("报告作者署名待用户确认")
    if not homepage:
        blockers.append("个人主页资料由作者后续提供，公开URL待填写并核验")
    if not project_url:
        blockers.append("项目页面公开URL待填写并核验")
    methods = s.get("methods", {})
    repeats = methods.get("bootstrap_repeats", 1000)
    d, t = s["split"]["development"], s["split"]["test"]
    predictions_file = ROOT / "outputs" / "predictions" / "test_predictions.csv"
    error_comparison = compare_test_errors(predictions_file, models, t)
    source, quality = s["source"], s.get("quality", {})
    label_counts = source.get("label_counts", {})
    n_b = label_counts.get("B", label_counts.get("benign", label_counts.get("0")))
    n_m = label_counts.get("M", label_counts.get("malignant", label_counts.get("1")))
    if n_b is None or n_m is None:
        n_b, n_m = d["benign"] + t["benign"], d["malignant"] + t["malignant"]

    extra = s["paired_analysis"]
    sensitivity = s["sensitivity_analysis"]
    repeat_models = sensitivity["models"]
    count = extra["classification"]
    fixed = models["LR30"]["test"]
    n = sensitivity["rounds"]
    # The prose describes these particular findings. Fail visibly on changed results.
    if not (error_comparison["common_errors"] == 0 and error_comparison["identical_fp_fn_counts"]
            and all(repeat_models[key]["below_full"] == n for key in ("LR5", "LR10"))
            and all(count[key]["ties"] == 0 for key in ("LR5","LR10","LR30"))
            and all(q["ci_low"] <= 0 <= q["ci_high"] for q in s["comparisons"])):
        raise ValueError("当前数据已改变核心结论，请先更新报告的解释。")
    if not (s['default_model']=='LR30' and t['n']==114 and d['n']==455
            and sensitivity['folds']==5 and n==20 and methods['threshold']==.5):
        raise ValueError('验证设置变化，请复核正文。')
    cases = {q['record']: q for q in extra['cases']}
    if len(cases) != error_comparison["disagreements"]:
        raise ValueError('预测不一致记录数不匹配')
    for row in read_csv(predictions_file):
        if row['LR30_prediction'] == row['LR5_prediction']:
            continue
        case=cases[int(row['row_index'])+1]
        if int(row['true_label'])!=case['truth'] or any(
                not math.isclose(float(row[key+'_probability']),case[key]) for key in ['LR5','LR30']):
            raise ValueError('配对记录分数或标签与汇总不匹配')
    def qr(v, digits=4):
        return f'{v["median"]:.{digits}f} [{v["q1"]:.{digits}f}, {v["q3"]:.{digits}f}]'
    def extent(v):
        return f'{v["min"]:g}--{v["max"]:g}'
    def perc(q, key, k):
        lo, hi = count[k][key+"_ci"]
        return f'{q[key]*100:.1f} ({lo*100:.1f}--{hi*100:.1f})'
    def med(v, prec):
        return f'{v["median"]:.{prec}f} [{v["q1"]:.{prec}f}, {v["q3"]:.{prec}f}]'
    write_table("sample.tex", "lrrrr", ["数据集","记录数","良性","恶性",r"恶性占比（\%）"],
        [[name,str(size),str(b),str(m),f'{100*m/size:.1f}'] for name,size,b,m in
         [("全部记录",source["rows"],n_b,n_m),("开发集",d['n'],d['benign'],d['malignant']),
          ("测试集",t['n'],t['benign'],t['malignant'])]])
    stats = s["statistics"]["features"]
    write_table("statistics.tex","lrr",["特征","良性组中位数 [Q1, Q3]","恶性组中位数 [Q1, Q3]"],
        [[FEATURE_ZH[q["feature"]],med(q["benign"],prec),med(q["malignant"],prec)]
         for q,prec in zip(stats,[2,2,4])])
    write_table("effects.tex","lrrr",["特征",r"$U_M$",r"校正后 $P$ 值",r"$r_{\rm rb}$ [95\% 区间]"],
        [[FEATURE_ZH[q['feature']],f"{q['u_malignant']:,.1f}",pvalue(q["p_holm"]),
          number(q['rank_biserial'])+' '+interval(q["rank_biserial_ci_low"],q["rank_biserial_ci_high"])] for q in stats])
    perf, classif, confusion = [], [], []
    for k in MODEL_KEYS:
        cv, q = models[k]['cv'], models[k]['test']
        perf.append([k,str(models[k]['k']),number(cv["mean_auc"],4)+r" $\pm$ "+number(cv["sd_auc"],4),
                     number(q['auc'],4),interval(q['auc_ci_low'],q['auc_ci_high'],4)])
        classif.append([k,str(q['fn']),str(q['fp']),perc(q,'sensitivity',k),perc(q,'specificity',k)])
        confusion.append([k]+[str(q[f]) for f in ('tn','fp','fn','tp')]+[number(q[f]) for f in ('precision','f1','accuracy')])
    write_table("performance.tex","lrrrr",["模型","特征数",r"五折 AUC（均值 $\pm$ SD）","测试 AUC",r"测试 AUC 95\% 区间"],perf,
        "SD 为五折间的样本标准差。测试区间按真实类别分层重采样估计。")
    write_table("classification.tex","lrrrr",["模型","漏判 FN","误报 FP",r"灵敏度（\%）",r"特异度（\%）"],classif,
        "灵敏度为恶性记录中判对的比例，特异度为良性记录中判对的比例。")
    write_table("confusion.tex","lrrrrrrr",["模型","TN","FP","FN","TP","精确率","F1","准确率"],confusion,
        "TN 与 TP 分别为正确识别的良性和恶性数。DUMMY 未预测任何恶性记录，故精确率无定义。")
    write_table("differences.tex","lrr",["比较","AUC 差值",r"配对 bootstrap 95\% 区间"],
        [[q['contrast'].replace('-',r' $-$ '),format(q['estimate'],"+.4f"),interval(q["ci_low"],q["ci_high"],4)] for q in s['comparisons']])
    write_table("repeat.tex","lrrr",["模型","平均 AUC [Q1, Q3]","漏判数 [Q1, Q3]","误报数 [Q1, Q3]"],
        [[k,qr(v['auc']),qr(v['fn'],2),qr(v['fp'],2)] for k,v in repeat_models.items()],
        "各项均列出 20 轮的中位数及第 1、第 3 四分位数。每轮 AUC 取五折均值，错误数为五折验证记录的合计。")
    macro_values = {
        "AuthorName":tex(author), "StudentID":tex(student_id), "Institution":tex(institution),
        "TotalN":source["rows"], "DevelopmentN":d["n"],"TestN":t["n"],"DevelopmentB":d["benign"],
        "DevelopmentM":d["malignant"],"TestB":t["benign"],"TestM":t["malignant"],"BootstrapN":f'{repeats:,}',
        "DefaultModel":tex(s["default_model"]),"HomepageURL":url_or_pending(homepage),
        "ProjectURL":url_or_pending(project_url),"RepositoryURL":url_or_pending(repository),
        "Rounds":n, "FitCount":n*sensitivity['folds'], "FirstSeed":sensitivity['first_seed'],
        "FiveMiss":f'{repeat_models["LR5"]["fn"]["median"]:g}',"FullMiss":f'{repeat_models["LR30"]["fn"]["median"]:g}',
        "RadiusMean":number(extra['scaling_example']['mean']),"RadiusSD":number(extra['scaling_example']['sd']),
        "RadiusWins":number(50*(stats[0]['rank_biserial']+1),1),
        "PairCount":f'{count["LR30"]["pairs"]:,}',"InvFull":count['LR30']['inversions'],"InvTen":count['LR10']['inversions'],
        "InvFive":count['LR5']['inversions'],"TruePos":fixed['tp'],"TrueNeg":fixed['tn'],
        "OneMiss":number(100/t['malignant'],2),"BothRight":t['n']-sum(error_comparison['errors'].values())+error_comparison['common_errors'],
        "BothWrong":error_comparison['common_errors'],"Discordant":error_comparison['disagreements'],
        "OtherErrors":error_comparison['errors']['LR5']-error_comparison['common_errors'],
        "DeltaMed":number(repeat_models['LR5']['delta']['median'],4),
        "FiveRange":extent(repeat_models['LR5']['fn']),"FullRange":extent(repeat_models['LR30']['fn']),
        "SharedRange":extent(repeat_models['LR5']['both_wrong']),"SharedMed":f'{repeat_models["LR5"]["both_wrong"]["median"]:g}',
        "PerimCount":repeat_models['LR5']['counts']['mean_perimeter'],"AreaCount":repeat_models['LR5']['counts']['worst_area'],
        "RhoHigh":number(next(x['rho'] for x in extra['selected_correlations'] if {x['first'],x['second']}=={'worst_radius','worst_perimeter'})),
        "AbsGap":number(abs(fixed['auc']-models['LR5']['test']['auc']),4),
        "LRFullAUC":number(fixed['auc'],4),"LRFiveAUC":number(models['LR5']['test']['auc'],4),
        "LRFullFN":fixed['fn'],"LRFullFP":fixed['fp'],
    }
    ranks = {r['feature']:r['rank'] for r in s['statistics']['development_f_scores']}
    macro_values.update(RadiusRank=ranks['mean_radius'],TextureRank=ranks['mean_texture'],
                        SmoothRank=ranks['mean_smoothness'])
    for word,record in [('Near',206),('Far',101)]:
        for k,suffix in [('LR30','Full'),('LR5','Five')]:
            macro_values[word+suffix]=number(cases[record][k])
    (REPORT/'results_macros.tex').write_text(''.join(
        "\\newcommand{\\"+k+"}{"+str(v)+"}\n" for k,v in macro_values.items()),encoding='utf-8')
    body = (ROOT/'scripts/report_template.tex').read_text(encoding='utf-8')
    body = body.replace('@@IDENTITY@@','' if public else r'\quad\textcolor{muted}{学号\enspace\StudentID\qquad\Institution}')
    for path in s['figures'].values():
        src=(ROOT/'outputs'/path).with_suffix('.pdf')
        shutil.copy2(src, REPORT/'figures'/src.name)
    if '@@' in body:
        raise ValueError('模板存在未填字段')
    (REPORT/"main.tex").write_text(body,encoding="utf-8")
    (REPORT/"references.bib").write_text(BIBLIOGRAPHY,encoding="utf-8")
    provenance={
      "document":"main.tex","source_summary":str(summary_file.relative_to(ROOT)),
      "source_summary_sha256":hashlib.sha256(summary_file.read_bytes()).hexdigest(),
      "source_predictions":str(predictions_file.relative_to(ROOT)),
      "source_predictions_sha256":hashlib.sha256(predictions_file.read_bytes()).hexdigest(),
      "raw_source_sha256":source.get("sha256"),
      "evidence":[
       {"id":"E001","type":"local_dataset","locator":"data/raw/wdbc.csv","supports":"record counts, original features and labels","verification":"machine checks in analysis; human review pending"},
       {"id":"E002","type":"generated_results","locator":"outputs/summary.json","supports":"aggregate analysis results and generated tables","verification":"generated from saved results; human review pending"},
       {"id":"E003","type":"prespecified_plan","locator":"../方案A_背景知识与执行方案.html","supports":"feature counts, models, splits, tests and interpretation boundaries"},
       {"id":"E004","type":"external_dataset_documentation","url":"https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic","doi":"10.24432/C5DW2B","supports":"dataset origin and feature meaning","verification":"opened by agent in task; accountable human verification pending"},
       {"id":"E005","type":"software_method_documentation","url":"https://scikit-learn.org/stable/common_pitfalls.html","supports":"training-only fitted preprocessing"},
       {"id":"E006","type":"saved_test_predictions","locator":str(predictions_file.relative_to(ROOT)),"sha256":hashlib.sha256(predictions_file.read_bytes()).hexdigest(),"supports":"paired LR30/LR5 disagreement and error overlap","verification":"row and label counts plus confusion matrices checked against summary; human review pending"},
      ],
      "numeric_bindings":{
       "tables/sample.tex":["source","split"],"tables/statistics.tex":["statistics.features"],
       "tables/performance.tex":["models.*.cv","models.*.test"],"tables/classification.tex":["models.*.test"],
       "tables/confusion.tex":["models.*.test"],"tables/differences.tex":["comparisons"],
       "tables/effects.tex":["statistics.features"],"tables/repeat.tex":["sensitivity_analysis.models"],
       "figures/paired_scores.pdf":["paired_analysis.cases"],"figures/retained_features.pdf":["paired_analysis.selected_correlations","sensitivity_analysis.models"],
       "main.tex:exploratory_error_comparison":["outputs/predictions/test_predictions.csv:true_label,LR30_prediction,LR5_prediction"],
       "results_macros.tex":["source","split","models","default_model","profile.json"] + ([] if public else ["profile.private.json"])},
      "derived_error_comparison":error_comparison,
      "visibility":"public" if public else "local_private",
      "contains_private_identity":bool(private),"public_author_name_approved":public,"submission_ready":False,"human_verifier":None,"pending":blockers+["作者人工核对报告与引用、确认署名及最终提交"]
    }
    (REPORT/"provenance.json").write_text(json.dumps(provenance,ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    (REPORT/"build_status.json").write_text(json.dumps({"generated":True,"visibility":provenance["visibility"],"author":author,"pending":blockers,"compilation":"not tested by generation script","source_summary_sha256":provenance["source_summary_sha256"]},ensure_ascii=False,indent=2)+"\n",encoding="utf-8")
    print(json.dumps({"report":str(REPORT/"main.tex"),"tables":len(list((REPORT/"tables").glob('*.tex'))),"figures":len(list((REPORT/"figures").iterdir())),"pending":blockers},ensure_ascii=False,indent=2))


BIBLIOGRAPHY = r'''@misc{uci,
  author = {Wolberg, William H. and Street, W. Nick and Mangasarian, Olvi L.},
  title = {Breast Cancer Wisconsin (Diagnostic)},
  year = {1995},
  doi = {10.24432/C5DW2B},
  url = {https://archive.ics.uci.edu/dataset/17/breast+cancer+wisconsin+diagnostic},
  note = {UCI Machine Learning Repository, DOI 10.24432/C5DW2B}
}
@misc{sklearnpitfalls,
  author = {{scikit-learn developers}},
  title = {Common pitfalls and recommended practices},
  year = {2026},
  url = {https://scikit-learn.org/stable/common_pitfalls.html},
  note = {Official documentation, accessed 2026-11-13}
}
@misc{selectkbest,
  author = {{scikit-learn developers}},
  title = {SelectKBest},
  year = {2026},
  url = {https://scikit-learn.org/stable/modules/generated/sklearn.feature_selection.SelectKBest.html},
  note = {Official documentation, accessed 2026-11-13}
}
@misc{mannwhitney,
  author = {{SciPy developers}},
  title = {scipy.stats.mannwhitneyu},
  year = {2026},
  url = {https://docs.scipy.org/doc/scipy/reference/generated/scipy.stats.mannwhitneyu.html},
  note = {Official documentation, accessed 2026-11-13}
}
@misc{agentskills,
  author = {Kassis, Timothy and Agarwal, Vinayak and He, Yuhuan and Patel, Darshil and Brueckner, Aubrey M.},
  title = {Scientific Agent Skills: A Library of Procedural Knowledge for Research Agents},
  year = {2026},
  doi = {10.48550/arXiv.2609.00065},
  url = {https://arxiv.org/abs/2609.00065},
  note = {arXiv preprint; current record checked 2026-11-13}
}
'''


if __name__ == "__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--summary",type=Path,default=ROOT/"outputs"/"summary.json")
    parser.add_argument("--public",action="store_true",help="Build the approved author-name-only version without reading the private profile")
    args=parser.parse_args()
    build(args.summary,public=args.public)
