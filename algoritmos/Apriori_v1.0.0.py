from collections import defaultdict
from itertools import combinations
import time

start = time.perf_counter()

with open("texto/receita.txt", "r", encoding="utf-8-sig") as f:

    itemset = []

    for linha in f:
        linha = linha.strip()

        if not linha:
            continue

        if ":" in linha:
            _, ingredientes = linha.split(":", 1)
        else:
            ingredientes = linha

        ingredientes = [
            ing.strip().lower()
            for ing in ingredientes.split(",")
            if ing.strip()
        ]

        itemset.append(set(ingredientes))

min_sup = 2


def apriori_clausulasunitarias(itemset, min_sup):
    item_cont = defaultdict(int)

    for transaction in itemset:
        for item in transaction:
            item_cont[item] += 1

    return {
        frozenset([item]): cont
        for item, cont in item_cont.items()
        if cont >= min_sup
    }


def gerar_candidatos_k(Lk_menos_1, k):
    candidatos = []

    itens = list(Lk_menos_1.keys())
    Lk_menos_1_sets = set(Lk_menos_1.keys())

    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):

            candidato = itens[i] | itens[j]

            if len(candidato) == k:

                # poda apriori
                valido = True

                for subset in combinations(candidato, k - 1):
                    if frozenset(subset) not in Lk_menos_1_sets:
                        valido = False
                        break

                if valido:
                    candidatos.append(candidato)

    return candidatos


def contar_suporte(itemset, candidatos, min_sup):
    contagem = defaultdict(int)

    if not candidatos:
        return {}

    k = len(next(iter(candidatos)))

    for t in itemset:

        if len(t) < k:
            continue

        for c in candidatos:
            if c.issubset(t):
                contagem[c] += 1

    return {
        c: cont
        for c, cont in contagem.items()
        if cont >= min_sup
    }


def apriori(itemset, min_sup):

    todos_frequentes = {}

    k = 1
    Lk = apriori_clausulasunitarias(itemset, min_sup)

    while Lk:

        todos_frequentes.update(Lk)

        k += 1

        candidatos = gerar_candidatos_k(Lk, k)

        Lk = contar_suporte(itemset, candidatos, min_sup)

    return todos_frequentes


frequentes = apriori(itemset, min_sup)

print("\nTodos os conjuntos frequentes:\n")

tamanho_atual = 0

with open("conjuntos_frequentes.txt", "w", encoding="utf-8") as arquivo:

    for conjunto, cont in sorted(
        frequentes.items(),
        key=lambda x: (len(x[0]), x[1])
    ):

        tamanho = len(conjunto)

        if tamanho != tamanho_atual:
            tamanho_atual = tamanho

            print()
            arquivo.write("\n")

        linha = f"{set(conjunto)}: {cont}"

        print(linha)
        arquivo.write(linha + "\n")

end = time.perf_counter()

print(f"\nTempo de execução: {end - start:.6f} segundos")
