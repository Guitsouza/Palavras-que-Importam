from collections import defaultdict
import ast
import time

start = time.perf_counter()

# abre o arquivo de texto com ast
with open("texto/amostras_para_teste2.txt", "r") as f:
    conteudo = f.read()

# mudança 19:47 09/03/26 inicio
#   "transformar as transações em set antes para acelerar o processo"
itemset = ast.literal_eval(conteudo)
# mudança 19:47 09/03/26 fim 

itemset = [set(t) for t in itemset]

min_sup = 2


# gera candidatos de tamanho 1
def apriori_clausulasunitarias(itemset, min_sup):
    item_cont = defaultdict(int)

    for transaction in itemset:
        for item in transaction:
            item_cont[item] += 1

# mudança 17:52 09/03/26 inicio 
#   "Mudei a ordem do código colocando o for na frente para ficar mais legível"
#   "Utilizei o min_sup para tirar os valores indesejados"

# frozenset foi usado pra transformar em um conjunto imutável e usar como chave no dicionario
    itemset_1 = {}

    for item, cont in item_cont.items():
        if cont >= min_sup:
            chave = frozenset([item])
            itemset_1[chave] = cont

# mudança 17:52 09/03/26 fim

    return itemset_1


# gera candidatos de tamanho 2
def gerar_candidatos_2(itemset, itemset_1, min_sup):
    candidatos = defaultdict(int)
    itens = list(itemset_1.keys())

    for i in range(len(itens)):
        for j in range(i + 1, len(itens)):
            candidato = itens[i] | itens[j]

            for t in itemset:
                if candidato.issubset(t):
                    candidatos[candidato] += 1

    return {c: cont for c, cont in candidatos.items() if cont >= min_sup}


# chama as funçoes e gera os itens frequentes e os candidatos tam2
itemset_1 = apriori_clausulasunitarias(itemset, min_sup)
itemset_2 = gerar_candidatos_2(itemset, itemset_1, min_sup)

# mudança 19:51 09/03/26 inicio
#   "troquei itemset por item para evitar sobrescreve-lo"
print("Itens individuais frequentes:")
for item, cont in itemset_1.items():
    print(f"{list(item)[0]}: {cont} ocorrencias")

print("\nCandidatos de tamanho 2:")
for item, cont in itemset_2.items():
    print(f"{set(item)}: {cont} ocorrencias")
# mudança 19:51 09/03/26 fim

end = time.perf_counter()

print(f"\nTempo de execução: {end - start:.6f} segundos")
