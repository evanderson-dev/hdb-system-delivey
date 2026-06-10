# Registro de Implementacao

## Estado atual

A aplicacao base foi clonada em `/HDB/app` e adaptada para executar com Python 3.12 em ambiente WSL.

## Alteracoes realizadas

- Atualizacao das dependencias Python para versoes compativeis com Python 3.12.
- Configuracao de `SECRET_KEY` por variavel de ambiente.
- Configuracao de `DATABASE_URL` por variavel de ambiente.
- Desativacao de `SQLALCHEMY_TRACK_MODIFICATIONS`.
- Criacao automatica das tabelas SQLite ao iniciar a aplicacao.
- Configuracao de logs com envio para syslog quando `/dev/log` estiver disponivel.
- Fallback de logs para console, util em container Docker.
- Registro de eventos de auditoria:
  - login com sucesso;
  - falha de login;
  - possivel forca bruta apos varias falhas;
  - logout;
  - cadastro de usuario;
  - criacao, busca, edicao e exclusao de tarefas;
  - tentativas proibidas de editar ou excluir tarefas de outro usuario;
  - alteracao de nome de usuario;
  - alteracao de senha e falha na alteracao de senha.
- Redirecionamento seguro apos login.
- Protecao de logout com `login_required`.
- Validacao de propriedade da tarefa antes de editar ou excluir.
- Exclusao de tarefa alterada de GET para POST com CSRF.
- Busca de tarefas por palavra-chave.
- Testes automatizados com pytest.
- Analise SAST local com Bandit.
- Arquivos Docker adicionados:
  - `Dockerfile`;
  - `.dockerignore`;
  - `docker-compose.yml`.
- Pipeline GitLab CI/CD inicial adicionado em `.gitlab-ci.yml`.

## Verificacoes executadas

```bash
.venv/bin/python -m pytest -q
```

Resultado:

```text
3 passed
```

```bash
.venv/bin/python -m bandit -r todo_project -x tests
```

Resultado:

```text
No issues identified.
```

Teste HTTP local executado em porta alternativa:

```bash
SECRET_KEY=local-test FLASK_RUN_PORT=5050 ../.venv/bin/python run.py
```

Rotas verificadas:

- `/` retornou `200`.
- `/login` retornou `200`.
- `/all_tasks` retornou `302` para `/login`, confirmando protecao de rota.

## Pendencia observada

O Docker esta instalado no WSL, mas o usuario atual nao possui permissao de acesso ao socket Docker:

```text
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

Para testar o container localmente, ajustar a permissao do usuario no grupo `docker` ou executar os comandos Docker com permissao administrativa.

Comandos previstos apos permissao Docker:

```bash
cd /HDB/app
docker build -t task-manager-flask:local .
docker run --rm -p 5001:5000 \
  -e SECRET_KEY=local-container-secret \
  -e DATABASE_URL=sqlite:////app/todo_project/instance/site.db \
  task-manager-flask:local
```

