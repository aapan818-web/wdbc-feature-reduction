"""补充分析。仅在原开发集重新分折，不改变主分析的候选模型、阈值或选择规则。"""
from __future__ import annotations

from collections import Counter
from itertools import combinations

import numpy as np
import pandas as pd
from sklearn.base import clone
from sklearn.model_selection import StratifiedKFold
from statsmodels.stats.proportion import proportion_confint

from .analysis import (FEATURES, create_models, evaluate, fit_checked,
                       positive_probability, save_table, selected_names)


def describe_rounds(values):
    """一次五折的汇总值是一个观测。各轮共享记录，不以折数当作独立样本量。"""
    v = np.asarray(values)
    return dict(zip(('min', 'q1', 'median', 'q3', 'max'), np.quantile(v, [0, .25, .5, .75, 1])))


def repeat_development(root, dev, cfg):
    ids = ('LR30', 'LR10', 'LR5')
    spec = cfg['sensitivity_analysis']
    X, y = dev[FEATURES], dev.target
    original = create_models(cfg)
    folds, rounds = [], []
    frequencies = {key: Counter() for key in ids[1:]}
    selections = {key: Counter() for key in ids[1:]}
    for rep in range(spec['rounds']):
        seed = spec['first_seed'] + rep
        cv = StratifiedKFold(cfg['cv_folds'], shuffle=True, random_state=seed)
        seen = np.zeros(len(dev), dtype=int)
        table = {key: np.full(len(y), np.nan) for key in ids}
        auc = {key: [] for key in ids}
        for j, (train, valid) in enumerate(cv.split(X, y), 1):
            seen[valid] += 1
            if set(train) & set(valid):
                raise ValueError('训练与验证记录重叠')
            for key in ids:
                model = fit_checked(clone(original[key]), X.iloc[train], y.iloc[train])
                scores = positive_probability(model, X.iloc[valid])
                table[key][valid] = scores
                metrics = evaluate(y.iloc[valid], scores, cfg['threshold'])
                auc[key].append(metrics['auc'])
                selected = selected_names(model, key)
                if key in frequencies:
                    frequencies[key].update(selected)
                    selections[key][tuple(selected)] += 1
                folds.append(dict(repeat=rep+1, seed=seed, fold=j, model=key,
                                  train_n=len(train), validation_n=len(valid),
                                  auc=metrics['auc'], fn=metrics['fn'], fp=metrics['fp'],
                                  features='|'.join(selected) if key != 'LR30' else 'all'))
        if not (seen == 1).all() or not all(np.isfinite(v).all() for v in table.values()):
            raise ValueError('每轮中每条开发记录须有且仅有一次折外预测')
        wrong = {k: (v >= cfg['threshold']) != y.to_numpy() for k, v in table.items()}
        row = {'repeat': rep+1, 'seed': seed}
        for key in ids:
            row[key+'_auc'] = float(np.mean(auc[key]))
            row[key+'_fn'] = int((wrong[key] & (y.to_numpy() == 1)).sum())
            row[key+'_fp'] = int((wrong[key] & (y.to_numpy() == 0)).sum())
            if key != 'LR30':
                row[key+'_minus_LR30'] = row[key+'_auc'] - row['LR30_auc']
                row[key+'_both_wrong'] = int((wrong[key] & wrong['LR30']).sum())
                row[key+'_disagree'] = int((wrong[key] ^ wrong['LR30']).sum())
        rounds.append(row)
    save_table(root, 'repeated_cv_folds.csv', folds)
    save_table(root, 'repeated_cv_rounds.csv', rounds)
    freq = [dict(model=k, feature=f, count=frequencies[k][f], fits=len(rounds)*cfg['cv_folds'])
            for k in frequencies for f in FEATURES]
    save_table(root, 'repeated_selection.csv', freq)
    results = {}
    frame = pd.DataFrame(rounds)
    for key in ids:
        results[key] = {m: describe_rounds(frame[key+'_'+m]) for m in ('auc','fn','fp')}
        if key != 'LR30':
            delta = frame[key+'_minus_LR30']
            results[key].update(delta=describe_rounds(delta), below_full=int((delta < 0).sum()),
                                both_wrong=describe_rounds(frame[key+'_both_wrong']),
                                disagree=describe_rounds(frame[key+'_disagree']),
                                counts={f: frequencies[key][f] for f in FEATURES},
                                distinct_sets=len(selections[key]))
    return dict(rounds=len(rounds), folds=cfg['cv_folds'], first_seed=spec['first_seed'],
                n=len(dev), models=results, design='exploratory repeated stratified CV on development only')


def compare_fixed_models(root, dev, predictions, summary):
    """同一测试记录配对。只输出原始行号，不将原始 ID 写入展示表。"""
    def wilson(successes, n):
        return list(proportion_confint(successes, n, alpha=.05, method='wilson'))

    y = predictions.true_label.to_numpy()
    counts = {}
    for key, model in summary['models'].items():
        p = predictions[key+'_probability'].to_numpy()
        positives, negatives = p[y == 1], p[y == 0]
        lower = int((positives[:, None] < negatives).sum())
        tied = int((positives[:, None] == negatives).sum())
        pairs = len(positives) * len(negatives)
        q = model['test']
        if not np.isclose(1 - (lower + .5*tied)/pairs, q['auc']):
            raise ValueError(f'{key} 的逐对排序与 AUC 不符')
        counts[key] = dict(pairs=pairs, inversions=lower, ties=tied,
                           sensitivity_ci=wilson(q['tp'], q['tp']+q['fn']),
                           specificity_ci=wilson(q['tn'], q['tn']+q['fp']))
    mixed = predictions.loc[predictions.LR30_prediction != predictions.LR5_prediction].sort_values('row_index')
    cases = [dict(record=int(r.row_index)+1, truth=int(r.true_label),
                  LR30=float(r.LR30_probability), LR5=float(r.LR5_probability))
             for r in mixed.itertuples()]
    save_table(root, 'discordant_cases.csv', cases)
    save_table(root, 'classification_intervals.csv',
               [dict(model=k, pairs=q['pairs'], inversions=q['inversions'], ties=q['ties'],
                     sensitivity_low=q['sensitivity_ci'][0], sensitivity_high=q['sensitivity_ci'][1],
                     specificity_low=q['specificity_ci'][0], specificity_high=q['specificity_ci'][1])
                for k,q in counts.items()])
    selected = summary['models']['LR5']['features']
    rho = dev[selected].corr(method='spearman')
    pairs = [dict(first=x, second=y, rho=rho.loc[x,y]) for x,y in combinations(selected, 2)]
    save_table(root, 'selected_correlations.csv', pairs)
    example = dev.mean_radius
    return dict(classification=counts, cases=cases, selected_correlations=pairs,
                scaling_example=dict(feature='mean_radius', mean=example.mean(), sd=example.std(ddof=0)))
