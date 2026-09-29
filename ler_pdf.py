from pathlib import Path
import re
import pymupdf

pasta_do_projeto = Path(__file__).parent
caminho_pdf = pasta_do_projeto / "pdfs" / "exemplo.pdf"

documento = pymupdf.open(caminho_pdf)

texto = ""

for pagina in documento:
    texto += pagina.get_text()

documento.close()

numero_nota = re.search(r"Número da Nota Fiscal\s+(\d+)", texto).group(1)
tomador = re.search(r"Razão Social\s*:\s*(.+)", texto).group(1).strip()
valor_total = re.search(r"Vl\. Total dos Serviços.*?(R\$ [\d.]+,\d+)", texto, re.DOTALL).group(1)
nome_novo = f"{numero_nota}_ {tomador}_ {valor_total}.pdf"
novo_caminho = caminho_pdf.with_name(nome_novo)

if novo_caminho.exists():
    print("Já existe um arquivo com esse nome. Nada foi alterado.")
else:
    caminho_pdf.rename(novo_caminho)
    print("Arquivo renomeado com sucesso!")


print("Novo nome:", nome_novo)
print("Número da nota:", numero_nota)
print("Tomador:", tomador)
print("Valor total:", valor_total)