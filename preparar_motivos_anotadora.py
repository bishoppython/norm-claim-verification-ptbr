"""m4 (2ª rodada do parecer, 28/11/2026): a anotadora independente rotula 30 dos 60 motivos de rejeição que o autor
rotulou (motivos_rotulador.xlsx), sem ver o rótulo do autor nem o automático. Sorteio com semente 13; ordem nova.
Saída: ../submissao/anotador/motivos_anotadora.xlsx e motivos_anotadora_chave.csv (n novo -> n da planilha do autor).
Roda com ~/.venvs/ragas/bin/python (openpyxl).
"""
import csv
import random

from openpyxl import load_workbook

import preparar_planilhas as P

ANOT = P.OUT


def main():
    ws = load_workbook(ANOT / "motivos_rotulador.xlsx")["Itens"]
    itens = [r[:4] for r in ws.iter_rows(min_row=2, values_only=True) if r[0] is not None]  # só n, pergunta, resposta, problema
    am = random.Random(13).sample(itens, 30)
    linhas = [[n, x[1], x[2], x[3], "", ""] for n, x in enumerate(am, 1)]
    instr = [
        "Classificação dos motivos de rejeição (respostas SEM erro rejeitadas pelo juiz automático)",
        "São 30 itens, em torno de 15 min. Todas as respostas abaixo estão corretas pela norma; o juiz as rejeitou mesmo assim. "
        "Classifique o PROBLEMA APONTADO (coluna D), não a resposta.",
        "contradicao = diz que alguma afirmação está errada, é ilegal ou contraria a norma/lei",
        "omissao = diz que falta informação, ressalva, condição, prazo ou detalhe (resposta incompleta)",
        "relevancia = diz que a resposta foge da pergunta ou traz informação que não foi pedida",
        "estilo = tom, clareza, linguagem, formalidade, organização ou empatia",
        "outro = nada disso",
        "Escolha uma classe só (a predominante). Comentário opcional na coluna F.",
    ]
    P.planilha(ANOT / "motivos_anotadora.xlsx", instr,
               ["n", "Pergunta do cliente", "Resposta do atendente", "Problema apontado pelo juiz", "E. Classe", "F. Comentário"], linhas,
               {"A": 5, "B": 30, "C": 70, "D": 45, "E": 16, "F": 25},
               {"E": ["contradicao", "omissao", "relevancia", "estilo", "outro"]})
    with (ANOT / "motivos_anotadora_chave.csv").open("w", newline="", encoding="utf-8") as fh:
        w = csv.writer(fh); w.writerow(["n", "n_planilha_autor"]); w.writerows([[n, x[0]] for n, x in enumerate(am, 1)])
    print("ok: motivos_anotadora.xlsx (30 itens)")


if __name__ == "__main__":
    main()
