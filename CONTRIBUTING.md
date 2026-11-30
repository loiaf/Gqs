# Contribuindo

## Preparação do ambiente

Crie o ambiente virtual e instale as dependências conforme o [README](README.md). Em seguida, instale os hooks locais:

```powershell
pre-commit install
```

## Padrões de código

- Mantenha a separação entre interface, regras de negócio e repositórios.
- Use nomes em `snake_case` para funções e variáveis; preserve a API didática existente quando necessário.
- Inclua docstrings e testes para mudanças de comportamento.
- Não versione ambientes virtuais, caches, arquivos `.env`, credenciais reais ou dados pessoais.

## Verificações obrigatórias

Antes de abrir um Pull Request, execute:

```powershell
python -m pytest -q
python -m pylint src
python -m radon cc src -s
pre-commit run --all-files
```

Corrija os apontamentos relevantes antes de integrar. Mudanças de infraestrutura devem também ser validadas com `docker compose -f infra/compose.yaml config`.

## Branches, commits e Pull Requests

1. Atualize a `main` e crie uma branch descritiva, por exemplo `feat/consulta-pessoas` ou `fix/alteracao-cadastro`.
2. Faça alterações pequenas, testáveis e relacionadas ao objetivo da branch.
3. Use mensagens no padrão convencional: `feat:`, `fix:`, `refactor:`, `test:`, `docs:` ou `chore:`.
4. Envie a branch ao repositório remoto e abra um Pull Request descrevendo objetivo, testes executados e impactos.
5. Solicite revisão, responda aos comentários e integre somente após aprovação.

Cada commit deve registrar uma mudança real e identificável. O histórico é uma evidência do desenvolvimento: não reescreva datas, autoria ou alterações apenas para cumprir quantidade de commits.
