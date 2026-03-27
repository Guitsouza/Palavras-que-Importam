from collections import defaultdict
import ast
import time


start = time.perf_counter()

with open("texto/amostras_periodicas.txt", "r", encoding="utf-8-sig") as f:
    procurado = f.readline().strip()
    conteudo = f.read()

itemset = ast.literal_eval(conteudo.replace("]\n[", "],\n["))
itemset = [set(t) for t in itemset]

min_sup = 3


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

    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            candidato = itens[i] | itens[j]

            if len(candidato) == k:
                candidatos.append(candidato)

    return candidatos


def contar_suporte(itemset, candidatos, min_sup, procurado):
    contagem = defaultdict(int)

    if not candidatos:
        return {}

    k = len(next(iter(candidatos)))

    for t in itemset:
        if len(t) < k:
            continue

        for c in candidatos:
            if procurado not in c:
                continue
            
            if c.issubset(t):
                contagem[c] += 1

    return {
        c: cont
        for c, cont in contagem.items()
        if cont >= min_sup
    }


def apriori(itemset, min_sup, procurado):
    k = 1
    Lk = apriori_clausulasunitarias(itemset, min_sup)

    ultimo_frequente = Lk

    while Lk:
        k += 1

        candidatos = gerar_candidatos_k(Lk, k)
        Lk = contar_suporte(itemset, candidatos, min_sup, procurado)

        if Lk:
            ultimo_frequente = Lk

    return ultimo_frequente


maiores_conjuntos = apriori(itemset, min_sup, procurado)

print(
    f"\nConjuntos frequentes de tamanho "
    f"{len(next(iter(maiores_conjuntos)))}:"
)

for conjunto, cont in maiores_conjuntos.items():
    print(f"{set(conjunto)}: {cont} ocorrencias")

lista_resultado = [list(conjunto) for conjunto in maiores_conjuntos.keys()]

with open("texto/maiores_conjuntos.txt", "w", encoding="utf-8") as f:
    f.write("[\n")
    
    for i, conjunto in enumerate(lista_resultado):
        if i < len(lista_resultado) - 1:
            f.write(f"  {conjunto},\n")
        else:
            f.write(f"  {conjunto}\n")
    
    f.write("]")

end = time.perf_counter()

print(f"\nTempo de execução: {end - start:.6f} segundos")
