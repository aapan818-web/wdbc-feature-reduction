"""与研究问题直接对应的图。中英文标签使用相同的数据和坐标。"""
import numpy as np
import pandas as pd
import matplotlib.pyplot as plt
from matplotlib import font_manager
from matplotlib.lines import Line2D



def comparison_figures(root, summary, export, colors):
    installed = {f.name for f in font_manager.fontManager.ttflist}
    family = next((name for name in ['Arial Unicode MS', 'Noto Sans CJK SC', 'Microsoft YaHei',
                                     'PingFang SC', 'WenQuanYi Zen Hei', 'SimHei'] if name in installed), None)
    def label(zh, en):
        return zh if family else en
    style = {'font.family': family or 'DejaVu Sans', 'font.size': 10, 'axes.unicode_minus': False,
             'axes.titlesize': 11, 'axes.labelsize': 10, 'axes.titlepad': 9,
             'xtick.labelsize': 9, 'ytick.labelsize': 9, 'axes.axisbelow': True,
             'axes.spines.left': False, 'axes.spines.bottom': False,
             'axes.spines.top': False, 'axes.spines.right': False,
             'xtick.major.size': 0, 'ytick.major.size': 0}
    with plt.rc_context(style):
        # 每个点均表示一轮五折的均值差。保留配对，展示全部轮次。
        rounds = pd.read_csv(root/'outputs/tables/repeated_cv_rounds.csv')
        fig, axes = plt.subplots(1, 2, figsize=(7.5, 3.15), layout='constrained',
                                 gridspec_kw={'width_ratios':[1.27,1]})
        ax = axes[0]
        for key, mark in [('LR5','o'),('LR10','^')]:
            ax.scatter(rounds['repeat'] + (-.14 if key=='LR5' else .14), rounds[key+'_minus_LR30'], color=colors[key],
                       s=28, marker=mark, edgecolor='white', linewidth=.4, label=key, zorder=4)
        ax.axhline(0, color='#455B62', lw=1)
        ax.set(xticks=[1,5,10,15,20], xlabel=label('重复轮次','Round'),
               title=label('A   每轮平均 AUC 与 LR30 的差','A   Mean AUC minus LR30'))
        ax.set_ylim(min(rounds.LR5_minus_LR30.min(), rounds.LR10_minus_LR30.min(), 0)-.0015,
                    max(0,rounds.LR5_minus_LR30.max(),rounds.LR10_minus_LR30.max())+.0009)
        ax.grid(axis='y',color='#DFE6E8')
        ax.legend(loc='upper center', bbox_to_anchor=(.5,.92), ncol=2, frameon=False, handletextpad=.2)
        ax = axes[1]
        for i,(k,m) in enumerate([('LR30','s'),('LR10','^'),('LR5','o')]):
            a=rounds[k+'_fn'].values
            for value,count in zip(*np.unique(a,return_counts=True)):
                ax.scatter(i+(np.arange(count)-(count-1)/2)*.075, np.full(count,value),
                           color=colors[k], s=17, marker=m, edgecolors='white', linewidths=.35)
            med=np.median(a)
            ax.hlines(med, i-.38,i+.38, color='#1F3544', lw=1.3)
            ax.text(i,max(a)+.9,f'{med:g}',ha='center',va='bottom',size=10,color=colors[k],weight='normal')
        ax.set(xticks=range(3),xticklabels=['LR30','LR10','LR5'],xlim=(-.55,2.55),
               ylim=(0,rounds[['LR5_fn','LR10_fn','LR30_fn']].to_numpy().max()+3.2),
               xlabel=label('横线与数字为中位数','Line and number: median'),
               title=label('B   每轮折外漏判数（恶性 170 条）','B   Misses per round (170 malignant)'))
        ax.set_yticks(range(0,21,4))
        ax.grid(axis='y',color='#DFE6E8')
        export(fig,'repeated_cv','Development-only sensitivity analysis',
               'A: per-round paired five-fold mean AUC differences. B: out-of-fold false negatives, one point per round; horizontal bars are medians.',
               'tables/repeated_cv_rounds.csv','Repeated partitions of the same records, not independent confidence intervals.',
               ['Each development record is in one validation fold per round. Paired points offset by 0.14 round for legibility. Equal counts stacked horizontally.'])

        cases = sorted(summary['paired_analysis']['cases'], key=lambda r:(-r['truth'],r['record']))
        fig, ax = plt.subplots(figsize=(7.45,3.32), layout='constrained')
        ax.axvspan(0,.5,color='#F2F6F8')
        ax.axvspan(.5,1,color='#F2F8F4')
        ax.axvline(.5, color='#49575C', lw=1, ls='--')
        labels=[]
        for i,row in enumerate(cases):
            labels.append(f"{row['record']:>3}    "+(label('恶性','M') if row['truth'] else label('良性','B')))
            a,b=row['LR30'],row['LR5']
            ax.plot([a,b],[i,i],color='#768E98',lw=1.25)
            for key,marker in [('LR30','s'),('LR5','o')]:
                v=row[key]
                ax.scatter([v],[i],s=44,color=colors[key],marker=marker,zorder=3)
                ax.annotate(f'{v:.3f}',(v,i),xytext=(-8 if v<.5 else 8,0),
                            textcoords='offset points',ha='right' if v<.5 else 'left',va='center',
                            fontsize=9,color=colors[key])
        ax.set(yticks=range(len(cases)),yticklabels=labels,ylim=(len(cases)-.45,-.55),
               xlim=(-.07,1.07),xticks=[0,.25,.5,.75,1],
               xlabel=label('恶性预测分数（虚线为分类阈值 0.5）','Malignancy score (cutoff 0.5)'))
        ax.legend(handles=[Line2D([],[],marker=m,color=colors[k],linestyle='None',label=k)
                           for k,m in [('LR30','s'),('LR5','o')]],frameon=False,ncol=2,
                  loc='lower center',bbox_to_anchor=(.5,1),handletextpad=.25,borderaxespad=0)
        export(fig,'paired_scores','Scores for discordant test records',
               'Each row connects LR30 (square) to LR5 (circle) for the same observation. Labels show original one-based row and diagnosis.',
               'tables/discordant_cases.csv', transformations=['All discordant rows; grouped by recorded diagnosis; raw scores.'])

        # 五个保留特征的相关矩阵和两套分折的入选频次使用相同的行顺序。
        features=['worst_radius','worst_perimeter','mean_perimeter','mean_concave_points','worst_concave_points']
        names=['半径 · 高值','周长 · 高值','周长 · 均值','凹点数 · 均值','凹点数 · 高值']
        names=[label(n,f.replace('_',' ')) for n,f in zip(names,features)]
        corr=pd.read_csv(root/'outputs/tables/spearman_correlations.csv',index_col=0).loc[features,features]
        fig, axes=plt.subplots(1,2,figsize=(7.55,3.25),layout='constrained',gridspec_kw={'width_ratios':[1.18,1]})
        ax=axes[0]
        ax.set_title(label('A   5 个入选特征的秩相关','A   Spearman correlations'))
        ax.imshow(corr, vmin=-1,vmax=1,cmap='RdBu_r',aspect='auto',interpolation='nearest')
        for (i,j),v in np.ndenumerate(corr.to_numpy()):
            ax.text(j,i,f'{v:.3f}' if i!=j else '1',ha='center',va='center',color='white',size=8.5)
        ax.set(xticks=range(5),xticklabels=['1','2','3','4','5'],
               yticks=range(5),yticklabels=[f'{i+1}  {n}' for i,n in enumerate(names)])
        ax.xaxis.tick_top()
        ax=axes[1]
        info=summary['sensitivity_analysis']
        counts=info['models']['LR5']['counts']
        selected=features+['worst_area']
        y=np.arange(len(selected))
        vals=[counts[f] for f in selected]
        ax.barh(y,vals,color=['#00689D' if v==100 else '#007A58' for v in vals],height=.47)
        for i,v in enumerate(vals):
            ax.text(v+2,i,str(v),ha='left',va='center',size=9)
        ax.set(yticks=y,yticklabels=[str(i+1) for i in range(5)]+[label('面积 · 高值','Area (high)')],
               xlim=(0,120),xticks=[0,50,100],ylim=(5.6,-.6),title=label('B   LR5 入选次数（100 次拟合）','B   Selection counts (100 fits)'))
        ax.grid(axis='x',color='#E4EBEE')
        ax.xaxis.tick_top()
        export(fig,'retained_features','Correlation and selection of retained features',
               'A: Spearman matrix for the five predictors in the final LR5. B: selection counts in 100 development fits, also showing the alternative area feature.',
               'tables/spearman_correlations.csv + tables/repeated_selection.csv',
               transformations=['Matrix scale -1 to 1; numbered variables shared between panels; any selected feature included.'])
