from collections import defaultdict
from itertools import combinations
import time

# =================================================
# Inicia medição do tempo de execução
# =================================================
start = time.perf_counter()

print("\n===== Leitura do arquivo =====")

itemset = []

with open("texto/receitas_geradas.txt", "r", encoding="utf-8-sig") as f:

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

print(f"Total de transações carregadas: {len(itemset)}")

# suporte mínimo
min_sup = 2

print(f"Suporte mínimo definido: {min_sup}")


# =================================================
# Conta frequência dos itens individuais
# e retorna os itemsets frequentes de tamanho 1
# =================================================
def apriori_clausulasunitarias(itemset, min_sup):

    print("\n===== Gerando itemsets de tamanho 1 =====")

    item_cont = defaultdict(int)

    for transaction in itemset:
        for item in transaction:
            item_cont[item] += 1

    itemset_1 = {
        frozenset([item]): cont
        for item, cont in item_cont.items()
        if cont >= min_sup
    }

    print(f"Itens frequentes encontrados: {len(itemset_1)}")

    return itemset_1


# =================================================
# Gera candidatos de tamanho k a partir dos
# itemsets frequentes de tamanho k-1
# =================================================
def gerar_candidatos_k(Lk_menos_1, k):

    print(f"\nGerando candidatos de tamanho {k}")

    candidatos = set()

    itens = list(Lk_menos_1.keys())

    Lk_menos_1_sets = set(Lk_menos_1.keys())

    for i in range(len(itens)):

        for j in range(i + 1, len(itens)):

            candidato = itens[i] | itens[j]

            if len(candidato) == k:

                # -------------------------------------------------
                # PODA APRIORI:
                # todos os subconjuntos de tamanho k-1
                # devem ser frequentes
                # -------------------------------------------------
                valido = True

                for subset in combinations(candidato, k - 1):

                    if frozenset(subset) not in Lk_menos_1_sets:
                        valido = False
                        break

                if valido:
                    candidatos.add(frozenset(candidato))

    print(f"Candidatos gerados: {len(candidatos)}")

    return candidatos


# =================================================
# Conta suporte dos candidatos nas transações
# e retorna apenas os frequentes
# =================================================
def contar_suporte(itemset, candidatos, min_sup):

    print("Contando suporte dos candidatos...")

    contagem = defaultdict(int)

    if not candidatos:
        print("Nenhum candidato para avaliar.")
        return {}

    k = len(next(iter(candidatos)))

    candidatos_set = set(candidatos)

    for t in itemset:

        # ignora transações menores que k
        if len(t) < k:
            continue

        # gera apenas subconjuntos do tamanho correto
        for subset in combinations(t, k):

            fs = frozenset(subset)

            if fs in candidatos_set:
                contagem[fs] += 1

    frequentes = {
        c: cont
        for c, cont in contagem.items()
        if cont >= min_sup
    }

    print(f"Itemsets frequentes encontrados: {len(frequentes)}")

    return frequentes


# =================================================
# Implementação principal do Apriori
# =================================================
def apriori(itemset, min_sup):

    print("\n===== Iniciando algoritmo Apriori =====")

    todos_frequentes = {}

    k = 1

    Lk = apriori_clausulasunitarias(itemset, min_sup)

    while Lk:

        # salva itemsets frequentes encontrados
        todos_frequentes.update(Lk)

        k += 1

        print(f"\n----- Iteração k = {k} -----")

        candidatos = gerar_candidatos_k(Lk, k)

        Lk = contar_suporte(itemset, candidatos, min_sup)

    print("\nFim das iterações.")

    return todos_frequentes


# =================================================
# Execução do algoritmo
# =================================================
print("\n===== Execução do Apriori =====")

frequentes = apriori(itemset, min_sup)

# =================================================
# Impressão dos resultados diretamente no terminal
# =================================================
print("\n===== Resultado Final =====")

tamanho_atual = 0

for conjunto, cont in sorted(
    frequentes.items(),
    key=lambda x: (len(x[0]), x[1])
):

    tamanho = len(conjunto)

    # quebra linha ao mudar tamanho do conjunto
    if tamanho != tamanho_atual:

        tamanho_atual = tamanho

        print(
            f"\n===== Itemsets de tamanho "
            f"{tamanho_atual} ====="
        )

    print(f"{set(conjunto)}: {cont} ocorrencias")

# =================================================
# Estatísticas finais
# =================================================
end = time.perf_counter()

print(f"\nTempo de execução: {end - start:.6f} segundos\n")
