import random

ingredientes = {
    'banana madura', 'pasta de amendoim', 'gotas de chocolate', 'banana amassada',
    'chocolate amargo', 'margarina', 'frutas cristalizadas', 'leite',
    'ovo', 'polvilho doce', 'milho para canjica', 'banana da terra',
    'óleo de dendê', 'pão', 'castanha', 'hortelã',
    'trigo para quibe', 'manteiga ou óleo', 'feijão preto', 'abobrinha',
    'milho', 'azeitona', 'ervilha', 'farinha de milho',
    'massa de pastel', 'milho de pipoca', 'proteína de soja', 'grão de bico',
    'vinagre', 'quiabo', 'café', 'aveia',
    'essência de baunilha', 'cacau', 'recheio a gosto', 'cenoura',
    'azeite', 'polvilho azedo', 'flocão de milho', 'azeite de dendê',
    'pimentão', 'amendoim', 'couve', 'lentilha',
    'água morna', 'fermento biológico', 'goma de tapioca', 'cravo',
    'farinha de mandioca', 'feijão', 'tomate', 'recheio de legumes',
    'feijão fradinho', 'abóbora', 'fubá', 'louro',
    'coco ralado', 'leite vegetal', 'banana', 'batata',
    'arroz', 'milho verde', 'mandioca', 'ovos',
    'leite de coco', 'canela', 'fermento', 'cebola',
    'farinha de trigo', 'água', 'alho', 'açúcar',
    'óleo', 'sal'
}

# ---------------- CONFIGURAÇÕES ----------------

QUANTIDADE_RECEITAS = 2500
MIN_INGREDIENTES = 5
MAX_INGREDIENTES = 10

# ------------------------------------------------

ingredientes = list(ingredientes)

# Abre (ou cria) o arquivo em modo escrita
with open("texto/receitas_geradas.txt", "w", encoding="utf-8") as arquivo:

    for i in range(1, QUANTIDADE_RECEITAS + 1):

        quantidade = random.randint(MIN_INGREDIENTES, MAX_INGREDIENTES)

        ingredientes_receita = random.sample(ingredientes, quantidade)

        nome = f"Receita {i}"

        linha = f"{nome}: {', '.join(ingredientes_receita)}"

        # imprime no terminal
        print(linha)

        # escreve no arquivo
        arquivo.write(linha + "\n")

print("\nArquivo 'receitas_geradas.txt' criado com sucesso.")