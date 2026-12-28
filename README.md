# Renomeador de Notas Fiscais — NFS-e

Aplicação desktop desenvolvida em Python para automatizar a organização e renomeação de arquivos PDF de Notas Fiscais de Serviço Eletrônicas (NFS-e).

O sistema extrai informações diretamente dos documentos fiscais e utiliza esses dados para padronizar os nomes dos arquivos, facilitando sua identificação, organização e armazenamento.

## 🎯 Objetivo do Projeto

Simplificar uma atividade operacional repetitiva por meio da automação, reduzindo o trabalho manual de identificação e organização de documentos fiscais.

A aplicação permite processar múltiplos arquivos PDF em uma única operação, utilizando informações extraídas automaticamente dos documentos.

## ⚙️ Funcionalidades

- **Seleção múltipla de PDFs:** permite selecionar vários documentos simultaneamente.
- **Extração automática de informações:** identifica os principais dados da nota fiscal.
- **Padronização de nomes:** renomeia os arquivos utilizando um padrão predefinido.
- **Seleção de pasta de destino:** permite escolher onde os documentos processados serão armazenados.
- **Identificação de duplicidades:** verifica se uma nota já foi processada ou se o arquivo já existe na pasta de destino.
- **Prevenção de conflitos:** evita sobrescrever documentos existentes.
- **Tratamento de erros:** identifica documentos que não possuem os campos necessários para o processamento.
- **Organização visual:** apresenta os arquivos selecionados e destaca documentos repetidos.

## 📄 Informações Extraídas

O sistema identifica três informações principais:

| Campo | Descrição |
|---|---|
| Número da NFS-e | Número de identificação da nota fiscal |
| Razão Social | Nome empresarial do tomador do serviço |
| Valor Total | Valor total dos serviços prestados |

## 📝 Padrão de Renomeação

Os arquivos são organizados utilizando o seguinte padrão:

`NUMERO_NOTA_RAZAO_SOCIAL_VALOR.pdf`

Exemplo ilustrativo:

`12345_EMPRESA_EXEMPLO_R$ 1.500,00.pdf`

Os caracteres incompatíveis com nomes de arquivos do Windows são tratados automaticamente.

## 🖥️ Tecnologias Utilizadas

| Tecnologia | Aplicação |
|---|---|
| Python | Linguagem principal |
| PySide6 | Desenvolvimento da interface gráfica |
| Qt Designer | Construção da interface visual |
| PyMuPDF | Leitura e extração de texto dos PDFs |
| Regular Expressions (Regex) | Identificação e interpretação dos campos |
| PyInstaller | Empacotamento da aplicação |
| Inno Setup | Criação do instalador para Windows |

## 🏗️ Estrutura do Projeto

```text
renomear_pdfs_DESKTOP/
│
├── desktop.py
├── app.py
├── teste.py
├── ler_pdf.py
├── index.html
├── main_window.ui
├── veraz.ico
│
├── Renomeador de Notas Fiscais.spec
├── Teste_Renomeador.spec
├── Renomeador_Notas_Fiscais.iss
│
├── .gitignore
│
└── README.md
```

### Principais arquivos

- `desktop.py`: implementação principal da aplicação desktop, incluindo interface, processamento e regras de negócio.
- `main_window.ui`: estrutura visual da interface gráfica desenvolvida com Qt Designer.
- `ler_pdf.py`: script auxiliar para leitura e extração de informações de documentos PDF.
- `app.py` e `index.html`: implementação auxiliar de uma interface web para processamento de documentos.
- Arquivos `.spec`: configurações utilizadas pelo PyInstaller.
- Arquivo `.iss`: configuração do instalador desenvolvido com Inno Setup.

## 🚀 Instalação e Execução

### 1. Pré-requisitos

- Windows 10 ou superior.
- Python instalado.
- Visual Studio Code ou outra IDE de sua preferência.

### 2. Clonar o repositório

```bash
git clone https://github.com/Roggerrs/renomear_pdfs_DESKTOP.git
```

### 3. Acessar a pasta

```bash
cd renomear_pdfs_DESKTOP
```

### 4. Instalar as dependências

```bash
pip install PySide6 PyMuPDF
```

### 5. Executar a aplicação

```bash
python desktop.py
```

## 🔄 Fluxo de Processamento

1. O usuário seleciona os arquivos PDF.
2. O sistema carrega os documentos na interface.
3. O usuário escolhe a pasta de destino.
4. A aplicação realiza a leitura dos documentos.
5. Os campos necessários são identificados automaticamente.
6. O sistema verifica possíveis duplicidades.
7. Os documentos válidos são copiados para a pasta de destino com os nomes padronizados.
8. O resultado do processamento é apresentado na interface.

## 🔒 Privacidade e Processamento Local

O processamento dos documentos na aplicação desktop é realizado localmente no computador do usuário.

Os arquivos PDF não precisam ser enviados para serviços externos ou armazenados em servidores para a execução das funcionalidades principais.

**Observação:** a extração depende da disponibilidade de texto legível no PDF. Documentos digitalizados como imagem podem exigir uma etapa adicional de OCR.

## 📌 Considerações Técnicas

O projeto foi desenvolvido com foco em automação de processos administrativos, organização documental e redução de atividades manuais.

Durante o desenvolvimento foram aplicados conceitos de:

- Manipulação de arquivos e diretórios.
- Programação orientada a eventos.
- Expressões regulares.
- Tratamento de exceções.
- Manipulação de documentos PDF.
- Desenvolvimento de interfaces gráficas.
- Empacotamento e distribuição de aplicações desktop.

## 👨‍💻 Desenvolvedor

**Roger De Paula**

Desenvolvedor em formação, com foco em desenvolvimento de software, automação de processos e soluções tecnológicas para problemas operacionais.

GitHub: [@Roggerrs](https://github.com/Roggerrs)  


---

Projeto desenvolvido para fins de demonstração de conhecimentos em programação Python e automação de processos.

## 🖥️ Interface do Sistema

<img width="1317" height="1226" alt="img_DesktopNotaFiscal" src="https://github.com/user-attachments/assets/9278601b-f34b-4026-8644-a37e734dffd2" />

