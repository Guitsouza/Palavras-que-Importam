from collections import defaultdict
from itertools import combinations
import ast
import time


start = time.perf_counter()

procurado = ["óleo", "açúcar"]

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

procurado_set = set(p.lower() for p in procurado)
itemset = [t for t in itemset if procurado_set.issubset(t)]

min_sup = 2


def apriori_clausulasunitarias(itemset, min_sup):
    item_cont = defaultdict(int)

    for transaction in itemset:
        for item in transaction:
            item_cont[item] += 1

    itemset_1 = {}

    for item, cont in item_cont.items():
        if cont >= min_sup:
            itemset_1[frozenset([item])] = cont

    return itemset_1


def gerar_candidatos_k(Lk_menos_1, k):
    candidatos = []
    itens = list(Lk_menos_1.keys())
    Lk_menos_1_sets = set(Lk_menos_1.keys())

    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            candidato = itens[i] | itens[j]

            if len(candidato) == k:
                
                # 🔥 PODA APRIORI
                todos_subconjuntos_frequentes = True

                for subset in combinations(candidato, k - 1):
                    if frozenset(subset) not in Lk_menos_1_sets:
                        todos_subconjuntos_frequentes = False
                        break

                if todos_subconjuntos_frequentes:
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


def apriori(itemset, min_sup, procurado_set):
    k = 1
    Lk = apriori_clausulasunitarias(itemset, min_sup)

    ultimo_frequente = Lk

    while Lk:
        k += 1  

        candidatos = gerar_candidatos_k(Lk, k)
        Lk = contar_suporte(itemset, candidatos, min_sup)

        if Lk:
            ultimo_frequente = Lk

    return ultimo_frequente


maiores_conjuntos = apriori(itemset, min_sup, procurado_set)

print(
    f"\nConjuntos frequentes de tamanho "
    f"{len(next(iter(maiores_conjuntos)))}:"
)

for conjunto, cont in maiores_conjuntos.items():
    print(f"{set(conjunto)}: {cont} ocorrencias")

conjunto_mais_frequente = max(maiores_conjuntos.items(), key=lambda x: x[1])
conjunto, cont = conjunto_mais_frequente

print("\nConjunto mais frequente:")
print(f"{set(conjunto)}: {cont} ocorrencias")

with open("texto/resultado.txt", "w", encoding="utf-8") as f:
    f.write(f"{list(conjunto)}\n")

end = time.perf_counter()

print(f"\nTempo de execução: {end - start:.6f} segundos")
