#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>

#define MAX_LINHA 2048
#define MAX_TRANSACOES 1000
#define MAX_ITENS 100
#define MAX_PALAVRA 100

typedef struct {
    char itens[MAX_ITENS][MAX_PALAVRA];
    int quantidade;
} transacao;

char *remover_espacos(char *texto) {
    while (isspace((unsigned char)*texto)) {
        texto++;
    }

    size_t tamanho = strlen(texto);

    while (tamanho > 0 &&
           isspace((unsigned char)texto[tamanho - 1])) {
        texto[--tamanho] = '\0';
    }

    return texto;
}

void para_minusculas(char *texto) {
    for (int i = 0; texto[i] != '\0'; i++) {
        texto[i] = (char)tolower((unsigned char)texto[i]);
    }
}

int adicionar_item(transacao *transacao, const char *item) {
    for (int i = 0; i < transacao->quantidade; i++) {
        if (strcmp(transacao->itens[i], item) == 0) {
            return 1;
        }
    }

    if (transacao->quantidade >= MAX_ITENS ||
        strlen(item) >= MAX_PALAVRA) {
        return 0;
    }

    strcpy(transacao->itens[transacao->quantidade], item);
    transacao->quantidade++;

    return 1;
}

int ler_transacoes(const char *caminho, transacao transacoes[]) {
    FILE *arquivo = fopen(caminho, "r");

    if (arquivo == NULL) {
        perror("Erro ao abrir arquivo");
        return -1;
    }

    char linha[MAX_LINHA];
    int quantidade_transacoes = 0;

    while (quantidade_transacoes < MAX_TRANSACOES &&
           fgets(linha, sizeof(linha), arquivo) != NULL) {

        if (quantidade_transacoes == 0 &&
            (unsigned char)linha[0] == 0xEF &&
            (unsigned char)linha[1] == 0xBB &&
            (unsigned char)linha[2] == 0xBF) {
            memmove(linha, linha + 3, strlen(linha + 3) + 1);
        }

        char *conteudo = remover_espacos(linha);

        if (*conteudo == '\0') {
            continue;
        }

        char *dois_pontos = strchr(conteudo, ':');

        if (dois_pontos != NULL) {
            conteudo = dois_pontos + 1;
        }

        transacao *transacao =
            &transacoes[quantidade_transacoes];

        transacao->quantidade = 0;

        char *item = strtok(conteudo, ",");

        while (item != NULL) {
            item = remover_espacos(item);
            para_minusculas(item);

            if (*item != '\0') {
                if (!adicionar_item(transacao, item)) {
                    fclose(arquivo);
                    fprintf(stderr, "Limite de itens excedido.\n");
                    return -1;
                }
            }

            item = strtok(NULL, ",");
        }

        quantidade_transacoes++;
    }

    fclose(arquivo);

    return quantidade_transacoes;
}

int comparar_strings(const void *a, const void *b) {
    return strcmp((const char *)a, (const char *)b);
}

int comparar_conjuntos(const void *a, const void *b) {
    const transacao *x = a;
    const transacao *y = b;

    int limite = x->quantidade < y->quantidade
                 ? x->quantidade : y->quantidade;

    for (int i = 0; i < limite; i++) {
        int resultado = strcmp(x->itens[i], y->itens[i]);

        if (resultado != 0) {
            return resultado;
        }
    }

    return x->quantidade - y->quantidade;
}

int conjuntos_iguais(const transacao *a, const transacao *b) {
    if (a->quantidade != b->quantidade) {
        return 0;
    }

    for (int i = 0; i < a->quantidade; i++) {
        if (strcmp(a->itens[i], b->itens[i]) != 0) {
            return 0;
        }
    }

    return 1;
}

int buscar_conjunto(
    const transacao frequentes[],
    int quantidade,
    const transacao *procurado
) {
    for (int i = 0; i < quantidade; i++) {
        if (conjuntos_iguais(&frequentes[i], procurado)) {
            return 1;
        }
    }

    return 0;
}

int gerar_candidatos(const transacao frequentes[],int quantidade_frequentes,transacao candidatos[],int capacidade) {
    if (quantidade_frequentes == 0) {
        return 0;
    }

    int k = frequentes[0].quantidade;
    int quantidade_candidatos = 0;

    transacao anteriores[MAX_TRANSACOES];

    if (quantidade_frequentes > MAX_TRANSACOES) {
        return -1;
    }

    for (int i = 0; i < quantidade_frequentes; i++) {
        anteriores[i] = frequentes[i];

        qsort(
            anteriores[i].itens,
            anteriores[i].quantidade,
            sizeof(anteriores[i].itens[0]),
            comparar_strings
        );
    }

    qsort(
        anteriores,
        quantidade_frequentes,
        sizeof(anteriores[0]),
        comparar_conjuntos
    );

    for (int i = 0; i < quantidade_frequentes; i++) {
        for (int j = i + 1; j < quantidade_frequentes; j++) {

            transacao *a = &anteriores[i];
            transacao *b = &anteriores[j];

            if (a->quantidade != k || b->quantidade != k) {
                continue;
            }

            int prefixos_iguais = 1;

            for (int p = 0; p < k - 1; p++) {
                if (strcmp(a->itens[p], b->itens[p]) != 0) {
                    prefixos_iguais = 0;
                    break;
                }
            }

            if (!prefixos_iguais) {
                continue;
            }

            transacao candidato = {0};

            for (int p = 0; p < k; p++) {
                adicionar_item(&candidato, a->itens[p]);
            }

            for (int p = 0; p < k; p++) {
                adicionar_item(&candidato, b->itens[p]);
            }

            if (candidato.quantidade != k + 1) {
                continue;
            }

            qsort(
                candidato.itens,
                candidato.quantidade,
                sizeof(candidato.itens[0]),
                comparar_strings
            );

            int todos_frequentes = 1;

            for (int removido = 0;
                 removido < candidato.quantidade;
                 removido++) {

                transacao subconjunto = {0};

                for (int p = 0; p < candidato.quantidade; p++) {
                    if (p != removido) {
                        adicionar_item(
                            &subconjunto,
                            candidato.itens[p]
                        );
                    }
                }

                if (!buscar_conjunto(
                        anteriores,
                        quantidade_frequentes,
                        &subconjunto)) {

                    todos_frequentes = 0;
                    break;
                }
            }

            if (!todos_frequentes) {
                continue;
            }

            if (buscar_conjunto(
                    candidatos,
                    quantidade_candidatos,
                    &candidato)) {
                continue;
            }

            if (quantidade_candidatos >= capacidade) {
                return -1;
            }

            candidatos[quantidade_candidatos++] = candidato;
        }
    }

    qsort(
        candidatos,
        quantidade_candidatos,
        sizeof(candidatos[0]),
        comparar_conjuntos
    );

    return quantidade_candidatos;
}