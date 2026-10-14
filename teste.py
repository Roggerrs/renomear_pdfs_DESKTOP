import sys

from PySide6.QtWidgets import QApplication, QWidget, QVBoxLayout, QLabel, QPushButton


app = QApplication(sys.argv)

janela = QWidget()
janela.setWindowTitle("Teste - Renomeador de Notas Fiscais")
janela.resize(400, 200)

layout = QVBoxLayout()

texto = QLabel("TESTE - Renomeador de Notas Fiscais")
botao = QPushButton("OK")

layout.addWidget(texto)
layout.addWidget(botao)

janela.setLayout(layout)

botao.clicked.connect(janela.close)

janela.show()

sys.exit(app.exec())