from collections import defaultdict
from itertools import combinations
import ast
import time

# Inicia medição de tempo de execução
start = time.perf_counter()

print("\n===== Leitura do arquivo =====")

procurado = ["óleo", "açúcar"]

itemset = []

with open("texto/receita.txt", "r", encoding="utf-8-sig") as f:

    for linha in f:
        linha = linha.strip()

        # ignora linhas vazias
        if not linha:
            continue

        # separa nome da receita dos ingredientes
        if ":" in linha:
            _, ingredientes = linha.split(":", 1)
        else:
            ingredientes = linha

        # normalização dos ingredientes
        ingredientes = [
            ing.strip().lower()
            for ing in ingredientes.split(",")
            if ing.strip()
        ]

        itemset.append(set(ingredientes))

procurado_set = set(p.lower() for p in procurado)
itemset = [t for t in itemset if procurado_set.issubset(t)]

print(f"Total de transações carregadas: {len(itemset)}")

min_sup = 2

# -------------------------------------------------
# Conta a frequência de cada item individual
# e retorna os itens frequentes de tamanho 1
# -------------------------------------------------
print(f"Suporte mínimo definido: {min_sup}")

def apriori_clausulasunitarias(itemset, min_sup):
    print("\n===== Gerando itemsets de tamanho 1 =====")

    item_cont = defaultdict(int)

    for transaction in itemset:
        for item in transaction:
            item_cont[item] += 1

    itemset_1 = {}

    for item, cont in item_cont.items():
        if cont >= min_sup:
            itemset_1[frozenset([item])] = cont

    print(f"Itens frequentes encontrados: {len(itemset_1)}")

    return itemset_1


# -------------------------------------------------
# Gera candidatos de tamanho k a partir dos
# itemsets frequentes de tamanho k-1
# -------------------------------------------------
def gerar_candidatos_k(Lk_menos_1, k):
    print(f"\nGerando candidatos de tamanho {k}")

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

    print(f"Candidatos gerados: {len(candidatos)}")

    return candidatos


# -------------------------------------------------
# Conta o suporte dos candidatos nas transações
# e retorna apenas os que atingem o suporte mínimo
# -------------------------------------------------
def contar_suporte(itemset, candidatos, min_sup):
    print("Contando suporte dos candidatos...")
    
    contagem = defaultdict(int)
    
    if not candidatos:
        print("Nenhum candidato para avaliar.")
        return {}

    k = len(next(iter(candidatos)))

    for t in itemset:
        if len(t) < k:
            continue

        for c in candidatos:
            
            if c.issubset(t):
                contagem[c] += 1

    frequentes = {
        c: cont
        for c, cont in contagem.items()
        if cont >= min_sup
        }

    print(f"Itemsets frequentes encontrados: {len(frequentes)}")
    
    return frequentes

# -------------------------------------------------
# Implementação principal do algoritmo Apriori
# que gera iterativamente itemsets frequentes
# -------------------------------------------------
def apriori(itemset, min_sup, procurado_set):

    print("\n===== Iniciando algoritmo Apriori =====")
    
    k = 1
    Lk = apriori_clausulasunitarias(itemset, min_sup)

    ultimo_frequente = Lk

    while Lk:
        k += 1  
        print(f"\n----- Iteração k = {k} -----")
        candidatos = gerar_candidatos_k(Lk, k)
        Lk = contar_suporte(itemset, candidatos, min_sup)

        if Lk:
            ultimo_frequente = Lk

    print("\nFim das iterações.")

    return ultimo_frequente

print("\n===== Execução do Apriori =====")

maiores_conjuntos = apriori(itemset, min_sup, procurado_set)

print("\n===== Resultado Final =====")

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

end = time.perf_counter()

print("\n===== Estatísticas =====")
print(f"Tempo de execução: {end - start:.6f} segundos")
