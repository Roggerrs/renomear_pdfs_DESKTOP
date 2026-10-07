import sys
import re
import shutil
from pathlib import Path

import pymupdf

from PySide6.QtWidgets import QApplication, QFileDialog
from PySide6.QtUiTools import QUiLoader
from PySide6.QtCore import QFile, QEvent, QObject, Qt, QTimer
from PySide6.QtGui import QColor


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

arquivo_ui = QFile(
    str(PASTA_APP / "main_window.ui")
)

arquivo_ui.open(QFile.ReadOnly)

loader = QUiLoader()

janela = loader.load(arquivo_ui)

arquivo_ui.close()


if janela is None:

    print("Erro ao carregar main_window.ui")

    sys.exit(1)


# Mantém a janela em tamanho fixo
janela.setFixedSize(750, 670)


# ============================================================
# VARIÁVEIS
# ============================================================

arquivos_selecionados = []

pasta_destino = ""


# ============================================================
# RENUMERAR PDFs DA LISTA
# ============================================================

def renumerar_lista():

    for indice in range(
        janela.lstArquivos.count()
    ):

        item = janela.lstArquivos.item(
            indice
        )

        # Nome atual
        nome = item.text()

        # Remove uma numeração anterior, caso exista
        nome = re.sub(
            r"^\d+\.\s",
            "",
            nome
        )

        # Coloca a nova numeração
        item.setText(
            f"{indice + 1}. {nome}"
        )


# ============================================================
# ATUALIZAR CONTADOR DE SELEÇÃO
# ============================================================

def atualizar_contador():

    quantidade_selecionados = len(
        janela.lstArquivos.selectedItems()
    )

    quantidade_total = len(
        arquivos_selecionados
    )

    # --------------------------------------------------------
    # NENHUM PDF SELECIONADO
    # --------------------------------------------------------

    if quantidade_selecionados == 0:

        if quantidade_total == 0:

            janela.lblInstrucao.setText(
                "Nenhum PDF na lista."
            )

        else:

            janela.lblInstrucao.setText(
                f"{quantidade_total} PDF(s) na lista."
            )

        janela.btnLimpar.setText(
            "Limpar tudo"
        )

    # --------------------------------------------------------
    # EXISTEM PDFs SELECIONADOS
    # --------------------------------------------------------

    else:

        janela.lblInstrucao.setText(
            f"{quantidade_selecionados} PDF(s) selecionado(s) "
            f"de {quantidade_total}."
        )

        janela.btnLimpar.setText(
            "Remover selecionados"
        )


# ============================================================
# SELECIONAR PDFs
# ============================================================

def selecionar_pdfs():

    global arquivos_selecionados

    novos_arquivos, _ = QFileDialog.getOpenFileNames(
        janela,
        "Selecionar PDFs",
        "",
        "Arquivos PDF (*.pdf)"
    )

    # Usuário cancelou
    if not novos_arquivos:

        return

    # Guarda os arquivos que já estão na lista
    arquivos_existentes = set(
        arquivos_selecionados
    )

    # --------------------------------------------------------
    # ADICIONAR NOVOS PDFs
    # --------------------------------------------------------

    for arquivo in novos_arquivos:

        # Evita adicionar o mesmo PDF duas vezes
        if arquivo in arquivos_existentes:

            continue

        # Adiciona na lista Python
        arquivos_selecionados.append(
            arquivo
        )

        # Guarda como existente
        arquivos_existentes.add(
            arquivo
        )

        # Adiciona visualmente no QListWidget
        nome_arquivo = Path(arquivo).name

        janela.lstArquivos.addItem(
            nome_arquivo
        )

    # --------------------------------------------------------
    # RENUMERAR
    # --------------------------------------------------------

    renumerar_lista()

    # --------------------------------------------------------
    # ATUALIZAR CONTADOR
    # --------------------------------------------------------

    atualizar_contador()


# ============================================================
# REMOVER / LIMPAR PDFs
# ============================================================

def limpar_selecao():

    global arquivos_selecionados

    # Pega os itens atualmente selecionados
    itens_selecionados = (
        janela.lstArquivos.selectedItems()
    )

    # ========================================================
    # NENHUM PDF SELECIONADO
    # ========================================================

    # Se não houver seleção,
    # limpa todos os PDFs.
    if not itens_selecionados:

        arquivos_selecionados.clear()

        janela.lstArquivos.clear()

        janela.lblInstrucao.setText(
            "Nenhum PDF na lista."
        )

        janela.btnLimpar.setText(
            "Limpar tudo"
        )

        return

    # ========================================================
    # EXISTEM PDFs SELECIONADOS
    # ========================================================

    linhas = []

    for item in itens_selecionados:

        linha = janela.lstArquivos.row(
            item
        )

        linhas.append(
            linha
        )

    # Remove de trás para frente
    linhas.sort(
        reverse=True
    )

    for linha in linhas:

        # Remove da interface
        janela.lstArquivos.takeItem(
            linha
        )

        # Remove da lista Python
        arquivos_selecionados.pop(
            linha
        )

    # --------------------------------------------------------
    # RENUMERAR PDFs RESTANTES
    # --------------------------------------------------------

    renumerar_lista()

    # --------------------------------------------------------
    # ATUALIZAR CONTADOR
    # --------------------------------------------------------

    atualizar_contador()


# ============================================================
# DESELECIONAR AO CLICAR FORA DA LISTA
# ============================================================

class FiltroClique(QObject):

    def eventFilter(
        self,
        objeto,
        evento
    ):

        # Verifica se foi clique do mouse
        if evento.type() == QEvent.MouseButtonPress:

            # Verifica se foi botão esquerdo
            if evento.button() == Qt.LeftButton:

                # Posição do clique na tela
                posicao_global = (
                    evento.globalPosition().toPoint()
                )

                # ====================================================
                # VERIFICA SE CLICOU DENTRO DA LISTA
                # ====================================================

                posicao_lista = (
                    janela.lstArquivos.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.lstArquivos.rect().contains(
                    posicao_lista
                ):

                    return False

                # ====================================================
                # BOTÃO LIMPAR
                # ====================================================

                posicao_limpar = (
                    janela.btnLimpar.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnLimpar.rect().contains(
                    posicao_limpar
                ):

                    return False

                # ====================================================
                # BOTÃO SELECIONAR
                # ====================================================

                posicao_selecionar = (
                    janela.btnSelecionar.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnSelecionar.rect().contains(
                    posicao_selecionar
                ):

                    return False

                # ====================================================
                # BOTÃO PROCESSAR
                # ====================================================

                posicao_processar = (
                    janela.btnProcessar.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnProcessar.rect().contains(
                    posicao_processar
                ):

                    return False

                # ====================================================
                # BOTÃO ESCOLHER PASTA
                # ====================================================

                posicao_pasta = (
                    janela.btnEscolherPasta.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnEscolherPasta.rect().contains(
                    posicao_pasta
                ):

                    return False

                # ====================================================
                # CLICOU FORA
                # ====================================================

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

        janela.txtPastaDestino.setText(
            pasta
        )


# ============================================================
# EXTRAIR DADOS DO PDF
# ============================================================

def extrair_dados(caminho_pdf):

    documento = pymupdf.open(
        caminho_pdf
    )

    texto = ""

    try:

        for pagina in documento:

            texto += pagina.get_text()

    finally:

        documento.close()

    # --------------------------------------------------------
    # NÚMERO DA NOTA
    # --------------------------------------------------------

    numero = re.search(
        r"Número da Nota Fiscal\s+(\d+)",
        texto,
        re.IGNORECASE
    )

    # --------------------------------------------------------
    # RAZÃO SOCIAL
    # --------------------------------------------------------

    tomador = re.search(
        r"Razão Social\s*:\s*(.+)",
        texto,
        re.IGNORECASE
    )

    # --------------------------------------------------------
    # VALOR TOTAL DOS SERVIÇOS
    # --------------------------------------------------------

    valor = re.search(
        r"Vl\.\s*Total dos Serviços.*?"
        r"(R\$\s*[\d.]+,\d+)",
        texto,
        re.IGNORECASE | re.DOTALL
    )

    # --------------------------------------------------------
    # VERIFICA SE ENCONTROU TUDO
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
    # OBTÉM OS VALORES
    # --------------------------------------------------------

    numero_nota = numero.group(1).strip()

    razao_social = tomador.group(1).strip()

    valor_total = valor.group(1).strip()

    return (
        numero_nota,
        razao_social,
        valor_total
    )


# ============================================================
# LIMPAR NOME DO ARQUIVO
# ============================================================

def nome_seguro(nome):

    # Caracteres que o Windows não permite em nomes
    caracteres_invalidos = r'[<>:"/\\|?*]'

    nome = re.sub(
        caracteres_invalidos,
        "-",
        nome
    )

    # Remove espaços duplicados
    nome = re.sub(
        r"\s+",
        " ",
        nome
    )

    return nome.strip()


# ============================================================
# CRIAR IDENTIFICADOR DA NOTA
# ============================================================

def criar_chave_nota(
    numero,
    razao_social,
    valor
):

    return (
        numero.strip().upper(),
        razao_social.strip().upper(),
        valor.strip().upper()
    )


# ============================================================
# VERIFICAR SE A NOTA JÁ EXISTE NA PASTA
# ============================================================

def nota_ja_existe_na_pasta(
    numero,
    razao_social,
    valor
):

    # Monta a base do nome que o programa criaria
    nome_base = (
        f"{numero}_ "
        f"{razao_social}_ "
        f"{valor}"
    )

    nome_base = nome_seguro(
        nome_base
    )

    pasta = Path(
        pasta_destino
    )

    # --------------------------------------------------------
    # VERIFICA O NOME ORIGINAL
    # --------------------------------------------------------

    arquivo_original = (
        pasta / f"{nome_base}.pdf"
    )

    if arquivo_original.exists():

        return True

    # --------------------------------------------------------
    # VERIFICA ARQUIVOS NUMERADOS
    #
    # Exemplo:
    #
    # nota.pdf
    # nota (2).pdf
    # nota (3).pdf
    #
    # --------------------------------------------------------

    padrao = re.compile(
        rf"^{re.escape(nome_base)} \(\d+\)\.pdf$",
        re.IGNORECASE
    )

    for arquivo in pasta.iterdir():

        if not arquivo.is_file():

            continue

        if padrao.match(
            arquivo.name
        ):

            return True

    return False


# ============================================================
# PROCESSAR PDFs
# ============================================================

def processar_pdfs():

    # --------------------------------------------------------
    # VERIFICA PDFs
    # --------------------------------------------------------

    if not arquivos_selecionados:

        janela.lblInstrucao.setText(
            "Selecione pelo menos um PDF antes de processar."
        )

        return

    # --------------------------------------------------------
    # VERIFICA PASTA
    # --------------------------------------------------------

    if not pasta_destino:

        janela.lblInstrucao.setText(
            "Escolha uma pasta de destino antes de processar."
        )

        return

    # --------------------------------------------------------
    # COMEÇA PROCESSAMENTO
    # --------------------------------------------------------

    total = len(
        arquivos_selecionados
    )

    janela.lblInstrucao.setText(
        f"Processando {total} PDF(s)..."
    )

    print()

    print("=" * 60)
    print("INICIANDO PROCESSAMENTO")
    print("=" * 60)

    print(
        f"Pasta destino: {pasta_destino}"
    )

    print()

    processados = 0
    repetidos = 0
    erros = 0

    # Guarda os itens que precisam ficar vermelhos
    itens_repetidos = []

    # Guarda as notas processadas nesta seleção.
    #
    # Isso impede que dois PDFs iguais sejam processados
    # na mesma operação.
    chaves_desta_execucao = set()

    # --------------------------------------------------------
    # PROCESSAR CADA PDF
    # --------------------------------------------------------

    for indice, caminho_pdf in enumerate(
        arquivos_selecionados
    ):

        caminho_pdf = Path(
            caminho_pdf
        )

        print(
            f"Processando: {caminho_pdf.name}"
        )

        try:

            # ------------------------------------------------
            # EXTRAIR DADOS
            # ------------------------------------------------

            numero, razao_social, valor = (
                extrair_dados(
                    caminho_pdf
                )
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
            # CRIAR IDENTIFICADOR DA NOTA
            # ------------------------------------------------

            chave_nota = criar_chave_nota(
                numero,
                razao_social,
                valor
            )

            # ------------------------------------------------
            # VERIFICAR DUPLICIDADE NA MESMA SELEÇÃO
            # ------------------------------------------------

            if chave_nota in chaves_desta_execucao:

                print(
                    "  REPETIDO → Nota duplicada nesta seleção."
                )

                repetidos += 1

                item = janela.lstArquivos.item(
                    indice
                )

                if item is not None:

                    itens_repetidos.append(
                        item
                    )

                continue

            # ------------------------------------------------
            # VERIFICAR SE O ARQUIVO JÁ EXISTE NA PASTA
            # ------------------------------------------------

            if nota_ja_existe_na_pasta(
                numero,
                razao_social,
                valor
            ):

                print(
                    "  REPETIDO → Arquivo já existe na pasta."
                )

                repetidos += 1

                item = janela.lstArquivos.item(
                    indice
                )

                if item is not None:

                    itens_repetidos.append(
                        item
                    )

                continue

            # ------------------------------------------------
            # PRIMEIRA OCORRÊNCIA
            # ------------------------------------------------

            chaves_desta_execucao.add(
                chave_nota
            )

            # ------------------------------------------------
            # MONTAR NOVO NOME
            # ------------------------------------------------

            novo_nome = (
                f"{numero}_ "
                f"{razao_social}_ "
                f"{valor}.pdf"
            )

            # ------------------------------------------------
            # LIMPAR CARACTERES INVÁLIDOS
            # ------------------------------------------------

            novo_nome = nome_seguro(
                novo_nome
            )

            # ------------------------------------------------
            # CAMINHO FINAL
            # ------------------------------------------------

            caminho_novo = (
                Path(pasta_destino)
                / novo_nome
            )

            # ------------------------------------------------
            # EVITAR SOBRESCREVER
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
            # COPIAR PDF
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
    # MARCAR PDFs REPETIDOS EM VERMELHO
    # ========================================================

    for item in itens_repetidos:

        if item is not None:

            item.setForeground(
                QColor("#D32F2F")
            )

            item.setBackground(
                QColor("#FFE5E5")
            )

    # ========================================================
    # MENSAGEM FINAL
    # ========================================================

    if repetidos > 0 and erros > 0:

        mensagem = (
            f"{processados} PDF(s) processado(s) com sucesso.\n"
            f"{repetidos} PDF(s) não foi/foram adicionado(s) "
            f"porque o arquivo já existe na pasta.\n"
            f"{erros} PDF(s) apresentou/apresentaram erro."
        )

    elif repetidos > 0:

        mensagem = (
            f"{processados} PDF(s) processado(s) com sucesso.\n"
            f"{repetidos} PDF(s) não foi/foram adicionado(s) "
            f"porque o arquivo já existe na pasta."
        )

    elif erros > 0:

        mensagem = (
            f"{processados} PDF(s) processado(s) com sucesso.\n"
            f"{erros} PDF(s) apresentou/apresentaram erro."
        )

    else:

        mensagem = (
            f"{processados} PDF(s) processado(s) com sucesso."
        )

    janela.lblInstrucao.setText(
        mensagem
    )

    # ========================================================
    # LIMPAR LISTA DEPOIS DE 2 SEGUNDOS
    # ========================================================

    def limpar_lista_depois():

        global arquivos_selecionados

        arquivos_selecionados.clear()

        janela.lstArquivos.clear()

        janela.btnLimpar.setText(
            "Limpar tudo"
        )

        janela.lblInstrucao.setText(
            "Nenhum PDF na lista."
        )

    QTimer.singleShot(
        5000,
        limpar_lista_depois
    )

    # ========================================================
    # RESULTADO NO TERMINAL
    # ========================================================

    print("=" * 60)
    print("PROCESSAMENTO FINALIZADO")
    print("=" * 60)

    print(
        f"Processados: {processados}"
    )

    print(
        f"Repetidos: {repetidos}"
    )

    print(
        f"Erros: {erros}"
    )

    print()


# ============================================================
# ATIVAR FILTRO DE CLIQUES
# ============================================================

filtro_clique = FiltroClique()

app.installEventFilter(
    filtro_clique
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

# Atualiza contador quando a seleção muda

janela.lstArquivos.itemSelectionChanged.connect(
    atualizar_contador
)


# ------------------------------------------------------------
# Botão Selecionar PDFs
# ------------------------------------------------------------

janela.btnSelecionar.clicked.connect(
    selecionar_pdfs
)


# ------------------------------------------------------------
# Botão Limpar
# ------------------------------------------------------------

janela.btnLimpar.clicked.connect(
    limpar_selecao
)


# ------------------------------------------------------------
# Botão Escolher Pasta
# ------------------------------------------------------------

janela.btnEscolherPasta.clicked.connect(
    escolher_pasta
)


# ------------------------------------------------------------
# Botão Processar
# ------------------------------------------------------------

janela.btnProcessar.clicked.connect(
    processar_pdfs
)


# ============================================================
# INICIAR JANELA
# ============================================================

janela.show()

sys.exit(
    app.exec()
)