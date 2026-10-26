
import sys
import re
import shutil
from pathlib import Path

import pymupdf

from PySide6.QtWidgets import QApplication, QFileDialog
from PySide6.QtGui import QIcon, QColor
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QEvent, QObject, Qt, QTimer


# ============================================================
# CONFIGURAÇÃO DOS ARQUIVOS
# ============================================================

if getattr(sys, "frozen", False):
    PASTA_APP = Path(sys._MEIPASS)
else:
    PASTA_APP = Path(__file__).resolve().parent

CAMINHO_ICONE = PASTA_APP / "veraz.ico"
CAMINHO_UI = PASTA_APP / "main_window.ui"


# ============================================================
# INICIALIZAÇÃO DA APLICAÇÃO
# ============================================================

app = QApplication(sys.argv)

if CAMINHO_ICONE.exists():
    app.setWindowIcon(QIcon(str(CAMINHO_ICONE)))


# ============================================================
# CARREGAR INTERFACE
# ============================================================

arquivo_ui = QFile(str(CAMINHO_UI))

if not arquivo_ui.open(QFile.OpenModeFlag.ReadOnly):
    print(f"Não foi possível abrir a interface: {CAMINHO_UI}")
    sys.exit(1)

loader = QUiLoader()
janela = loader.load(arquivo_ui)
arquivo_ui.close()

if janela is None:
    print("Erro ao carregar main_window.ui")
    sys.exit(1)

janela.setFixedSize(750, 670)

if CAMINHO_ICONE.exists():
    janela.setWindowIcon(QIcon(str(CAMINHO_ICONE)))


# ============================================================
# VARIÁVEIS
# ============================================================

arquivos_selecionados = []
pasta_destino = ""


# ============================================================
# RENUMERAR PDFs DA LISTA
# ============================================================

def renumerar_lista():
    for indice in range(janela.lstArquivos.count()):
        item = janela.lstArquivos.item(indice)
        nome = item.text()

        nome = re.sub(r"^\d+\.\s*", "", nome)

        item.setText(f"{indice + 1}. {nome}")


# ============================================================
# ATUALIZAR CONTADOR DE SELEÇÃO
# ============================================================

def atualizar_contador():
    quantidade_selecionados = len(
        janela.lstArquivos.selectedItems()
    )
    quantidade_total = len(arquivos_selecionados)

    if quantidade_selecionados == 0:
        if quantidade_total == 0:
            janela.lblInstrucao.setText("Nenhum PDF na lista.")
        else:
            janela.lblInstrucao.setText(
                f"{quantidade_total} PDF(s) na lista."
            )

        janela.btnLimpar.setText("Limpar tudo")

    else:
        janela.lblInstrucao.setText(
            f"{quantidade_selecionados} PDF(s) selecionado(s) "
            f"de {quantidade_total}."
        )
        janela.btnLimpar.setText("Remover selecionados")


# ============================================================
# SELECIONAR PDFs
# ============================================================

def selecionar_pdfs():
    novos_arquivos, _ = QFileDialog.getOpenFileNames(
        janela,
        "Selecionar PDFs",
        "",
        "Arquivos PDF (*.pdf)"
    )

    if not novos_arquivos:
        return

    arquivos_existentes = set(arquivos_selecionados)

    for arquivo in novos_arquivos:
        if arquivo in arquivos_existentes:
            continue

        arquivos_selecionados.append(arquivo)
        arquivos_existentes.add(arquivo)

        nome_arquivo = Path(arquivo).name
        janela.lstArquivos.addItem(nome_arquivo)

    renumerar_lista()
    atualizar_contador()


# ============================================================
# REMOVER / LIMPAR PDFs
# ============================================================

def limpar_selecao():
    itens_selecionados = janela.lstArquivos.selectedItems()

    if not itens_selecionados:
        arquivos_selecionados.clear()
        janela.lstArquivos.clear()
        atualizar_contador()
        return

    linhas = sorted(
        [janela.lstArquivos.row(item) for item in itens_selecionados],
        reverse=True
    )

    for linha in linhas:
        janela.lstArquivos.takeItem(linha)
        arquivos_selecionados.pop(linha)

    renumerar_lista()
    atualizar_contador()


# ============================================================
# DESELECIONAR AO CLICAR FORA DA LISTA
# ============================================================

class FiltroClique(QObject):

    def eventFilter(self, objeto, evento):
        if evento.type() != QEvent.Type.MouseButtonPress:
            return False

        if evento.button() != Qt.MouseButton.LeftButton:
            return False

        posicao_global = evento.globalPosition().toPoint()

        widgets_que_preservam_selecao = [
            janela.lstArquivos,
            janela.btnLimpar,
            janela.btnSelecionar,
            janela.btnProcessar,
            janela.btnEscolherPasta,
        ]

        for widget in widgets_que_preservam_selecao:
            posicao_widget = widget.mapFromGlobal(posicao_global)

            if widget.rect().contains(posicao_widget):
                return False

        janela.lstArquivos.clearSelection()
        atualizar_contador()

        return False


# ============================================================
# ESCOLHER PASTA DE DESTINO
# ============================================================

def escolher_pasta():
    global pasta_destino

    pasta = QFileDialog.getExistingDirectory(
        janela,
        "Selecionar pasta onde os PDFs serão salvos"
    )

    if pasta:
        pasta_destino = pasta
        janela.txtPastaDestino.setText(pasta)


# ============================================================
# EXTRAIR DADOS DO PDF
# ============================================================


def extrair_dados(caminho_pdf):
    documento = pymupdf.open(str(caminho_pdf))

    try:
        texto = "\n".join(
            pagina.get_text()
            for pagina in documento
        )
    finally:
        documento.close()

    # MODELO ANTIGO: número da nota
    numero = re.search(
        r"Número da Nota Fiscal\s*:?\s*(\d+)",
        texto,
        re.IGNORECASE
    )

    # MODELO NOVO: número da NFS-e
    if not numero:
        numero = re.search(
            r"NÚMERO DA NFS-E\s*:?\s*(\d+)",
            texto,
            re.IGNORECASE
        )

    # MODELO ANTIGO: razão social do tomador
    tomador = re.search(
        r"Razão Social\s*\*?\s*:\s*(.+)",
        texto,
        re.IGNORECASE
    )

    # MODELO NOVO: nome empresarial do tomador
    if not tomador:
        inicio = re.search(
            r"TOMADOR\s*/\s*ADQUIRENTE",
            texto,
            re.IGNORECASE
        )

        if inicio:
            secao_tomador = texto[inicio.end():]

            # Limita a busca à seção do tomador.
            fim = re.search(
                r"SERVIÇO PRESTADO",
                secao_tomador,
                re.IGNORECASE
            )

            if fim:
                secao_tomador = secao_tomador[:fim.start()]

            linhas = secao_tomador.splitlines()

            for indice, linha in enumerate(linhas):
                if re.search(
                    r"NOME\s*/\s*NOME EMPRESARIAL",
                    linha,
                    re.IGNORECASE
                ):
                    for proxima_linha in linhas[indice + 1:]:
                        nome = proxima_linha.strip()

                        if nome:
                            tomador = re.match(r"(.+)", nome)
                            break

                    break

    # MODELO ANTIGO: valor total dos serviços
    valor = re.search(
        r"Vl\.?\s*Total dos Serviços.*?"
        r"(R\$\s*[\d.]+,\d{2})",
        texto,
        re.IGNORECASE | re.DOTALL
    )

    # MODELO NOVO: valor da operação/serviço
    if not valor:
        valor = re.search(
            r"VALOR DA OPERAÇÃO\s*/\s*SERVIÇO.*?"
            r"(R\$\s*[\d.]+,\d{2})",
            texto,
            re.IGNORECASE | re.DOTALL
        )

    if not numero:
        raise ValueError(
            "Número da nota fiscal não encontrado."
        )

    if not tomador:
        raise ValueError(
            "Nome do tomador não encontrado."
        )

    if not valor:
        raise ValueError(
            "Valor da nota fiscal não encontrado."
        )

    numero_nota = numero.group(1).strip()
    razao_social = tomador.group(1).strip()
    valor_total = valor.group(1).strip()

    razao_social = razao_social.splitlines()[0].strip()

    return numero_nota, razao_social, valor_total



# ============================================================
# LIMPAR NOME DO ARQUIVO
# ============================================================

def nome_seguro(nome):
    caracteres_invalidos = r'[<>:"/\\|?*]'

    nome = re.sub(caracteres_invalidos, "-", nome)
    nome = re.sub(r"\s+", " ", nome)

    return nome.strip().rstrip(".")


# ============================================================
# CRIAR IDENTIFICADOR DA NOTA
# ============================================================

def criar_chave_nota(numero, razao_social, valor):
    return (
        numero.strip().upper(),
        razao_social.strip().upper(),
        valor.strip().upper()
    )


# ============================================================
# VERIFICAR SE A NOTA JÁ EXISTE NA PASTA
# ============================================================

def nota_ja_existe_na_pasta(numero, razao_social, valor):
    nome_base = nome_seguro(
        f"{numero}_{razao_social}_{valor}"
    )

    pasta = Path(pasta_destino)

    arquivo_original = pasta / f"{nome_base}.pdf"

    if arquivo_original.exists():
        return True

    padrao = re.compile(
        rf"^{re.escape(nome_base)} \(\d+\)\.pdf$",
        re.IGNORECASE
    )

    for arquivo in pasta.iterdir():
        if arquivo.is_file() and padrao.match(arquivo.name):
            return True

    return False


# ============================================================
# PROCESSAR PDFs
# ============================================================

def processar_pdfs():
    if not arquivos_selecionados:
        janela.lblInstrucao.setText(
            "Selecione pelo menos um PDF antes de processar."
        )
        return

    if not pasta_destino:
        janela.lblInstrucao.setText(
            "Escolha uma pasta de destino antes de processar."
        )
        return

    pasta = Path(pasta_destino)

    if not pasta.is_dir():
        janela.lblInstrucao.setText(
            "A pasta de destino não existe ou não está acessível."
        )
        return

    total = len(arquivos_selecionados)

    janela.lblInstrucao.setText(
        f"Processando {total} PDF(s)..."
    )

    print("\n" + "=" * 60)
    print("INICIANDO PROCESSAMENTO")
    print("=" * 60)
    print(f"Pasta destino: {pasta_destino}\n")

    processados = 0
    repetidos = 0
    erros = 0

    itens_repetidos = []
    chaves_desta_execucao = set()

    for indice, caminho_pdf in enumerate(arquivos_selecionados):
        caminho_pdf = Path(caminho_pdf)

        print(f"Processando: {caminho_pdf.name}")

        try:
            numero, razao_social, valor = extrair_dados(caminho_pdf)

            print(f"  Número: {numero}")
            print(f"  Razão Social: {razao_social}")
            print(f"  Valor: {valor}")

            chave_nota = criar_chave_nota(
                numero,
                razao_social,
                valor
            )

            if chave_nota in chaves_desta_execucao:
                print("  REPETIDO: nota duplicada nesta seleção.")
                repetidos += 1
                item = janela.lstArquivos.item(indice)

                if item is not None:
                    itens_repetidos.append(item)

                continue

            if nota_ja_existe_na_pasta(
                numero,
                razao_social,
                valor
            ):
                print("  REPETIDO: arquivo já existe na pasta.")
                repetidos += 1
                item = janela.lstArquivos.item(indice)

                if item is not None:
                    itens_repetidos.append(item)

                continue

            chaves_desta_execucao.add(chave_nota)

            novo_nome = nome_seguro(
                f"{numero}_{razao_social}_{valor}.pdf"
            )

            caminho_novo = pasta / novo_nome
            contador = 2
            nome_base = caminho_novo.stem

            while caminho_novo.exists():
                caminho_novo = pasta / f"{nome_base} ({contador}).pdf"
                contador += 1

            shutil.copy2(caminho_pdf, caminho_novo)

            print(f"  OK: {caminho_novo.name}\n")
            processados += 1

        except Exception as erro:
            print(f"  ERRO: {erro}\n")
            erros += 1

    # Destaca os PDFs repetidos na lista.
    for item in itens_repetidos:
        item.setForeground(QColor("#D32F2F"))
        item.setBackground(QColor("#FFE5E5"))

    # Mensagem final.
    mensagem = (
        f"{processados} PDF(s) processado(s) com sucesso."
    )

    if repetidos:
        mensagem += (
            f"\n{repetidos} PDF(s) repetido(s) não foram copiados."
        )

    if erros:
        mensagem += f"\n{erros} PDF(s) apresentaram erro."

    janela.lblInstrucao.setText(mensagem)

    # Limpa a lista após 5 segundos.
    def limpar_lista_depois():
        arquivos_selecionados.clear()
        janela.lstArquivos.clear()
        atualizar_contador()

    QTimer.singleShot(5000, limpar_lista_depois)

    print("=" * 60)
    print("PROCESSAMENTO FINALIZADO")
    print("=" * 60)
    print(f"Processados: {processados}")
    print(f"Repetidos: {repetidos}")
    print(f"Erros: {erros}\n")


# ============================================================
# CONFIGURAR A LISTA
# ============================================================

janela.lstArquivos.setSelectionMode(
    janela.lstArquivos.SelectionMode.ExtendedSelection
)

janela.lstArquivos.itemSelectionChanged.connect(
    atualizar_contador
)


# ============================================================
# CONECTAR OS BOTÕES
# ============================================================

janela.btnSelecionar.clicked.connect(selecionar_pdfs)
janela.btnLimpar.clicked.connect(limpar_selecao)
janela.btnEscolherPasta.clicked.connect(escolher_pasta)
janela.btnProcessar.clicked.connect(processar_pdfs)


# ============================================================
# ATIVAR FILTRO DE CLIQUES
# ============================================================

filtro_clique = FiltroClique()
app.installEventFilter(filtro_clique)


# ============================================================
# INICIAR A JANELA
# ============================================================

janela.show()
sys.exit(app.exec())
