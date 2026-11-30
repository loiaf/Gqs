"""Implementação MySQL do repositório de pessoas."""

import os
from typing import List, Optional

import mysql.connector
from mysql.connector.constants import ClientFlag

from pessoa import Pessoa
from repositorio_pessoas import RepositorioPessoas


class RepositorioPessoasMySQL(RepositorioPessoas):
    """Persiste pessoas na tabela ``pessoa`` do MySQL principal."""

    def __init__(self, host, port, usuario, senha, banco):
        self._config = {
            "host": host,
            "port": port,
            "user": usuario,
            "password": senha,
            "database": banco,
            "client_flags": [ClientFlag.FOUND_ROWS],
        }

    @classmethod
    def aPartirDoAmbiente(cls):
        """Lê os parâmetros de conexão das variáveis de ambiente."""
        return cls(
            host=os.environ.get("DB_HOST", "localhost"),
            port=int(os.environ.get("DB_PORT", "3307")),
            usuario=os.environ.get("DB_USER", "root"),
            senha=os.environ.get("DB_PASSWORD", "root_lab_2026"),
            banco=os.environ.get("DB_NAME", "cadastro"),
        )

    def _conectar(self):
        """Abre uma conexão com o MySQL principal."""
        return mysql.connector.connect(**self._config)

    def _executar(self, sql, valores):
        """Executa escrita transacional e retorna as linhas afetadas."""
        conexao = self._conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(sql, valores)
                conexao.commit()
                return cursor.rowcount
            finally:
                cursor.close()
        except mysql.connector.Error:
            conexao.rollback()
            raise
        finally:
            conexao.close()

    def _consultar(self, sql, valores=()):
        """Executa uma consulta e retorna todas as linhas encontradas."""
        conexao = self._conectar()
        try:
            cursor = conexao.cursor()
            try:
                cursor.execute(sql, valores)
                return cursor.fetchall()
            finally:
                cursor.close()
        finally:
            conexao.close()

    def cadastrar(self, pessoa: Pessoa) -> None:
        """Insere uma pessoa no banco."""
        sql = "INSERT INTO pessoa (nome, idade, email) VALUES (%s, %s, %s)"
        valores = (pessoa.getNome(), pessoa.getIdade(), pessoa.getEmail())
        self._executar(sql, valores)

    def buscar(self, nome: str) -> Optional[Pessoa]:
        """Busca a primeira pessoa cadastrada com o nome informado."""
        sql = (
            "SELECT nome, idade, email FROM pessoa "
            "WHERE nome = %s ORDER BY id LIMIT 1"
        )
        linhas = self._consultar(sql, (nome,))
        return self._paraPessoa(linhas[0]) if linhas else None

    def listar(self) -> List[Pessoa]:
        """Lista as pessoas na ordem de cadastro."""
        linhas = self._consultar(
            "SELECT nome, idade, email FROM pessoa ORDER BY id"
        )
        return [self._paraPessoa(linha) for linha in linhas]

    @staticmethod
    def _paraPessoa(linha) -> Pessoa:
        """Converte uma linha do banco em ``Pessoa``."""
        nome, idade, email = linha
        return Pessoa(nome, idade, email)

    def alterar(self, nome: str, nova_pessoa: Pessoa) -> bool:
        """Atualiza uma pessoa e informa se algum registro foi encontrado."""
        sql = (
            "UPDATE pessoa SET nome = %s, idade = %s, email = %s "
            "WHERE nome = %s ORDER BY id LIMIT 1"
        )
        valores = (
            nova_pessoa.getNome(),
            nova_pessoa.getIdade(),
            nova_pessoa.getEmail(),
            nome,
        )
        return self._executar(sql, valores) > 0
