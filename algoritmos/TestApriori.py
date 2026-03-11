from collections import defaultdict
import ast
import time

start = time.perf_counter()

with open("texto/amostras_periodicas.txt", "r") as f:
    conteudo = f.read()

itemset = ast.literal_eval(conteudo)
itemset = [set(t) for t in itemset]

min_sup = 2


def apriori_clausulasunitarias(itemset, min_sup):
    start1 = time.perf_counter()

    item_cont = defaultdict(int)

    for transaction in itemset:
        for item in transaction:
            item_cont[item] += 1

    itemset_1 = {}

    for item, cont in item_cont.items():
        if cont >= min_sup:
            chave = frozenset([item])
            itemset_1[chave] = cont

    end1 = time.perf_counter()

    return itemset_1, end1 - start1


def gerar_candidatos_2(itemset, itemset_1, min_sup):
    start2 = time.perf_counter()

    candidatos = defaultdict(int)
    itens = list(itemset_1.keys())

    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            candidato = itens[i] | itens[j]

            for t in itemset:
                if candidato.issubset(t):
                    candidatos[candidato] += 1

    end2 = time.perf_counter()

    candidatos_filtrados = {c: cont for c, cont in candidatos.items() if cont >= min_sup}

    return candidatos_filtrados, end2 - start2


itemset_1, tempo1 = apriori_clausulasunitarias(itemset, min_sup)

itemset_2, tempo2 = gerar_candidatos_2(itemset, itemset_1, min_sup)

menor_item1 = min(itemset_1, key=itemset_1.get)

maior_item1 = max(itemset_1, key=itemset_1.get)

menor_item2 = min(itemset_2, key=itemset_2.get)

maior_item2 = max(itemset_2, key=itemset_2.get)

print(f"Quantidade de candidatos de tamanho 1: {len(itemset_1)}")
print(f"\nQuantidade de candidatos de tamanho 2: {len(itemset_2)}")
print(f"\nItem com menor suporte do itemset_1: {menor_item1} -> {itemset_1[menor_item1]}")
print(f"\nItem com maior suporte do itemset_1: {maior_item1} -> {itemset_1[maior_item1]}")
print(f"\nItem com menor suporte do itemset_2: {menor_item2} -> {itemset_2[menor_item2]}")
print(f"\nItem com maior suporte do itemset_2: {maior_item2} -> {itemset_2[maior_item2]}")

end = time.perf_counter()

print(f"\nTempo de execução de apriori_clausulasunitarias: {tempo1:.6f} segundos")
print(f"\nTempo de execução de gerar_candidatos_2: {tempo2:.6f} segundos")
print(f"\nTempo total de execução: {end - start:.6f} segundos\n")