import sys
import re
import shutil
from pathlib import Path

import pymupdf

from PySide6.QtWidgets import QApplication, QFileDialog
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile


# ============================================================
# CONFIGURAÇÃO
# ============================================================

PASTA_APP = Path(__file__).parent


# ============================================================
# INICIALIZAÇÃO DA APLICAÇÃO
# ============================================================

app = QApplication(sys.argv)


# ============================================================
# CARREGAR INTERFACE
# ============================================================

arquivo_ui = QFile(str(PASTA_APP / "main_window.ui"))
arquivo_ui.open(QFile.ReadOnly)

loader = QUiLoader()
janela = loader.load(arquivo_ui)

arquivo_ui.close()


# Mantém a janela em tamanho fixo
janela.setFixedSize(750, 670)


# ============================================================
# VARIÁVEIS
# ============================================================

arquivos_selecionados = []

pasta_destino = ""


# ============================================================
# SELECIONAR PDFs
# ============================================================

def selecionar_pdfs():

    global arquivos_selecionados

    arquivos_selecionados, _ = QFileDialog.getOpenFileNames(
        janela,
        "Selecionar PDFs",
        "",
        "Arquivos PDF (*.pdf)"
    )

    # Limpa a lista visual
    janela.lstArquivos.clear()

    # Adiciona os PDFs selecionados
    for arquivo in arquivos_selecionados:

        nome_arquivo = Path(arquivo).name

        janela.lstArquivos.addItem(nome_arquivo)

    # Atualiza contador
    atualizar_contador()


# ============================================================
# ATUALIZAR CONTADOR DE SELEÇÃO
# ============================================================

def atualizar_contador():

    quantidade = len(janela.lstArquivos.selectedItems())

    # --------------------------------------------------------
    # Nenhum item selecionado
    # --------------------------------------------------------

    if quantidade == 0:

        if arquivos_selecionados:

            janela.lblInstrucao.setText(
                f"{len(arquivos_selecionados)} PDF(s) na lista."
            )

        else:

            janela.lblInstrucao.setText(
                "Nenhum PDF selecionado."
            )

        janela.btnLimpar.setText(
            "Limpar tudo"
        )

    # --------------------------------------------------------
    # Existem itens selecionados
    # --------------------------------------------------------

    else:

        janela.lblInstrucao.setText(
            f"{quantidade} PDF(s) selecionado(s)."
        )

        janela.btnLimpar.setText(
            "Remover selecionados"
        )


# ============================================================
# REMOVER / LIMPAR PDFs
# ============================================================

def limpar_selecao():

    global arquivos_selecionados

    # Pega os itens atualmente selecionados na lista
    itens_selecionados = janela.lstArquivos.selectedItems()

    # --------------------------------------------------------
    # NENHUM PDF SELECIONADO
    #
    # Nesse caso, limpa tudo.
    # --------------------------------------------------------

    if not itens_selecionados:

        arquivos_selecionados.clear()

        janela.lstArquivos.clear()

        janela.lblInstrucao.setText(
            "Nenhum PDF selecionado."
        )

        janela.btnLimpar.setText(
            "Limpar tudo"
        )

        return

    # --------------------------------------------------------
    # EXISTEM PDFs SELECIONADOS
    #
    # Remove somente os selecionados.
    # --------------------------------------------------------

    linhas = []

    for item in itens_selecionados:

        linha = janela.lstArquivos.row(item)

        linhas.append(linha)

    # Remove do último para o primeiro
    #
    # Isso é importante porque ao remover um item
    # os índices dos próximos mudam.

    linhas.sort(reverse=True)

    for linha in linhas:

        # Remove da interface
        janela.lstArquivos.takeItem(linha)

        # Remove da lista Python
        arquivos_selecionados.pop(linha)

    # Atualiza contador e botão
    atualizar_contador()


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

    documento = pymupdf.open(caminho_pdf)

    texto = ""

    for pagina in documento:

        texto += pagina.get_text()

    documento.close()


    # --------------------------------------------------------
    # Número da nota
    # --------------------------------------------------------

    numero = re.search(
        r"Número da Nota Fiscal\s+(\d+)",
        texto
    )


    # --------------------------------------------------------
    # Razão Social
    # --------------------------------------------------------

    tomador = re.search(
        r"Razão Social\s*:\s*(.+)",
        texto
    )


    # --------------------------------------------------------
    # Valor total
    # --------------------------------------------------------

    valor = re.search(
        r"Vl\.\s*Total dos Serviços.*?(R\$\s*[\d.]+,\d+)",
        texto,
        re.DOTALL
    )


    # --------------------------------------------------------
    # Verifica se encontrou tudo
    # --------------------------------------------------------

    if not numero:

        raise ValueError(
            "Número da Nota Fiscal não encontrado."
        )


    if not tomador:

        raise ValueError(
            "Razão Social não encontrada."
        )


    if not valor:

        raise ValueError(
            "Valor Total dos Serviços não encontrado."
        )


    # --------------------------------------------------------
    # Obtém os valores
    # --------------------------------------------------------

    numero_nota = numero.group(1)

    razao_social = tomador.group(1).strip()

    valor_total = valor.group(1).strip()


    return numero_nota, razao_social, valor_total


# ============================================================
# LIMPAR NOME DO ARQUIVO
# ============================================================

def nome_seguro(nome):

    caracteres_invalidos = r'[<>:"/\\|?*]'

    nome = re.sub(
        caracteres_invalidos,
        "-",
        nome
    )

    nome = re.sub(
        r"\s+",
        " ",
        nome
    )

    return nome.strip()


# ============================================================
# PROCESSAR PDFs
# ============================================================

def processar_pdfs():

    # --------------------------------------------------------
    # Verifica PDFs
    # --------------------------------------------------------

    if not arquivos_selecionados:

        janela.lblInstrucao.setText(
            "Selecione pelo menos um PDF antes de processar."
        )

        return


    # --------------------------------------------------------
    # Verifica pasta
    # --------------------------------------------------------

    if not pasta_destino:

        janela.lblInstrucao.setText(
            "Escolha uma pasta de destino antes de processar."
        )

        return


    # --------------------------------------------------------
    # Começa processamento
    # --------------------------------------------------------

    total = len(arquivos_selecionados)

    janela.lblInstrucao.setText(
        f"Processando {total} PDF(s)..."
    )


    print()
    print("=" * 60)
    print("INICIANDO PROCESSAMENTO")
    print("=" * 60)

    print(f"Pasta destino: {pasta_destino}")

    print()


    processados = 0
    erros = 0


    # --------------------------------------------------------
    # Processa cada PDF
    # --------------------------------------------------------

    for caminho_pdf in arquivos_selecionados:

        caminho_pdf = Path(caminho_pdf)

        print(
            f"Processando: {caminho_pdf.name}"
        )


        try:

            # ------------------------------------------------
            # Extrair dados
            # ------------------------------------------------

            numero, razao_social, valor = extrair_dados(
                caminho_pdf
            )


            print(
                f"  Número: {numero}"
            )

            print(
                f"  Razão Social: {razao_social}"
            )

            print(
                f"  Valor: {valor}"
            )


            # ------------------------------------------------
            # Montar novo nome
            # ------------------------------------------------

            novo_nome = (
                f"{numero}_ "
                f"{razao_social}_ "
                f"{valor}.pdf"
            )


            # ------------------------------------------------
            # Limpar caracteres inválidos
            # ------------------------------------------------

            novo_nome = nome_seguro(
                novo_nome
            )


            # ------------------------------------------------
            # Caminho final
            # ------------------------------------------------

            caminho_novo = (
                Path(pasta_destino) / novo_nome
            )


            # ------------------------------------------------
            # Evitar sobrescrever arquivo existente
            # ------------------------------------------------

            contador = 2

            nome_base = caminho_novo.stem

            while caminho_novo.exists():

                caminho_novo = (
                    Path(pasta_destino)
                    / f"{nome_base} ({contador}).pdf"
                )

                contador += 1


            # ------------------------------------------------
            # Copiar PDF para pasta destino
            # ------------------------------------------------

            shutil.copy2(
                caminho_pdf,
                caminho_novo
            )


            print(
                f"  OK → {caminho_novo.name}"
            )

            print()


            processados += 1


        except Exception as erro:

            print(
                f"  ERRO → {erro}"
            )

            print()

            erros += 1


    # ========================================================
    # RESULTADO
    # ========================================================

    print("=" * 60)
    print("PROCESSAMENTO FINALIZADO")
    print("=" * 60)

    print(
        f"Processados: {processados}"
    )

    print(
        f"Erros: {erros}"
    )

    print()


    if erros == 0:

        janela.lblInstrucao.setText(
            f"{processados} PDF(s) processado(s) com sucesso."
        )

    else:

        janela.lblInstrucao.setText(
            f"{processados} processado(s) e {erros} com erro."
        )


# ============================================================
# CONFIGURAÇÃO DA LISTA
# ============================================================

# Permite selecionar vários PDFs usando:
#
# Ctrl + clique
# Shift + clique
#
# Também permite deselecionar individualmente.

janela.lstArquivos.setSelectionMode(
    janela.lstArquivos.SelectionMode.ExtendedSelection
)


# ============================================================
# CONECTAR EVENTOS
# ============================================================

janela.lstArquivos.itemSelectionChanged.connect(
    atualizar_contador
)


janela.btnSelecionar.clicked.connect(
    selecionar_pdfs
)


janela.btnLimpar.clicked.connect(
    limpar_selecao
)


janela.btnEscolherPasta.clicked.connect(
    escolher_pasta
)


janela.btnProcessar.clicked.connect(
    processar_pdfs
)


# ============================================================
# INICIAR JANELA
# ============================================================

janela.show()

sys.exit(app.exec())