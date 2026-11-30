# Relatório técnico - Cadastro de Pessoas

Registro preparado em 30/11/2026 a partir dos repositórios, dos Pull Requests e das verificações locais. O repositório individual é <https://github.com/loiaf/Gqs>. As verificações de consolidação abaixo se referem à branch `codex/consolidacao-projeto`; antes da entrega, confira sua integração à branch de entrega no GitHub.

O diário visual ao final apresenta capturas originais salvas pelo estudante em setembro, outubro e novembro, seguidas das capturas atuais do GitHub e Docker. Elas documentam as etapas que puderam ser identificadas; não são uma gravação integral de todas as ações realizadas em aula. As legendas distinguem os resultados históricos dos atuais.

## Evolução verificável

- 02/09: uma captura mostra `Cadastro.py` e o commit `b2962a4` em `C:\gqs\cadastro`, um diretório separado do histórico atual de `loiaf/Gqs`. O histórico do projeto-base no repositório individual começa com commits de Juliano, não contabilizados como trabalho próprio.
- 14/09: `13a470d` refatora a análise de pessoa para reduzir complexidade.
- 16/09: `64c6942` adiciona checklist de inspeção e `e54946c` corrige apontamentos do PyLint.
- 23/09: `5cc5d2a` registra padrões de contribuição e configuração do PyLint.
- 05 e 06/10: `0194d8f`, `cebca31`, `c870b0f` e `1eb7bda` reorganizam o projeto, criam a classe Pessoa e separam responsabilidades; `6f5c4d3` integra a refatoração.
- 14/10: `9506bd0` adiciona workflow de análise com PyLint. A branch de testes inclui `5afab50`, que configura PyTest no pre-commit.
- 04/11: o commit próprio `958e588` separa armazenamento no projeto de Rafael; no repositório individual, `4510f5a` integra a contribuição de Rafael.

Os commits do projeto-base, de colegas e os commits próprios devem ser distinguidos. A inspeção local não demonstra um commit próprio em cada uma das 17 semanas letivas: isso deve ser conferido com o calendário e informado ao professor sem alterar datas ou autoria.

### Passo a passo das atividades

1. Preparar a cópia do projeto e verificar o arquivo inicial e a identidade do Git com `git config user.name`, `git config user.email` e `git log --oneline`. A captura inicial refere-se a outra pasta local, como indicado na legenda.
2. Medir a complexidade com `radon cc cadastro.py -a -s` e `radon cc cadastro_inspecionado.py -a -s`, na estrutura que existia em setembro. A captura histórica mostra média A (2,14) para o primeiro arquivo e A (3,8) para o segundo; a função `definir_condicao_contato` recebeu B (7). Os nomes desses arquivos eram os da versão antiga.
3. Registrar um checklist de inspeção e executar `pylint cadastro_inspecionado.py`. A captura inicial mostra nota 7,55 e apontamentos como docstrings ausentes. Após correções, a captura mostra 9,93 e ainda um aviso de quebra de linha final; uma execução posterior mostra 10,00. As notas referem-se à configuração e versão analisadas em cada momento.
4. Registrar regras de contribuição no `CONTRIBUTING.md` e configurar o `.pylintrc`; o commit `5cc5d2a` relaciona esses artefatos à evolução. O print preserva o conteúdo da versão histórica, que posteriormente foi ampliada.
5. Dividir responsabilidades e adotar orientação a objetos. O histórico mostra a criação de `Pessoa`, o encapsulamento em `CadastroPessoas`, a separação da interface e o merge `6f5c4d3`. O print do menu mostra uma execução histórica de cadastro, consulta e listagem.
6. Executar os testes automatizados e o hook de pre-commit. No print de 14/10, dois testes passaram, mas o PyTest avisou que não havia encontrado arquivos no `testpaths` configurado e buscou recursivamente; o resultado não deve ser interpretado como ausência de avisos. O print do hook mostra PyTest aprovado naquela execução.
7. Separar o armazenamento em um contrato e repositório em memória, trabalhar em branch e integrar por Pull Request. Os dois PRs e commits associados estão identificados na seção de colaboração.
8. Preparar a persistência MySQL e a infraestrutura Docker. A captura mostra os serviços e a seção de infraestrutura distingue a consulta inicial do teste posterior com tabela temporária.

## Arquitetura e reprodução

O programa de terminal permite cadastrar, consultar, alterar, listar e analisar pessoas. `Pessoa` representa os dados, `CadastroPessoas` organiza as operações e `RepositorioPessoas` define o contrato de armazenamento, com implementações em memória e MySQL. O repositório em memória é selecionado por padrão; `USAR_MYSQL=true` seleciona o DAO MySQL.

No PowerShell, na raiz do projeto local:

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe src/main.py
```

## Qualidade

Em 30/11/2026, a execução comum do PyTest concluiu com quatro testes aprovados e um teste de integração ignorado por padrão; o teste de integração foi executado separadamente e passou. O PyLint retornou 10,00/10. A execução do Radon classificou `executar` como B (8) e as demais unidades apresentadas como A. O pre-commit analisa arquivos rastreados ou adicionados ao índice; arquivos novos precisam ser adicionados para integrar essa verificação.

As duas últimas capturas do diário visual foram fornecidas pelo estudante após executar essas verificações no PowerShell. Elas mostram os resultados do PyLint, Radon, pre-commit e PyTest, os dois serviços Docker saudáveis e o estado do Git com alterações ainda não adicionadas.

```powershell
.\.venv\Scripts\python.exe -m pytest -q
.\.venv\Scripts\python.exe -m pylint src
.\.venv\Scripts\python.exe -m radon cc src -s
$env:PATH = "$PWD\.venv\Scripts;$env:PATH"
pre-commit install
pre-commit run --all-files
```

Os testes em memória cobrem cadastro, busca e alteração. O teste opcional de MySQL usa tabela temporária isolada para verificar gravação, consulta, alteração e comportamento com nomes repetidos, sem alterar a tabela permanente.

## Docker e MySQL

O Compose define dois serviços MySQL: `principal` na porta 3307 e `replica` na porta 3308. Em 30/11/2026, ambos estavam saudáveis. A consulta `SHOW REPLICA STATUS` mostrou `Replica_IO_Running: Yes` e `Replica_SQL_Running: Yes`. Além da consulta ao banco existente, foi executado posteriormente um teste de cadastro e alteração usando uma tabela temporária da conexão, sem modificar os registros permanentes.

```powershell
docker compose -f infra/compose.yaml up -d
docker compose -f infra/compose.yaml ps
$env:USAR_MYSQL = "true"
$env:DB_HOST = "127.0.0.1"
$env:DB_PORT = "3307"
$env:DB_NAME = "cadastro"
$env:DB_USER = "root"
$env:DB_PASSWORD = "root_lab_2026"
.\.venv\Scripts\python.exe src/main.py
```

Para reproduzir o teste de integração isolado com o banco disponível:

```powershell
$env:MYSQL_INTEGRATION = "1"
.\.venv\Scripts\python.exe -m pytest -q tests/test_mysql_integracao.py
Remove-Item Env:MYSQL_INTEGRATION
```

O script SQL de inicialização só é executado automaticamente quando o volume do MySQL é criado pela primeira vez. O volume existente, usado na verificação, já possuía a tabela; seu esquema pode diferir do script. As credenciais são de laboratório local. A configuração da replicação é uma etapa separada, disponível em `infra/configurar-replicacao.ps1`.

## Colaboração e rastreabilidade

O usuário `loiaf` criou um fork de `rafaelDebarba/GQS`, desenvolveu na branch `feature/gcs-01-repositorio-pessoas` e submeteu o [Pull Request #1](https://github.com/rafaelDebarba/GQS/pull/1). O commit `958e588` separou o armazenamento por um contrato e repositório em memória; o PR foi integrado em 04/11/2026.

No sentido inverso, Rafael enviou o [Pull Request #1 para loiaf/Gqs](https://github.com/loiaf/Gqs/pull/1), com o commit `4d490a1`, integrado por `loiaf` no merge `4510f5a` em 04/11/2026. As páginas dos dois PRs não exibem avaliações formais registradas no GitHub. A integração comprova a colaboração, mas não comprova isoladamente uma revisão formal.

A captura antiga de `git status` mostra a branch `feature/gcs-01-repositorio-pessoas`, baseada no projeto de Rafael, e alterações então não commitadas. A consolidação foi preparada separadamente na branch `codex/consolidacao-projeto`, baseada no `main` do repositório individual. A captura antiga não representa necessariamente o estado atual do Git.

As figuras em `documentos/evidencias/` registram a situação dos PRs e dos serviços Docker. Os dados e resultados indicam o estado observado nas datas de captura, não garantem a situação futura.
