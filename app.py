from __future__ import annotations

from email.parser import BytesParser
from email.policy import default
from http.server import SimpleHTTPRequestHandler, ThreadingHTTPServer
from io import BytesIO
from pathlib import Path
import json
import re
import uuid
import zipfile

import pymupdf


PASTA_APP = Path(__file__).parent
ARQUIVOS_ZIP: dict[str, bytes] = {}
TAMANHO_MAXIMO = 100 * 1024 * 1024  # 100 MB por envio


def nome_seguro(nome: str) -> str:
    """Remove caracteres que não podem fazer parte de nomes no Windows."""
    nome = re.sub(r'[<>:"/\\|?*]', '-', nome)
    nome = re.sub(r'\s+', ' ', nome).strip().rstrip('.')
    return nome[:180]


def extrair_dados(conteudo: bytes) -> tuple[str, str, str]:
    documento = pymupdf.open(stream=conteudo, filetype="pdf")
    texto = "".join(pagina.get_text() for pagina in documento)
    documento.close()

    numero = re.search(r"Número da Nota Fiscal\s+(\d+)", texto)
    tomador = re.search(r"Razão Social\s*:\s*(.+)", texto)
    valor = re.search(r"Vl\. Total dos Serviços.*?(R\$\s*[\d.]+,\d+)", texto, re.DOTALL)

    if not (numero and tomador and valor):
        raise ValueError("Não encontrei os três campos necessários nesta NFS-e.")

    return numero.group(1), tomador.group(1).strip(), "R$ " + valor.group(1).replace("R$", "").strip()


def nome_unico(nome: str, usados: set[str]) -> str:
    candidato = nome
    contador = 2
    while candidato.lower() in usados:
        candidato = f"{nome[:-4]} ({contador}).pdf"
        contador += 1
    usados.add(candidato.lower())
    return candidato


class Aplicacao(SimpleHTTPRequestHandler):
    def __init__(self, *argumentos, **opcoes):
        super().__init__(*argumentos, directory=str(PASTA_APP), **opcoes)

    def log_message(self, formato: str, *argumentos: object) -> None:
        print("[web] " + formato % argumentos)

    def do_GET(self) -> None:
        if self.path == "/":
            self.path = "/index.html"
            return super().do_GET()

        if self.path.startswith("/download/"):
            identificador = self.path.rsplit("/", 1)[-1]
            arquivo_zip = ARQUIVOS_ZIP.pop(identificador, None)
            if arquivo_zip is None:
                self.send_error(404, "Este ZIP não está mais disponível. Processe os PDFs novamente.")
                return

            self.send_response(200)
            self.send_header("Content-Type", "application/zip")
            self.send_header("Content-Disposition", "attachment; filename=notas-renomeadas.zip")
            self.send_header("Content-Length", str(len(arquivo_zip)))
            self.end_headers()
            self.wfile.write(arquivo_zip)
            return

        return super().do_GET()

    def do_POST(self) -> None:
        if self.path != "/processar":
            self.send_error(404)
            return

        tamanho = int(self.headers.get("Content-Length", "0"))
        if tamanho > TAMANHO_MAXIMO:
            return self.responder_json({"erro": "Os arquivos ultrapassam o limite de 100 MB."}, 413)

        corpo = self.rfile.read(tamanho)
        tipo = self.headers.get("Content-Type", "")
        mensagem = BytesParser(policy=default).parsebytes(
            f"Content-Type: {tipo}\r\nMIME-Version: 1.0\r\n\r\n".encode() + corpo
        )

        resultados = []
        usados: set[str] = set()
        saida_zip = BytesIO()

        with zipfile.ZipFile(saida_zip, "w", zipfile.ZIP_DEFLATED) as arquivo_zip:
            for parte in mensagem.iter_attachments():
                nome_original = parte.get_filename() or "arquivo.pdf"
                conteudo = parte.get_payload(decode=True) or b""

                if not nome_original.lower().endswith(".pdf"):
                    resultados.append({"original": nome_original, "status": "Ignorado", "novo": "Não é PDF"})
                    continue

                try:
                    numero, tomador, valor = extrair_dados(conteudo)
                    novo_nome = nome_seguro(f"{numero}_ {tomador}_ {valor}.pdf")
                    novo_nome = nome_unico(novo_nome, usados)
                    arquivo_zip.writestr(novo_nome, conteudo)
                    resultados.append({"original": nome_original, "status": "OK", "novo": novo_nome})
                except Exception as erro:
                    resultados.append({"original": nome_original, "status": "Erro", "novo": str(erro)})

        if not any(item["status"] == "OK" for item in resultados):
            return self.responder_json({"resultados": resultados, "erro": "Nenhum PDF pôde ser processado."}, 400)

        identificador = uuid.uuid4().hex
        ARQUIVOS_ZIP[identificador] = saida_zip.getvalue()
        self.responder_json({"resultados": resultados, "download": f"/download/{identificador}"})

    def responder_json(self, dados: dict, status: int = 200) -> None:
        resposta = json.dumps(dados, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(resposta)))
        self.end_headers()
        self.wfile.write(resposta)


if __name__ == "__main__":
    print("\nAbra no navegador: http://localhost:8001")
    print("Para parar o programa, pressione Ctrl + C neste terminal.\n")
    servidor = ThreadingHTTPServer(("localhost", 8001), Aplicacao)
    servidor.serve_forever()
