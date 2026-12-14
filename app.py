"""Interface desktop para gerenciamento de livros da biblioteca."""

import os
import sys
from pathlib import Path

from PySide6.QtCore import Qt
from PySide6.QtGui import QFont, QFontDatabase
from PySide6.QtWidgets import (
    QApplication,
    QDialog,
    QDialogButtonBox,
    QFormLayout,
    QHBoxLayout,
    QHeaderView,
    QLabel,
    QLineEdit,
    QMainWindow,
    QMessageBox,
    QPushButton,
    QTableWidget,
    QTableWidgetItem,
    QVBoxLayout,
    QWidget,
)

import banco


class LivroDialog(QDialog):
    def __init__(self, parent=None, titulo=""):
        super().__init__(parent)
        self.setWindowTitle("Livro")
        self.setMinimumWidth(360)

        self.campo_titulo = QLineEdit(titulo)
        self.campo_titulo.setPlaceholderText("Digite o título do livro")
        self.campo_titulo.textChanged.connect(self._limpar_erro)

        self.erro_titulo = QLabel()
        self.erro_titulo.setWordWrap(True)
        self.erro_titulo.setStyleSheet("color: #b42318; font-weight: 600;")
        self.erro_titulo.hide()

        formulario = QFormLayout()
        formulario.addRow("Título:", self.campo_titulo)

        botoes = QDialogButtonBox(
            QDialogButtonBox.StandardButton.Save
            | QDialogButtonBox.StandardButton.Cancel
        )
        botoes.accepted.connect(self._salvar)
        botoes.rejected.connect(self.reject)

        layout = QVBoxLayout(self)
        layout.addLayout(formulario)
        layout.addWidget(self.erro_titulo)
        layout.addWidget(botoes)

    def _limpar_erro(self):
        if self.campo_titulo.text().strip():
            self.erro_titulo.hide()

    def _salvar(self):
        if not self.campo_titulo.text().strip():
            self.erro_titulo.setText(
                "Título inválido: o campo é obrigatório. Está vazio ou contém "
                "apenas espaços; digite ao menos um caractere."
            )
            self.erro_titulo.show()
            self.campo_titulo.setFocus()
            return
        self.accept()

    @property
    def titulo(self):
        return self.campo_titulo.text().strip()


class BibliotecaWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Biblioteca")
        self.resize(820, 520)

        titulo = QLabel("Acervo da biblioteca")
        titulo.setObjectName("titulo")

        self.filtro = QLineEdit()
        self.filtro.setPlaceholderText("Filtrar por título...")
        self.filtro.textChanged.connect(self.atualizar_lista)

        self.tabela = QTableWidget(0, 3)
        self.tabela.setHorizontalHeaderLabels(["ID", "Título", "Disponibilidade"])
        self.tabela.setEditTriggers(QTableWidget.EditTrigger.NoEditTriggers)
        self.tabela.setSelectionBehavior(QTableWidget.SelectionBehavior.SelectRows)
        self.tabela.setSelectionMode(QTableWidget.SelectionMode.SingleSelection)
        self.tabela.verticalHeader().setVisible(False)
        self.tabela.horizontalHeader().setSectionResizeMode(
            1, QHeaderView.ResizeMode.Stretch
        )
        self.tabela.horizontalHeader().setSectionResizeMode(
            0, QHeaderView.ResizeMode.ResizeToContents
        )
        self.tabela.horizontalHeader().setSectionResizeMode(
            2, QHeaderView.ResizeMode.ResizeToContents
        )

        self.botao_adicionar = QPushButton("Adicionar livro")
        self.botao_editar = QPushButton("Editar título")
        self.botao_emprestar = QPushButton("Emprestar")
        self.botao_devolver = QPushButton("Devolver")
        self.botao_excluir = QPushButton("Excluir")

        self.botao_adicionar.clicked.connect(self.adicionar_livro)
        self.botao_editar.clicked.connect(self.editar_livro)
        self.botao_emprestar.clicked.connect(
            lambda: self.alterar_disponibilidade(0)
        )
        self.botao_devolver.clicked.connect(
            lambda: self.alterar_disponibilidade(1)
        )
        self.botao_excluir.clicked.connect(self.excluir_livro)

        botoes = QHBoxLayout()
        for botao in (
            self.botao_adicionar,
            self.botao_editar,
            self.botao_emprestar,
            self.botao_devolver,
            self.botao_excluir,
        ):
            botoes.addWidget(botao)

        layout = QVBoxLayout()
        layout.addWidget(titulo)
        layout.addWidget(self.filtro)
        layout.addWidget(self.tabela)
        layout.addLayout(botoes)

        container = QWidget()
        container.setLayout(layout)
        self.setCentralWidget(container)
        self.setStyleSheet(
            """
            QMainWindow { background: #f4f7f5; }
            QLabel#titulo { color: #173c2b; font-size: 24px; font-weight: 700; }
            QLineEdit, QTableWidget {
                background: white; border: 1px solid #ccd8d0;
                border-radius: 6px; padding: 7px;
            }
            QTableWidget { gridline-color: #e5ebe7; }
            QTableWidget::item:selected {
                background-color: #cde8d5; color: #173c2b;
            }
            QHeaderView::section {
                background: #e8f0eb; color: #173c2b;
                padding: 8px; border: none; font-weight: 600;
            }
            QPushButton {
                background: #236b45; color: white; border: none;
                border-radius: 6px; padding: 9px 12px;
            }
            QPushButton:hover { background: #1b5637; }
            """
        )
        self.atualizar_lista()

    def _id_selecionado(self):
        linha = self.tabela.currentRow()
        if linha < 0:
            QMessageBox.information(
                self, "Selecione um livro", "Selecione um livro na lista primeiro."
            )
            return None
        return int(self.tabela.item(linha, 0).data(Qt.ItemDataRole.UserRole))

    def _mostrar_erro(self, erro):
        QMessageBox.critical(self, "Erro no banco de dados", str(erro))

    def atualizar_lista(self):
        try:
            livros = banco.consultar_livros(self.filtro.text())
        except banco.sqlite3.Error as erro:
            self._mostrar_erro(erro)
            return

        self.tabela.setRowCount(len(livros))
        for linha, livro in enumerate(livros):
            item_id = QTableWidgetItem(str(livro["id"]))
            item_id.setData(Qt.ItemDataRole.UserRole, livro["id"])
            item_id.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabela.setItem(linha, 0, item_id)
            self.tabela.setItem(linha, 1, QTableWidgetItem(livro["titulo"]))
            status = "Disponível" if livro["disponivel"] else "Emprestado"
            item_status = QTableWidgetItem(status)
            item_status.setTextAlignment(Qt.AlignmentFlag.AlignCenter)
            self.tabela.setItem(linha, 2, item_status)

    def adicionar_livro(self):
        dialogo = LivroDialog(self)
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            banco.adicionar_livro(dialogo.titulo)
            self.atualizar_lista()
        except banco.sqlite3.Error as erro:
            self._mostrar_erro(erro)

    def editar_livro(self):
        livro_id = self._id_selecionado()
        if livro_id is None:
            return
        titulo_atual = self.tabela.item(self.tabela.currentRow(), 1).text()
        dialogo = LivroDialog(self, titulo_atual)
        if dialogo.exec() != QDialog.DialogCode.Accepted:
            return
        try:
            banco.atualizar_titulo(livro_id, dialogo.titulo)
            self.atualizar_lista()
        except banco.sqlite3.Error as erro:
            self._mostrar_erro(erro)

    def alterar_disponibilidade(self, disponivel):
        livro_id = self._id_selecionado()
        if livro_id is None:
            return
        try:
            banco.atualizar_disponibilidade(livro_id, disponivel)
            self.atualizar_lista()
        except banco.sqlite3.Error as erro:
            self._mostrar_erro(erro)

    def excluir_livro(self):
        livro_id = self._id_selecionado()
        if livro_id is None:
            return
        titulo = self.tabela.item(self.tabela.currentRow(), 1).text()
        resposta = QMessageBox.question(
            self,
            "Confirmar exclusão",
            f'Deseja excluir "{titulo}" do acervo?',
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        if resposta != QMessageBox.StandardButton.Yes:
            return
        try:
            banco.excluir_livro(livro_id)
            self.atualizar_lista()
        except banco.sqlite3.Error as erro:
            self._mostrar_erro(erro)


def _configurar_fonte(app):
    caminho_fonte = (
        Path(os.environ.get("WINDIR", r"C:\Windows"))
        / "Fonts"
        / "segoeui.ttf"
    )
    if caminho_fonte.is_file():
        fonte_id = QFontDatabase.addApplicationFont(str(caminho_fonte))
        if fonte_id >= 0:
            familias = QFontDatabase.applicationFontFamilies(fonte_id)
            if familias:
                app.setFont(QFont(familias[0], 10))


def main():
    banco.inicializar_banco()
    app = QApplication(sys.argv)
    _configurar_fonte(app)
    app.setStyleSheet("QWidget { color: #17231b; }")
    janela = BibliotecaWindow()
    janela.show()
    return app.exec()


if __name__ == "__main__":
    sys.exit(main())
