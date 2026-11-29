"""Gera as Tabelas 2 e 3 do manuscrito (markdown) a partir de resultados/analise_emenda3.json e extras_parecer3.json.
Uso: ~/.venvs/ragas/bin/python tabelas_artigo.py saida.md
"""
import json, sys, math
sys.path.insert(0, '.')
import analise_emenda3 as E, analise_emenda2 as A
J = json.load(open('resultados/analise_emenda3.json'))['resposta_loc']
AUC = json.load(open('resultados/extras_parecer3.json'))['auc']
def fa(k): a = AUC.get(k); return f'{a[0]:.2f} [{a[1][0]:.2f}, {a[1][1]:.2f}]' if a else '—'
MOD = [('qwen3.5-9b','qwen3.5:9b'),('gemma4-12b','gemma4:12b'),('llama3.1-8b','llama3.1:8b'),('gpt-oss-20b','gpt-oss:20b')]
JZ = [('holistico','Holistic'),('holistico_normas','Holistic + norms'),('holistico_normas_k3','Holistic + norms (top-3)'),
      ('holistico_conformidade','Holistic, compliance only'),('holistico_sentencas','Holistic per sentence'),
      ('holistico_sentencas_normas','Holistic per sentence + norms'),
      ('holistico_conformidade_sentencas_normas','**Configured holistic** (compliance only + per sentence + norms)'),
      ('afirmacao','Claim-level'),('afirmacao_regras','**Claim-level + rules (verifier)**'),('afirmacao_sem_rag','Claim-level, no retrieval'),
      ('afirmacao_regras_oraculo','Verifier, oracle retrieval'),('afirmacao_regras_e2e','Verifier, end-to-end segmentation'),
      ('ragas','RAGAs faithfulness')]
def f(x): return '—' if x is None or (isinstance(x,float) and math.isnan(x)) else f'{x:.2f}'
def fi(v): return f'{f(v[0])} [{f(v[1][0])}, {f(v[1][1])}]'
cit = {}
for j,_ in JZ:
    for m,_ in MOD:
        try:
            D = E.carregar(j, m); T = E.tab(j, D); c = A.citacao(T); cit[(j,m)] = c['estrita'] if c and c.get('com_dispositivo') else None
        except Exception as e: cit[(j,m)] = None
t2 = ['| Model | Judge | FAR-critical | False alarm | AUC |','|---|---|---|---|---|']
t3 = ['| Model | Judge | Precision | Recall | F1 | Precision (300 answers) | Citation |','|---|---|---|---|---|---|---|']
for m, mn in MOD:
    first = True
    for j, jn in JZ:
        k = f'{j}|{m}'
        if k not in J: continue
        v = J[k]; r = v['resp']; lo = v['loc']
        t2.append(f"| {mn if first else ''} | {jn} | {fi(r['FAR_crit'])} | {fi(r['falso_alarme'])} | {fa(k)} |")
        p300 = v.get('precisao_300')
        c = cit.get((j,m))
        if j in ('holistico','holistico_normas','holistico_normas_k3','holistico_conformidade','ragas'): c = None
        if j == 'afirmacao_regras_oraculo': c = None
        t3.append(f"| {mn if first else ''} | {jn} | {fi(lo['precisao'])} | {fi(lo['recall'])} | {fi(lo['F1'])} | {f(p300)} | {f(c)} |")
        first = False
v = J['minicheck|qwen3.5-9b']; r = v['resp']; lo = v['loc']
t2.append(f"| bespoke-minicheck (7.7B) | MiniCheck | {fi(r['FAR_crit'])} | {fi(r['falso_alarme'])} | {fa('minicheck|qwen3.5-9b')} |")
t3.append(f"| bespoke-minicheck (7.7B) | MiniCheck | {fi(lo['precisao'])} | {fi(lo['recall'])} | {fi(lo['F1'])} | {f(v.get('precisao_300'))} | — |")
open(sys.argv[1],'w').write('\n'.join(t2)+'\n\n'+'\n'.join(t3)+'\n')
print({k:v for k,v in cit.items() if v is not None})
