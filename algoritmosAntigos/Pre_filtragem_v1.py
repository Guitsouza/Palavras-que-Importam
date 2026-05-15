import sys
import shutil
from pathlib import Path
import pdfplumber as plumb
import unicodedata as ud
import time

# python Pre_filtragem_v1.py receitas separadas

if len(sys.argv) < 3:
    print("Você precisa passar argumentos: python Pre_filtragem_v1.py <origem> <destino>")
    sys.exit(1)

palavras_alvo = ["açúcar", "farinha"]

palavras_alvo_normalizadas = [
    remover_acentos(p) for p in palavras_alvo
]

def remover_acentos(texto_original):
    texto_minusculo = texto_original.lower()
    texto_normalizado = ud.normalize("NFD", texto_minusculo)
    return "".join(
        caractere for caractere in texto_normalizado
        if ud.category(caractere) != "Mn"
    )

def texto_contem_todas_palavras_busca(texto_extraido):
    texto_sem_acentos = remover_acentos(texto_extraido)
    return all(
        palavra in texto_sem_acentos
        for palavra in palavras_alvo_normalizadas
    )

# Diretórios
diretorio_origem = Path(sys.argv[1])
diretorio_destino = Path(sys.argv[2])
diretorio_destino.mkdir(parents=True, exist_ok=True)

# Lista de PDFs
lista_pdfs = list(diretorio_origem.glob("*.pdf"))
total_pdfs = len(lista_pdfs)

# ⏱️ Controle de tempo
inicio = time.time()
ultimo_heartbeat = time.time()
intervalo_heartbeat = 0.25  # segundos

# 🔄 Processamento
for i, caminho_pdf in enumerate(lista_pdfs, start=1):
    arquivo_contem_palavras = False

    with plumb.open(caminho_pdf) as documento_pdf:
        total_paginas = len(documento_pdf.pages)

        for j, pagina_atual in enumerate(documento_pdf.pages, start=1):

            # 💓 Heartbeat (agora dentro do loop de páginas)
            agora = time.time()
            if agora - ultimo_heartbeat >= intervalo_heartbeat:
                tempo_decorrido = agora - inicio
                print(
                    f"[LEITURA] {tempo_decorrido:.1f}s | "
                    f"PDF {i}/{total_pdfs} | Página {j}/{total_paginas}",
                    flush=True
                )
                ultimo_heartbeat = agora

            texto_extraido = pagina_atual.extract_text()

            if texto_extraido and texto_contem_todas_palavras_busca(texto_extraido):
                arquivo_contem_palavras = True
                break

    # Move se necessário
    if arquivo_contem_palavras:
        shutil.move(str(caminho_pdf), diretorio_destino / caminho_pdf.name)
        print(f"Movido: {caminho_pdf.name}", flush=True)

# Final
tempo_total = time.time() - inicio
print(f"\nFinalizado em {tempo_total:.2f} segundos")
