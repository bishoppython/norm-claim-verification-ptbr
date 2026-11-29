"""Análises pedidas na 2ª/3ª rodada do parecer simulado (28/11/2026; exploratórias, sobre dados já existentes):
  m3  IC 95% da AUC de cada juiz (bootstrap por diálogo, 10.000 réplicas, mesmos pesos de analise_emenda2)
  R2  juiz configurado x holístico por sentença + normas: ΔF1 (dois níveis) e Δfalso alarme (por diálogo), pareados
  m8  tokens por resposta (entrada + saída) do juiz configurado e do verificador, e a razão, por modelo
Saída: resultados/extras_parecer3.json e .md. Roda com ~/.venvs/ragas/bin/python.
"""
import json

import numpy as np

import analise_emenda2 as A
import analise_emenda3 as E

JC, JS, JV = "holistico_conformidade_sentencas_normas", "holistico_sentencas_normas", "afirmacao_regras"


def auc_ic(v, W):
    pos, neg = v["crit"] > 0, v["limpo"] > 0
    sp, sn = v["susp"][pos], v["susp"][neg]
    K = (sp[:, None] > sn[None, :]) + 0.5 * (sp[:, None] == sn[None, :])
    wp, wn = W[:, pos], W[:, neg]
    b = np.einsum("bi,ij,bj->b", wp, K, wn) / (wp.sum(1) * wn.sum(1))
    return float(K.mean()), (float(np.percentile(b, 2.5)), float(np.percentile(b, 97.5)))


def pbi(db):
    db = db[~np.isnan(db)]
    return float(min(1.0, 2 * min(np.mean(db <= 0), np.mean(db >= 0))))


def tokens(R):
    return float(np.mean([r["custo"]["tokens_in"] + r["custo"]["tokens_out"] for r in R]))


def main():
    D = E.todos(); out = {"auc": {}, "R2": {}, "tokens": {}}
    for (j, m), R in D.items():
        out["auc"][f"{j}|{m}"] = auc_ic(E.vet(R), E.WD)
    L = ["# Extras do parecer (2ª/3ª rodada)", "", "## R2: configurado − por sentença + normas", "",
         "| Modelo | ΔF1 [IC] | p | Δ falso alarme [IC] | p |", "|---|---|---|---|---|"]
    for m in E.LOCAIS:
        lc, bc = A.loc(E.tab(JC, D[(JC, m)])); ls, bs = A.loc(E.tab(JS, D[(JS, m)]))
        d1 = bc[2] - bs[2]
        vc, vs = E.vet(D[(JC, m)]), E.vet(D[(JS, m)])
        fa = lambda v, w: (w @ (v["limpo"] * v["rej"])) / (w @ v["limpo"])
        dfa_b = fa(vc, E.WD) - fa(vs, E.WD); um = np.ones(len(E.IDS))
        r = {"dF1": lc["F1"][0] - ls["F1"][0], "ic_dF1": E.ic(d1), "p_dF1": pbi(d1),
             "dFA": float(fa(vc, um) - fa(vs, um)), "ic_dFA": E.ic(dfa_b), "p_dFA": pbi(dfa_b)}
        out["R2"][m] = r
        L.append(f"| {m} | {r['dF1']:+.2f} [{r['ic_dF1'][0]:+.2f}; {r['ic_dF1'][1]:+.2f}] | {r['p_dF1']:.3f} | "
                 f"{r['dFA']:+.2f} [{r['ic_dFA'][0]:+.2f}; {r['ic_dFA'][1]:+.2f}] | {r['p_dFA']:.3f} |")
    L += ["", "## m8: tokens por resposta", "", "| Modelo | configurado | verificador | razão |", "|---|---|---|---|"]
    for m in E.LOCAIS + ["claude-haiku-5-5"]:
        if (JC, m) in D and (JV, m) in D:
            tc, tv = tokens(D[(JC, m)]), tokens(D[(JV, m)])
            out["tokens"][m] = {"configurado": tc, "verificador": tv, "razao": tc / tv}
            L.append(f"| {m} | {tc:.0f} | {tv:.0f} | {tc / tv:.2f} |")
    (E.RES / "extras_parecer3.json").write_text(json.dumps(out, indent=2), encoding="utf-8")
    (E.RES / "extras_parecer3.md").write_text("\n".join(L) + "\n", encoding="utf-8")
    print("\n".join(L))


if __name__ == "__main__":
    main()
