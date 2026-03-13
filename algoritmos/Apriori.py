from collections import defaultdict
import ast

with open("amostras_para_teste.txt", "r", encoding="utf-8-sig") as f:
    conteudo = f.read()
itemset = ast.literal_eval(conteudo.replace("]\n[", "],\n["))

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

def gerar_candidatos_k(itemset, frequentes_k_menos_1, k, min_sup):
    candidatos = defaultdict(int)
    itens = list(frequentes_k_menos_1.keys())

    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            candidato = itens[i] | itens[j]
            if len(candidato) == k:
                for t in itemset:
                    if candidato.issubset(t):
                        candidatos[candidato] += 1
    return {c: cont for c, cont in candidatos.items() if cont >= min_sup}

def apriori(itemset, min_sup):
    k = 1
    Lk = apriori_clausulasunitarias(itemset, min_sup)
    ultimo_frequente = Lk

    while Lk:
        k += 1
        Lk = gerar_candidatos_k(itemset, ultimo_frequente, k, min_sup)
        if Lk:
            ultimo_frequente = Lk  # guarda só o último nível

    return ultimo_frequente

# Executa Apriori e retorna apenas o nível máximo
maiores_conjuntos = apriori(itemset, min_sup)

print(f"\nConjuntos frequentes de tamanho {len(next(iter(maiores_conjuntos)))}:")
for conjunto, cont in maiores_conjuntos.items():
    print(f"{set(conjunto)}: {cont} ocorrencias")