(() => {
  'use strict';
  const data = window.PROJECT_RESULTS;
  if (!data || !data.models) return;
  const models = ['LR5', 'LR10', 'LR30'];
  const setText = (id, text) => { document.getElementById(id).textContent = text; };
  const buttons = [...document.querySelectorAll('button[data-model]')];
  const fmt = (v,n=4) => Number(v).toFixed(n);
  const percent = v => fmt(100 * v,1) + '%';
  function show(id) {
    if (!models.includes(id)) return;
    const {test:t,cv,features} = data.models[id];
    const split = data.split.test;
    buttons.forEach(b => b.setAttribute('aria-pressed', String(b.dataset.model === id)));
    document.querySelectorAll('[data-model-row]').forEach(r => r.classList.toggle('model-current',r.dataset.modelRow===id));
    setText('model-status', id + '　开发集五折 AUC ' + fmt(cv.mean_auc) + ' ± ' + fmt(cv.sd_auc));
    setText('metric-auc',fmt(t.auc));
    setText('metric-auc-ci','95% CI ['+fmt(t.auc_ci_low)+', '+fmt(t.auc_ci_high)+']');
    setText('metric-sensitivity',percent(t.sensitivity));
    setText('metric-specificity',percent(t.specificity));
    setText('sensitivity-n', '识别恶性 '+t.tp+' / '+split.malignant);
    setText('specificity-n','识别良性 '+t.tn+' / '+split.benign);
    setText('metric-errors',t.fn+' / '+t.fp);
    setText('reading','在 '+split.n+' 条记录中判对 '+(t.tp+t.tn)+' 条，准确率为 '+percent(t.accuracy)+'。');
    for (const key of ['tn','fp','fn','tp']) setText('cm-'+key,t[key]);
    const list=document.getElementById('feature-list');
    list.replaceChildren(...features.map(f => {
      const el=document.createElement('span');
      el.className='feature-token';
      el.title=f;
      el.textContent=data.feature_labels[f];
      return el;
    }));
  }
  buttons.forEach(b => b.addEventListener('click',()=>show(b.dataset.model)));
  show(data.default_model);
})();
