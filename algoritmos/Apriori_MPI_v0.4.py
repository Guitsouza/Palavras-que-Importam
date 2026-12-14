from collections import Counter
from itertools import combinations
from pathlib import Path
from mpi4py import MPI
import numpy
import time

ARQUIVO_ENTRADA = Path("texto/receitas_geradas.txt")
ARQUIVO_SAIDA = Path("texto/conjuntos_frequentes.txt")
MIN_SUP = 2

comm = MPI.COMM_WORLD
rank = comm.Get_rank()
size = comm.Get_size()


def ler_transacoes(caminho):
    transacoes = []

    with open(caminho, "r", encoding="utf-8-sig") as arquivo:
        for linha in arquivo:
            linha = linha.strip()

            if not linha:
                continue

            if ":" in linha:
                linha = linha.split(":", 1)[1]

            itens = {
                item.strip().lower()
                for item in linha.split(",")
                if item.strip()
            }

            transacoes.append(itens)

    return transacoes


def gerar_candidatos(frequentes):
    anteriores = sorted(frequentes)

    if not anteriores:
        return []

    k = len(anteriores[0])
    conjunto_anterior = set(anteriores)
    candidatos = set()

    for i in range(len(anteriores)):
        for j in range(i + 1, len(anteriores)):
            a = anteriores[i]
            b = anteriores[j]

            if a[:-1] != b[:-1]:
                continue

            candidato = tuple(sorted(set(a) | set(b)))

            if len(candidato) != k + 1:
                continue

            subconjuntos = combinations(candidato, k)

            if all(
                tuple(subconjunto) in conjunto_anterior
                for subconjunto in subconjuntos
            ):
                candidatos.add(candidato)

    return sorted(candidatos)


def contar_suporte_local(transacoes, candidatos):
    contagens = np.zeros(len(candidatos), dtype=np.int64)

    candidatos_convertidos = [
        (candidato, frozenset(candidato))
        for candidato in candidatos
    ]

    for transacao in transacoes:
        for indice, (candidato, itens) in enumerate(
            candidatos_convertidos
        ):
            if itens.issubset(transacao):
                contagens[indice] += 1

    return {
        candidato: int(contagens[indice])
        for indice, (candidato, _) in enumerate(
            candidatos_convertidos
        )
    }


def executar_apriori():
    inicio = time.perf_counter()

    if rank == 0:
        transacoes = ler_transacoes(ARQUIVO_ENTRADA)

        partes = [[] for _ in range(size)]

        for indice, transacao in enumerate(transacoes):
            partes[indice % size].append(transacao)

        print(f"Transações: {len(transacoes)}")
        print(f"Processos MPI: {size}")
    else:
        transacoes = None
        partes = None

    transacoes_locais = comm.scatter(partes, root=0)

    if rank == 0:
        todos_os_itens = sorted({
            item
            for transacao in transacoes
            for item in transacao
        })

        candidatos = [(item,) for item in todos_os_itens]
    else:
        candidatos = None

    candidatos = comm.bcast(candidatos, root=0)

    todos_frequentes = {}

    while candidatos:
        contagens_locais = contar_suporte_local(
            transacoes_locais, candidatos
        )

        if rank == 0:
            contagens_globais = np.zeros(
                len(candidatos), dtype=np.int64
            )
        else:
            contagens_globais = None

        comm.Reduce(contagens_locais, contagens_globais, op=MPI.SUM, root=0)

        if rank == 0:
            frequentes = {
                candidato: int(suporte)
                for candidato, suporte in zip(candidatos, contagens_globais)
                if suporte >= MIN_SUP
            }

            todos_frequentes.update(frequentes)

            print(
                f"Tamanho {len(candidatos[0])}: "
                f"{len(frequentes)} conjuntos frequentes"
            )

            candidatos = gerar_candidatos(
                list(frequentes.keys())
            )
        else:
            candidatos = None

        candidatos = comm.bcast(candidatos, root=0)

    if rank == 0:
        ARQUIVO_SAIDA.parent.mkdir(
            parents=True, exist_ok=True
        )

        with open(
            ARQUIVO_SAIDA, "w", encoding="utf-8"
        ) as arquivo:
            ordenados = sorted(
                todos_frequentes.items(),
                key=lambda par: (len(par[0]), par[0])
            )

            for conjunto, suporte in ordenados:
                itens = ", ".join(conjunto)
                arquivo.write(
                    f"{itens}: {suporte}\n"
                )

        duracao = time.perf_counter() - inicio

        print(f"Conjuntos frequentes: {len(todos_frequentes)}")
        print(f"Resultado salvo em: {ARQUIVO_SAIDA}")
        print(f"Tempo total: {duracao:.4f} segundos")


if __name__ == "__main__":
    executar_apriori()
