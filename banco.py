"""Criação da tabela e operações CRUD parametrizadas para o acervo."""

import sqlite3
import sys
from contextlib import closing
from pathlib import Path


CAMINHO_BANCO = Path(__file__).with_name("biblioteca.db")


def inicializar_banco(caminho=CAMINHO_BANCO):
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        conexao.execute(
            """
            CREATE TABLE IF NOT EXISTS livros (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                titulo TEXT NOT NULL,
                disponivel INTEGER NOT NULL DEFAULT 1
                    CHECK (disponivel IN (0, 1))
            )
            """
        )


def adicionar_livro(titulo, caminho=CAMINHO_BANCO):
    titulo = titulo.strip()
    if not titulo:
        raise ValueError("O título do livro não pode ficar vazio.")
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        cursor = conexao.execute(
            "INSERT INTO livros (titulo, disponivel) VALUES (?, 1)", (titulo,)
        )
        return cursor.lastrowid


def consultar_livros(filtro="", caminho=CAMINHO_BANCO):
    termo = f"%{filtro.strip()}%"
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        conexao.create_function("PY_CASEFOLD", 1, str.casefold)
        conexao.row_factory = sqlite3.Row
        linhas = conexao.execute(
            """
            SELECT id, titulo, disponivel
            FROM livros
            WHERE PY_CASEFOLD(titulo) LIKE PY_CASEFOLD(?)
            ORDER BY PY_CASEFOLD(titulo), id
            """,
            (termo,),
        ).fetchall()
        return [dict(livro) for livro in linhas]


def atualizar_titulo(livro_id, titulo, caminho=CAMINHO_BANCO):
    titulo = titulo.strip()
    if not titulo:
        raise ValueError("O título do livro não pode ficar vazio.")
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        cursor = conexao.execute(
            "UPDATE livros SET titulo = ? WHERE id = ?", (titulo, livro_id)
        )
        return cursor.rowcount > 0


def atualizar_disponibilidade(livro_id, disponivel, caminho=CAMINHO_BANCO):
    if disponivel not in (0, 1):
        raise ValueError("A disponibilidade deve ser 1 ou 0.")
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        cursor = conexao.execute(
            "UPDATE livros SET disponivel = ? WHERE id = ?",
            (disponivel, livro_id),
        )
        return cursor.rowcount > 0


def excluir_livro(livro_id, caminho=CAMINHO_BANCO):
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        cursor = conexao.execute("DELETE FROM livros WHERE id = ?", (livro_id,))
        return cursor.rowcount > 0


def criar_dados_exemplo(caminho=CAMINHO_BANCO):
    """Insere livros fictícios apenas se o acervo ainda estiver vazio."""
    inicializar_banco(caminho)
    exemplos = [
        ("O Jardim das Estrelas", 1),
        ("A Cidade de Papel", 0),
        ("Mistérios do Farol", 1),
        ("Viagem ao Vale Azul", 1),
        ("Pequenas Descobertas", 0),
    ]
    with closing(sqlite3.connect(caminho)) as conexao, conexao:
        quantidade = conexao.execute("SELECT COUNT(*) FROM livros").fetchone()[0]
        if quantidade == 0:
            conexao.executemany(
                "INSERT INTO livros (titulo, disponivel) VALUES (?, ?)", exemplos
            )


if __name__ == "__main__":
    if "--exemplo" in sys.argv:
        criar_dados_exemplo()
        print(f"Banco de exemplo criado: {CAMINHO_BANCO}")
    else:
        inicializar_banco()
        print(f"Banco inicializado: {CAMINHO_BANCO}")
