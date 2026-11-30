# Cadastro de Pessoas

Aplicação de terminal desenvolvida na disciplina de Gestão da Qualidade de Software. Ela permite cadastrar, consultar, alterar, listar e analisar pessoas, com persistência intercambiável em memória ou MySQL.

## Funcionalidades

- cadastro, consulta por nome, alteração e listagem de pessoas;
- análise de faixa etária, e-mail e contato;
- persistência por meio do contrato `RepositorioPessoas`;
- implementações em memória e em MySQL;
- testes automatizados, análise estática e métricas de complexidade.

## Estrutura

```text
src/          aplicação, entidades e repositórios
tests/        testes automatizados com PyTest
infra/        Docker Compose, esquema do banco e script de replicação
documentos/   evidências e checklist de inspeção
```

## Requisitos

- Python 3.14 ou compatível;
- Docker Desktop e Docker Compose (apenas para MySQL);
- dependências em `requirements.txt`.

## Preparação e execução

Crie um ambiente virtual, instale as dependências e execute a aplicação. Estes comandos não exigem a ativação de scripts no PowerShell:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/main.py
```

Por padrão, o programa usa o repositório em memória. Assim, ele pode ser executado sem Docker.

## MySQL com Docker

Suba o banco principal e a réplica:

```powershell
docker compose -f infra/compose.yaml up -d
docker compose -f infra/compose.yaml ps
```

O serviço `principal` fica disponível em `127.0.0.1:3307`. Na primeira criação do volume, o Compose cria o banco `cadastro` e `infra/sql/01-schema.sql` cria a tabela `pessoa`. Volumes preexistentes não executam novamente esse script; inspecione o esquema existente antes de utilizá-lo.

Para executar a aplicação usando MySQL, copie os valores de `.env.example` para variáveis do terminal:

```powershell
$env:USAR_MYSQL = "true"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3307"
$env:DB_NAME = "cadastro"
$env:DB_USER = "root"
$env:DB_PASSWORD = "root_lab_2026"
.\.venv\Scripts\python.exe src/main.py
```

As credenciais são exclusivamente para laboratório local. O serviço replica não fica configurado automaticamente: para praticar a replicação, execute `infra/configurar-replicacao.ps1` no PowerShell; o script sobe os serviços e configura a réplica. Sua execução pode depender da política de scripts do PowerShell.

Para encerrar a infraestrutura, use `docker compose -f infra/compose.yaml down`. Acrescente `-v` somente se quiser apagar os dados locais.

## Qualidade e testes

Execute os comandos abaixo a partir da raiz do repositório:

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pylint src
.\.venv\Scripts\python.exe -m radon cc src -s
$env:PATH = "$PWD\.venv\Scripts;$env:PATH"
pre-commit run --all-files
```

O PyTest usa `pytest.ini` para encontrar o código em `src/`. O PyLint é configurado em `.pylintrc`; o Radon mede a complexidade ciclomática; e os hooks definidos em `.pre-commit-config.yaml` executam PyLint no código de `src/` e PyTest antes dos commits. O pre-commit só considera arquivos rastreados ou preparados para commit.

Para executar o teste opcional de integração com o MySQL ativo, use os mesmos parâmetros `DB_*` acima e execute:

```powershell
$env:MYSQL_INTEGRATION = "1"
.\.venv\Scripts\python.exe -m pytest -q tests/test_mysql_integracao.py
Remove-Item Env:MYSQL_INTEGRATION
```

O teste cria uma tabela temporária na conexão, sem alterar a tabela permanente de pessoas. Sem a variável, ele é ignorado na execução comum.

Instale os hooks uma única vez após preparar o ambiente:

```powershell
pre-commit install
```

O PDF do relatório está em `output/pdf/`. A fonte editável está em `documentos/relatorio-tecnico.md`; para regenerá-lo no Windows, instale `reportlab` e execute `python documentos/gerar_relatorio.py`. As capturas históricas ficam em `documentos/evidencias/`.

## Práticas aplicadas

O projeto separa a regra de negócio (`CadastroPessoas`) da persistência por uma abstração de repositório/DAO. Mantém testes para as operações essenciais, análise estática com PyLint, métricas com Radon e prevenção de regressões com pre-commit. Consulte [CONTRIBUTING.md](CONTRIBUTING.md) para o fluxo de colaboração.
