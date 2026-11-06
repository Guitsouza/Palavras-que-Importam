#include <stdio.h>
#include <stdlib.h>
#include <string.h>
#include <ctype.h>
#include <time.h>

#define MAX_LINHA 2048
#define MAX_TRANSACOES 1000
#define MAX_ITENS 100
#define MAX_PALAVRA 100
#define MIN_SUP 2
#define MAX_CANDIDATOS 1000
#define MAX_FREQUENTES 10000
#define ARQUIVO_ENTRADA "texto/receitas_geradas.txt"
#define ARQUIVO_SAIDA "texto/conjuntos_frequentes.txt"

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

    transacao *anteriores = malloc(
        quantidade_frequentes * sizeof(transacao)
    );

    if (anteriores == NULL) {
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
                free(anteriores);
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

/* Verifica se todos os itens de um candidato estão na transação. */
int candidato_esta_na_transacao(
    const transacao *candidato,
    const transacao *transacao_atual
) {
    for (int i = 0; i < candidato->quantidade; i++) {
        int encontrado = 0;

        for (int j = 0; j < transacao_atual->quantidade; j++) {
            if (strcmp(
                    candidato->itens[i],
                    transacao_atual->itens[j]
                ) == 0) {
                encontrado = 1;
                break;
            }
        }

        if (!encontrado) {
            return 0;
        }
    }

    return 1;
}

/* Equivalente à contar_suporte_local() do Python, sem MPI. */
void contar_suporte_local(
    const transacao transacoes[],
    int quantidade_transacoes,
    const transacao candidatos[],
    int quantidade_candidatos,
    int suportes[]
) {
    for (int i = 0; i < quantidade_candidatos; i++) {
        suportes[i] = 0;
    }

    for (int i = 0; i < quantidade_transacoes; i++) {
        for (int j = 0; j < quantidade_candidatos; j++) {
            if (candidato_esta_na_transacao(
                    &candidatos[j],
                    &transacoes[i]
                )) {
                suportes[j]++;
            }
        }
    }
}

/* Equivalente à executar_apriori() do Python, em execução sequencial. */
int executar_apriori(void) {
    clock_t inicio = clock();

    transacao *transacoes = malloc(
        MAX_TRANSACOES * sizeof(transacao)
    );

    transacao *candidatos = malloc(
        MAX_CANDIDATOS * sizeof(transacao)
    );

    transacao *frequentes = malloc(
        MAX_CANDIDATOS * sizeof(transacao)
    );

    transacao *todos_frequentes = malloc(
        MAX_FREQUENTES * sizeof(transacao)
    );

    int *suportes = malloc(MAX_CANDIDATOS * sizeof(int));
    int *suportes_todos = malloc(MAX_FREQUENTES * sizeof(int));

    if (transacoes == NULL || candidatos == NULL ||
        frequentes == NULL || todos_frequentes == NULL ||
        suportes == NULL || suportes_todos == NULL) {
        fprintf(stderr, "Erro ao alocar memoria.\n");
        free(transacoes);
        free(candidatos);
        free(frequentes);
        free(todos_frequentes);
        free(suportes);
        free(suportes_todos);
        return 1;
    }

    int quantidade_transacoes = ler_transacoes(
        ARQUIVO_ENTRADA,
        transacoes
    );

    if (quantidade_transacoes < 0) {
        free(transacoes);
        free(candidatos);
        free(frequentes);
        free(todos_frequentes);
        free(suportes);
        free(suportes_todos);
        return 1;
    }

    printf("Transacoes: %d\n", quantidade_transacoes);

    /*
     * Cria os candidatos de tamanho 1.
     * A funcao adicionar_item evita itens repetidos.
     */
    transacao itens_unicos = {0};

    for (int i = 0; i < quantidade_transacoes; i++) {
        for (int j = 0; j < transacoes[i].quantidade; j++) {
            if (!adicionar_item(
                    &itens_unicos,
                    transacoes[i].itens[j]
                )) {
                fprintf(stderr, "Limite de itens unicos excedido.\n");
                free(transacoes);
                free(candidatos);
                free(frequentes);
                free(todos_frequentes);
                free(suportes);
                free(suportes_todos);
                return 1;
            }
        }
    }

    for (int i = 0; i < itens_unicos.quantidade; i++) {
        candidatos[i].quantidade = 1;
        strcpy(candidatos[i].itens[0], itens_unicos.itens[i]);
    }

    int quantidade_candidatos = itens_unicos.quantidade;
    qsort(
        candidatos,
        quantidade_candidatos,
        sizeof(candidatos[0]),
        comparar_conjuntos
    );

    int quantidade_total_frequentes = 0;

    /* Executa uma iteracao para cada tamanho de conjunto. */
    while (quantidade_candidatos > 0) {
        contar_suporte_local(
            transacoes,
            quantidade_transacoes,
            candidatos,
            quantidade_candidatos,
            suportes
        );

        int quantidade_frequentes = 0;

        for (int i = 0; i < quantidade_candidatos; i++) {
            if (suportes[i] >= MIN_SUP) {
                if (quantidade_frequentes >= MAX_CANDIDATOS ||
                    quantidade_total_frequentes >= MAX_FREQUENTES) {
                    fprintf(stderr, "Limite de conjuntos frequentes excedido.\n");
                    free(transacoes);
                    free(candidatos);
                    free(frequentes);
                    free(todos_frequentes);
                    free(suportes);
                    free(suportes_todos);
                    return 1;
                }

                frequentes[quantidade_frequentes] = candidatos[i];
                todos_frequentes[quantidade_total_frequentes] = candidatos[i];
                suportes_todos[quantidade_total_frequentes] = suportes[i];

                quantidade_frequentes++;
                quantidade_total_frequentes++;
            }
        }

        printf(
            "Tamanho %d: %d conjuntos frequentes\n",
            candidatos[0].quantidade,
            quantidade_frequentes
        );

        if (quantidade_frequentes == 0) {
            break;
        }

        quantidade_candidatos = gerar_candidatos(
            frequentes,
            quantidade_frequentes,
            candidatos,
            MAX_CANDIDATOS
        );

        if (quantidade_candidatos < 0) {
            fprintf(stderr, "Erro ao gerar candidatos ou limite excedido.\n");
            free(transacoes);
            free(candidatos);
            free(frequentes);
            free(todos_frequentes);
            free(suportes);
            free(suportes_todos);
            return 1;
        }
    }

    FILE *arquivo = fopen(ARQUIVO_SAIDA, "w");

    if (arquivo == NULL) {
        perror("Erro ao criar arquivo de saida");
        free(transacoes);
        free(candidatos);
        free(frequentes);
        free(todos_frequentes);
        free(suportes);
        free(suportes_todos);
        return 1;
    }

    /*
     * Os conjuntos ja estao agrupados por tamanho e ordenados
     * dentro de cada iteracao, como no sorted() do Python.
     */
    for (int i = 0; i < quantidade_total_frequentes; i++) {
        for (int j = 0; j < todos_frequentes[i].quantidade; j++) {
            if (j > 0) {
                fprintf(arquivo, ", ");
            }

            fprintf(arquivo, "%s", todos_frequentes[i].itens[j]);
        }

        fprintf(arquivo, ": %d\n", suportes_todos[i]);
    }

    fclose(arquivo);

    double duracao = (double)(clock() - inicio) / CLOCKS_PER_SEC;

    printf("Conjuntos frequentes: %d\n", quantidade_total_frequentes);
    printf("Resultado salvo em: %s\n", ARQUIVO_SAIDA);
    printf("Tempo total: %.4f segundos\n", duracao);

    free(transacoes);
    free(candidatos);
    free(frequentes);
    free(todos_frequentes);
    free(suportes);
    free(suportes_todos);

    return 0;
}

int main(void) {
    return executar_apriori();
}
