"""Teste opcional do DAO MySQL usando tabela temporária isolada."""

import os

import pytest

from cadastro import CadastroPessoas
from repositorio_pessoas_mysql import RepositorioPessoasMySQL


class ConexaoCompartilhada:
    """Mantém aberta a conexão para preservar a tabela temporária."""

    def __init__(self, conexao):
        self.conexao = conexao

    def cursor(self):
        return self.conexao.cursor()

    def commit(self):
        self.conexao.commit()

    def rollback(self):
        self.conexao.rollback()

    def close(self):
        pass


@pytest.mark.skipif(
    os.environ.get("MYSQL_INTEGRATION") != "1",
    reason="Defina MYSQL_INTEGRATION=1 para executar o teste com MySQL",
)
def test_cadastro_alteracao_e_consulta_mysql(monkeypatch):
    """Valida operações do DAO sem modificar a tabela permanente."""
    repositorio = RepositorioPessoasMySQL.aPartirDoAmbiente()
    conexao = repositorio._conectar()  # pylint: disable=protected-access
    try:
        cursor = conexao.cursor()
        try:
            cursor.execute(
                "CREATE TEMPORARY TABLE pessoa ("
                "id INT AUTO_INCREMENT PRIMARY KEY, "
                "nome VARCHAR(120) NOT NULL, idade INT NOT NULL, "
                "email VARCHAR(255) NOT NULL)"
            )
        finally:
            cursor.close()
        compartilhada = ConexaoCompartilhada(conexao)
        monkeypatch.setattr(repositorio, "_conectar", lambda: compartilhada)
        cadastro = CadastroPessoas(repositorio)
        cadastro.cadastrar("Pessoa Teste", 25, "teste1@example.invalid")
        cadastro.cadastrar("Pessoa Teste", 40, "teste2@example.invalid")

        atualizada = cadastro.alterar(
            "Pessoa Teste", "Pessoa Atualizada", 26, "teste1@example.invalid"
        )

        assert atualizada.getIdade() == 26
        assert cadastro.buscarPorNome("Pessoa Atualizada").getIdade() == 26
        assert cadastro.buscarPorNome("Pessoa Teste").getIdade() == 40
        assert len(cadastro.listar()) == 2
    finally:
        conexao.close()
