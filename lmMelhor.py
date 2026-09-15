import sys
import ollama
import time
from pathlib import Path
from pypdf import PdfReader
import math
from collections import Counter
import re

inicio = time.perf_counter()

class BuscadorBM25:
    """Implementação simples do algoritmo de busca BM25 para ranquear textos."""
    def __init__(self):
        self.corpus = []
        self.doc_lengths = []
        self.doc_freqs = []
        self.idf = {}
        self.avgdl = 0
        self.k1 = 1.5
        self.b = 0.75

    def _tokenizar(self, texto):
        return re.findall(r'\w+', texto.lower())

    def adicionar_documentos(self, documentos):
        self.corpus.extend(documentos)
        self._construir_indice()

    def _construir_indice(self):
        nd = len(self.corpus)
        if nd == 0:
            return
        
        self.doc_lengths = []
        self.doc_freqs = []
        self.idf = {}
        num_tokens_total = 0
        
        for doc in self.corpus:
            tokens = self._tokenizar(doc)
            self.doc_lengths.append(len(tokens))
            num_tokens_total += len(tokens)
            
            frequencias = Counter(tokens)
            self.doc_freqs.append(frequencias)
            
            for palavra in frequencias:
                self.idf[palavra] = self.idf.get(palavra, 0) + 1

        self.avgdl = num_tokens_total / nd

        for palavra, freq in self.idf.items():
            self.idf[palavra] = math.log((nd - freq + 0.5) / (freq + 0.5) + 1)

    def buscar_top_k(self, consulta, k=5):
        tokens = self._tokenizar(consulta)
        scores = [0] * len(self.corpus)
        for i in range(len(self.corpus)):
            score = 0
            for token in tokens:
                if token in self.doc_freqs[i]:
                    freq = self.doc_freqs[i][token]
                    idf = self.idf.get(token, 0)
                    numerador = freq * (self.k1 + 1)
                    denominador = freq + self.k1 * (1 - self.b + self.b * self.doc_lengths[i] / (self.avgdl or 1))
                    score += idf * (numerador / denominador)
            scores[i] = score
        
        indices_top = sorted(range(len(scores)), key=lambda i: scores[i], reverse=True)[:k]
        return [self.corpus[i] for i in indices_top if scores[i] > 0]


def extrair_chunks_pdf(caminho: str) -> list:
    """Lê um PDF e retorna uma lista de blocos de texto (chunks)."""
    chunks = []
    try:
        leitor = PdfReader(caminho)
        for num_pag, pagina in enumerate(leitor.pages):
            texto = pagina.extract_text() or ""
            pedacos = [p.strip() for p in texto.split('\n\n') if p.strip()]
            for pedaco in pedacos:
                chunks.append(f"[Arquivo: {Path(caminho).name} | Pág: {num_pag+1}]\n{pedaco}")
    except Exception as e:
        print(f"Erro ao ler {caminho}: {e}")
    return chunks

def carregar_contexto_multiplos(caminhos: list) -> BuscadorBM25:
    """Extrai texto de todos os PDFs e indexa usando BM25."""
    buscador = BuscadorBM25()
    todos_chunks = []
    print("Processando e indexando PDFs...")
    for caminho in caminhos:
        chunks = extrair_chunks_pdf(caminho)
        todos_chunks.extend(chunks)
    
    buscador.adicionar_documentos(todos_chunks)
    print(f"Indexação concluída: {len(todos_chunks)} blocos de texto extraídos.")
    return buscador

def encontrar_pdfs(entradas: list) -> list:
    caminhos = []
    for entrada in entradas:
        caminho = Path(entrada)
        if caminho.is_dir():
            caminhos.extend(sorted(caminho.rglob("*.pdf")))
        elif caminho.suffix.lower() == ".pdf":
            caminhos.append(caminho)
        else:
            print(f"Aviso: '{entrada}' não é um PDF e será ignorado.")
    return [str(caminho) for caminho in caminhos]

def responder_pergunta(pergunta: str, buscador: BuscadorBM25, modelo: str = "llama3") -> str:
    """Envia a pergunta + os trechos mais relevantes (RAG) para o Ollama."""
    trechos_relevantes = buscador.buscar_top_k(pergunta, k=5)
    
    if not trechos_relevantes:
        return "Não encontrei nenhuma informação relevante nos PDFs para responder a essa pergunta."
    
    contexto = "\n\n---\n\n".join(trechos_relevantes)
    
    prompt = f"""
Você é um assistente especialista encarregado de responder perguntas e encontrar a melhor receita com base exclusivamente nos trechos de documentos fornecidos.

Trechos relevantes encontrados nos PDFs:
{contexto}

Pergunta: {pergunta}

Responda de forma clara, objetiva e completa, apresentando a melhor resposta e a receita (se aplicável), usando APENAS as informações presentes acima. Cite o nome do arquivo se possível. Se a resposta não estiver nos trechos, diga que não encontrou a informação.
""".strip()
    
    try:
        resposta = ollama.chat(
            model=modelo,
            messages=[{"role": "user", "content": prompt}]
        )
        return resposta["message"]["content"]
    except Exception as e:
        return f"Erro ao chamar o Ollama: {e}"

def main():
    if len(sys.argv) < 2:
        print("Uso: python3 llm.py arquivo1.pdf [arquivo2.pdf ...]")
        sys.exit(1)

    arquivos = encontrar_pdfs(sys.argv[1:])
    if not arquivos:
        print("Nenhum PDF encontrado.")
        sys.exit(1)

    buscador = carregar_contexto_multiplos(arquivos)

    print(f"\nChatbot RAG carregado com {len(arquivos)} PDF(s).")
    print("O sistema buscará as melhores correspondências antes de gerar a resposta.")
    print("Digite 'sair' para encerrar.\n")

    while True:
        try:
            pergunta = input("Você: ").strip()
        except (KeyboardInterrupt, EOFError):
            print("\nEncerrando...")
            break
            
        if pergunta.lower() in ("sair", "exit"):
            print("Encerrando...")
            break
        if not pergunta:
            continue

        tempo_inicio_resp = time.perf_counter()
        resposta = responder_pergunta(pergunta, buscador)
        tempo_fim_resp = time.perf_counter()
        
        if resposta:
            print(f"\nBot: {resposta}\n")
            print(f"[Tempo de resposta: {(tempo_fim_resp-tempo_inicio_resp):.2f}s]\n")


if __name__ == "__main__":
    main()