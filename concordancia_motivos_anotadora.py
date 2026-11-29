"""m4 (2ª rodada do parecer): concordância da anotadora independente (motivos_anotadora.xlsx, 30 dos 60 motivos)
com o autor (motivos_rotulador.xlsx) e com o classificador automático (motivos_rejeicao.jsonl).
Junta por motivos_anotadora_chave.csv (n -> n da planilha do autor) e motivos_chave.csv (n do autor -> juiz, modelo, id, k).
Saída: resultados/motivos_anotadora_concordancia.json. Roda com ~/.venvs/ragas/bin/python.
"""
import csv
import json

from openpyxl import load_workbook

import comparar_motivos as C


def rotulos(arq):
    out = {}
    for row in load_workbook(C.ANOT / arq)["Itens"].iter_rows(min_row=2, values_only=True):
        if row[0] is not None:
            c = str(row[4] or "").strip().lower()
            out[int(row[0])] = next((x for x in C.CLASSES if c.startswith(x[:5])), c)
    return out


def main():
    anot, autor = rotulos("motivos_anotadora.xlsx"), rotulos("motivos_rotulador.xlsx")
    mapa = {int(r["n"]): int(r["n_planilha_autor"]) for r in csv.DictReader((C.ANOT / "motivos_anotadora_chave.csv").open(encoding="utf-8"))}
    chave = {int(r["n"]): (r["juiz"], r["modelo"], r["id"], int(r["k"])) for r in csv.DictReader((C.ANOT / "motivos_chave.csv").open(encoding="utf-8"))}
    auto = {(x["juiz"], x["modelo"], x["id"], x["k"]): x["classe"] for x in map(json.loads, (C.RES / "motivos_rejeicao.jsonl").open(encoding="utf-8"))}
    ns = sorted(n for n in anot if anot[n] in C.CLASSES)
    a = [anot[n] for n in ns]; u = [autor[mapa[n]] for n in ns]; m = [auto[chave[mapa[n]]] for n in ns]
    bin_ = lambda xs: ["o" if x == "omissao" else "-" for x in xs]
    out = {"n": len(ns)}
    for nome, b in {"anotadora_x_autor": u, "anotadora_x_auto": m, "autor_x_auto_mesmos30": None}.items():
        x, y = (u, m) if b is None else (a, b)
        k, po = C.kappa(x, y, C.CLASSES); kb, pob = C.kappa(bin_(x), bin_(y), ["o", "-"])
        out[nome] = {"acordo": round(po, 3), "kappa": round(k, 3), "omissao_vs_resto": {"acordo": round(pob, 3), "kappa": round(kb, 3)}}
    out["dist_anotadora"] = {c: a.count(c) for c in C.CLASSES}
    out["dist_autor"] = {c: u.count(c) for c in C.CLASSES}
    out["dist_auto"] = {c: m.count(c) for c in C.CLASSES}
    out["discordancias_anotadora_autor"] = [[n, anot[n], autor[mapa[n]], auto[chave[mapa[n]]]] for n in ns if anot[n] != autor[mapa[n]]]
    (C.RES / "motivos_anotadora_concordancia.json").write_text(json.dumps(out, ensure_ascii=False, indent=2), encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
