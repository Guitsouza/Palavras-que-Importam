from fpdf import FPDF
import os

# ---------------- CONFIGURAÇÕES ----------------

ARQUIVO_TXT = "texto/receitas_geradas.txt"
PASTA_SAIDA = "receitas"

# ------------------------------------------------

# cria pasta caso não exista
os.makedirs(PASTA_SAIDA, exist_ok=True)

# abre o arquivo txt
with open(ARQUIVO_TXT, "r", encoding="utf-8") as arquivo:
    receitas = [linha.strip() for linha in arquivo if linha.strip()]

# quantidade de receitas por PDF
RECEITAS_POR_PDF = 50

# contador de PDFs
numero_pdf = 1

# percorre receitas em blocos de 50
for inicio in range(0, len(receitas), RECEITAS_POR_PDF):

    # cria novo PDF
    pdf = FPDF()
    pdf.set_auto_page_break(auto=True, margin=15)

    pdf.add_page()

    # fonte padrão segura
    pdf.set_font("helvetica", size=12)

    pdf.ln(5)

    # pega bloco atual de receitas
    bloco_receitas = receitas[inicio:inicio + RECEITAS_POR_PDF]

    # escreve receitas
    for receita in bloco_receitas:

        texto_intro = (
            "Ao longo do tempo, receitas foram adaptadas, reinventadas e "
            "compartilhadas entre famílias, amigos e comunidades, preservando "
            "tradições e, ao mesmo tempo, abrindo espaço para novas interpretações. "
            "Algumas preparações remetem ao conforto da comida caseira; outras "
            "despertam curiosidade por ingredientes diferentes, técnicas variadas e "
            "apresentações mais elaboradas. Independentemente do estilo ou da "
            "complexidade, toda receita carrega consigo a possibilidade de transformar "
            "um simples momento em algo memorável.\n\n"

            "Além disso, cozinhar permite explorar aromas, texturas e sabores de "
            "maneira criativa, incentivando experimentações e adaptações conforme o "
            "gosto de cada pessoa. Pequenas mudanças podem trazer resultados "
            "surpreendentes, tornando cada preparo único. O mais importante não é "
            "apenas seguir instruções, mas aproveitar a experiência, observar os "
            "detalhes do processo e descobrir o prazer presente em cada etapa da "
            "preparação.\n\n"

            "Em um livro de receitas, cada página representa uma nova oportunidade "
            "de experimentar, aprender e compartilhar. Algumas receitas são rápidas "
            "e práticas para o cotidiano; outras pedem mais tempo e dedicação, sendo "
            "perfeitas para ocasiões especiais. Todas, porém, têm algo em comum: "
            "a capacidade de reunir pessoas e criar lembranças marcadas pelo sabor.\n\n"

            "Com isso em mente, vale lembrar que a cozinha é um espaço aberto à "
            "criatividade e à descoberta. Não existe apenas uma maneira correta de "
            "preparar um prato, e muitas vezes os melhores resultados surgem justamente "
            "das adaptações feitas ao longo do caminho. Seja para cozinheiros "
            "experientes ou para quem está começando, o importante é sentir-se à "
            "vontade para testar, modificar e aproveitar cada etapa do preparo.\n\n"

            "E esta receita é assim:"
        )

        pdf.multi_cell(180, 8, texto_intro)

        pdf.ln(4)

        # escreve receita
        pdf.multi_cell(180, 8, receita)

        pdf.ln(6)

    # nome do arquivo
    nome_pdf = f"{PASTA_SAIDA}/receitas_{numero_pdf}.pdf"

    # salva PDF
    pdf.output(nome_pdf)

    print(f"{nome_pdf} criado com sucesso!")

    numero_pdf += 1