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

arquivo_ui = QFile(str(PASTA_APP / "main_window.ui"))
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
# NOTAS JÁ PROCESSADAS
# ============================================================

notas_processadas = set()


# ============================================================
# RENUMERAR PDFs DA LISTA
# ============================================================

def renumerar_lista():

    for indice in range(janela.lstArquivos.count()):

        item = janela.lstArquivos.item(indice)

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

    # Abre janela para escolher PDFs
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

        # Evita duplicar o mesmo PDF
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
    # RENUMERAR LISTA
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

    # Se não houver seleção:
    # limpa TODOS os PDFs.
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

    # Guarda as linhas selecionadas
    linhas = []

    for item in itens_selecionados:

        linha = janela.lstArquivos.row(item)

        linhas.append(linha)

    # --------------------------------------------------------
    # Remove de trás para frente
    # --------------------------------------------------------

    # Isso é importante porque quando removemos uma linha,
    # os índices das próximas linhas mudam.

    linhas.sort(reverse=True)

    for linha in linhas:

        # Remove da interface
        janela.lstArquivos.takeItem(linha)

        # Remove da lista Python
        arquivos_selecionados.pop(linha)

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

    def eventFilter(self, objeto, evento):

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

                    # Deixa o QListWidget tratar o clique
                    return False

                # ====================================================
                # VERIFICA SE CLICOU NO BOTÃO LIMPAR
                # ====================================================

                posicao_limpar = (
                    janela.btnLimpar.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnLimpar.rect().contains(
                    posicao_limpar
                ):

                    # Deixa o botão tratar o clique
                    return False

                # ====================================================
                # VERIFICA SE CLICOU NO BOTÃO SELECIONAR
                # ====================================================

                posicao_selecionar = (
                    janela.btnSelecionar.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnSelecionar.rect().contains(
                    posicao_selecionar
                ):

                    # Deixa o botão tratar o clique
                    return False

                # ====================================================
                # VERIFICA SE CLICOU NO BOTÃO PROCESSAR
                # ====================================================

                posicao_processar = (
                    janela.btnProcessar.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnProcessar.rect().contains(
                    posicao_processar
                ):

                    # Deixa o botão tratar o clique
                    return False

                # ====================================================
                # VERIFICA SE CLICOU NO BOTÃO ESCOLHER PASTA
                # ====================================================

                posicao_pasta = (
                    janela.btnEscolherPasta.mapFromGlobal(
                        posicao_global
                    )
                )

                if janela.btnEscolherPasta.rect().contains(
                    posicao_pasta
                ):

                    # Deixa o botão tratar o clique
                    return False

                # ====================================================
                # CLICOU FORA DA LISTA
                # ====================================================

                janela.lstArquivos.clearSelection()

                # Atualiza a mensagem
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
        r"Vl\.\s*Total dos Serviços.*?"
        r"(R\$\s*[\d.]+,\d+)",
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

    return (
        numero_nota,
        razao_social,
        valor_total
    )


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
# CRIAR IDENTIFICADOR ÚNICO DA NOTA
# ============================================================

def criar_chave_nota(numero, razao_social, valor):

    return (
        numero.strip().upper(),
        razao_social.strip().upper(),
        valor.strip().upper()
    )


# ============================================================
# PROCESSAR PDFs
# ============================================================

def processar_pdfs():

    global notas_processadas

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

    # Guarda quais itens da QListWidget são repetidos
    itens_repetidos = []

    # Guarda quais PDFs já foram identificados
    # como processados nesta execução
    chaves_desta_execucao = set()

    # --------------------------------------------------------
    # Processa cada PDF
    # --------------------------------------------------------

    for indice, caminho_pdf in enumerate(
        arquivos_selecionados
    ):

        caminho_pdf = Path(caminho_pdf)

        print(
            f"Processando: {caminho_pdf.name}"
        )

        try:

            # ------------------------------------------------
            # Extrair dados
            # ------------------------------------------------

            numero, razao_social, valor = (
                extrair_dados(caminho_pdf)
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
            # Criar identificador da NF
            # ------------------------------------------------

            chave_nota = criar_chave_nota(
                numero,
                razao_social,
                valor
            )

            # ------------------------------------------------
            # VERIFICA SE JÁ FOI PROCESSADA ANTERIORMENTE
            # ------------------------------------------------

            if chave_nota in notas_processadas:

                print(
                    "  REPETIDO → Nota já processada anteriormente."
                )

                repetidos += 1

                item = janela.lstArquivos.item(indice)

                if item is not None:
                    itens_repetidos.append(item)

                continue

            # ------------------------------------------------
            # VERIFICA DUPLICIDADE DENTRO DA PRÓPRIA LISTA
            # ------------------------------------------------

            if chave_nota in chaves_desta_execucao:

                print(
                    "  REPETIDO → Nota duplicada nesta seleção."
                )

                repetidos += 1

                item = janela.lstArquivos.item(indice)

                if item is not None:
                    itens_repetidos.append(item)

                continue

            # ------------------------------------------------
            # Primeira ocorrência desta NF
            # ------------------------------------------------

            chaves_desta_execucao.add(
                chave_nota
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
                Path(pasta_destino)
                / novo_nome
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

            # ------------------------------------------------
            # Marca como processado
            # ------------------------------------------------

            notas_processadas.add(
                chave_nota
            )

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
            f"porque já foi/foram processado(s) anteriormente.\n"
            f"{erros} PDF(s) apresentou/apresentaram erro."
        )

    elif repetidos > 0:

        mensagem = (
            f"{processados} PDF(s) processado(s) com sucesso.\n"
            f"{repetidos} PDF(s) não foi/foram adicionado(s) "
            f"porque já foi/foram processado(s) anteriormente."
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
    # MOSTRA O RESULTADO POR UM MOMENTO
    # ========================================================

    # Depois limpa a lista.
    #
    # Isso permite que os PDFs repetidos apareçam
    # em vermelho antes de a lista ser limpa.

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
        2000,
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