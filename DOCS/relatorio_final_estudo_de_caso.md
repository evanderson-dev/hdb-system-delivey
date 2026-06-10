# Sistema Seguro de Gerenciamento de Tarefas com Flask, Docker e DevSecOps

> Rascunho editável para conversão posterior em DOCX/PDF.  
> Substituir os blocos `[INSERIR PRINT ...]` pelas imagens capturadas das etapas.

## 1. Contexto e objetivo

Este estudo de caso teve como objetivo aplicar conceitos de SDLC, DevOps, desenvolvimento seguro, containers, CI/CD, SAST, DAST e monitoramento em uma aplicação web simples. O enunciado apresenta uma inconsistência entre "sistema de pedidos de delivery" e "sistema de gerenciamento de tarefas pessoais". Como o repositório base indicado e os requisitos práticos apontam para uma aplicação de tarefas, a implementação foi conduzida sobre um sistema de gerenciamento de tarefas pessoais em Flask.

A aplicação base utilizada foi:

```text
https://github.com/AdityaBagad/Task-Manager-using-Flask.git
```

O projeto foi executado em ambiente Linux via WSL no Windows 11, utilizando Python 3.12, Flask, SQLite, Docker e pipeline GitLab CI/CD.

### Objetivos específicos

- Garantir autenticação antes de qualquer ação protegida.
- Permitir cadastro, login, logout e alteração de senha.
- Permitir criação, visualização, edição, exclusão e busca de tarefas.
- Registrar logs de autenticação e ações relevantes via syslog ou console.
- Aplicar medidas básicas de segurança no código.
- Criar testes automatizados.
- Preparar a aplicação para execução em container Docker.
- Criar pipeline CI/CD com testes, SAST, análise de dependências, build e DAST.
- Documentar resultados e lições aprendidas.

[INSERIR PRINT 1 - Aplicação executando no navegador]

## 2. Requisitos e arquitetura

### Requisitos funcionais implementados

| Requisito | Status |
| --- | --- |
| Autenticação obrigatória antes de ações protegidas | Concluído |
| Cadastro e login de usuários | Concluído |
| Logout protegido | Concluído |
| Criação de tarefas | Concluído |
| Visualização de tarefas | Concluído |
| Edição de tarefas | Concluído |
| Exclusão de tarefas | Concluído |
| Busca de tarefas por palavra-chave | Concluído |
| Registro de sucesso e falha de autenticação | Concluído |
| Registro de eventos suspeitos, como possível força bruta | Concluído |

### Requisitos não funcionais implementados

| Requisito | Status |
| --- | --- |
| Execução local em WSL/Linux | Concluído |
| Dependências reproduzíveis em `requirements.txt` | Concluído |
| Testes automatizados com pytest | Concluído |
| Análise estática com Bandit | Concluído |
| Dockerfile para containerização | Concluído |
| Pipeline CI/CD GitLab | Concluído |
| Análise de dependências no pipeline | Configurada |
| DAST com OWASP ZAP no pipeline | Configurado |
| Teste local do Docker | Pendente por permissão do usuário no socket Docker |

### Arquitetura da solução

A aplicação foi organizada em três camadas principais:

- Front-end: páginas HTML, CSS, Bootstrap e JavaScript servidas pelo Flask.
- Back-end: aplicação Python com Flask, Flask-Login, Flask-WTF, Flask-Bcrypt e Flask-SQLAlchemy.
- Persistência: banco SQLite local, configurável por variável de ambiente.

Também foram adicionados:

- Logs de auditoria enviados ao syslog quando `/dev/log` estiver disponível.
- Fallback de logs para console, útil em containers.
- Configuração de `SECRET_KEY` e `DATABASE_URL` por variáveis de ambiente.
- Dockerfile e `docker-compose.yml` para execução containerizada.
- `.gitlab-ci.yml` com etapas de teste, SAST, análise de dependências, build, review, stage e DAST.

[INSERIR PRINT 2 - Estrutura do projeto no VS Code ou terminal]

## 3. Desenvolvimento seguro da aplicação

Durante a análise do código base, foram encontrados pontos que exigiam melhoria para atender ao estudo de caso. As dependências originais apresentavam conflito de versões com Python 3.12, principalmente entre Flask e Jinja2. O arquivo `requirements.txt` foi atualizado para versões compatíveis.

Também foram implementadas melhorias de segurança:

- Remoção da chave secreta fixa no código, substituída por `SECRET_KEY`.
- Uso de `DATABASE_URL` para configurar o banco.
- Criação automática das tabelas SQLite na inicialização.
- Proteção de rotas sensíveis com `login_required`.
- Registro de eventos de autenticação com sucesso e falha.
- Registro de possível força bruta após múltiplas falhas de login pelo mesmo IP.
- Validação de propriedade antes de editar ou excluir uma tarefa.
- Alteração da exclusão de tarefas de método GET para POST com CSRF.
- Redirecionamento seguro após login.
- Hash de senhas com Flask-Bcrypt.

Os principais eventos registrados em log foram:

```text
auth_success
auth_failure
possible_bruteforce
logout
user_registered
task_created
task_search
task_updated
task_deleted
task_update_forbidden
task_delete_forbidden
password_changed
password_change_failure
```

[INSERIR PRINT 3 - Tela de login]

[INSERIR PRINT 4 - Tentativa de acessar rota protegida redirecionando para login]

[INSERIR PRINT 5 - Tela de tarefas com busca]

## 4. Testes, SAST e resultados locais

Foram criados testes automatizados com pytest para validar os fluxos mais importantes da aplicação:

- Rota de tarefas redireciona para login quando o usuário não está autenticado.
- Usuário consegue cadastrar, autenticar, criar, buscar e excluir tarefa.
- Usuário não consegue alterar tarefa pertencente a outro usuário.

Comando executado:

```bash
.venv/bin/python -m pytest -q
```

Resultado:

```text
3 passed
```

Também foi executada análise estática de segurança com Bandit:

```bash
.venv/bin/python -m bandit -r todo_project -x tests
```

Resultado:

```text
No issues identified.
```

Além disso, a aplicação foi executada localmente em uma porta alternativa para teste HTTP:

```bash
SECRET_KEY=local-test FLASK_RUN_PORT=5050 ../.venv/bin/python run.py
```

Rotas verificadas:

| Rota | Resultado |
| --- | --- |
| `/` | 200 |
| `/login` | 200 |
| `/all_tasks` | 302 para `/login` |

[INSERIR PRINT 6 - Saída do pytest]

[INSERIR PRINT 7 - Saída do Bandit]

## 5. Docker e CI/CD

A aplicação foi preparada para execução em container por meio dos arquivos:

```text
Dockerfile
.dockerignore
docker-compose.yml
```

O Dockerfile utiliza imagem `python:3.12-slim`, instala as dependências do projeto, cria um usuário não privilegiado para execução da aplicação e expõe a porta 5000.

O teste local de build Docker foi iniciado, mas não pôde ser concluído porque o usuário atual do WSL não possui permissão para acessar o socket Docker:

```text
permission denied while trying to connect to the docker API at unix:///var/run/docker.sock
```

Após ajuste de permissão, o container poderá ser testado com:

```bash
cd /HDB/app
docker build -t task-manager-flask:local .
docker run --rm -p 5001:5000 \
  -e SECRET_KEY=local-container-secret \
  -e DATABASE_URL=sqlite:////app/todo_project/instance/site.db \
  task-manager-flask:local
```

[INSERIR PRINT 8 - Build ou execução Docker após ajustar permissão]

### Pipeline CI/CD

Foi criado o arquivo `.gitlab-ci.yml` com as seguintes etapas:

| Stage | Objetivo |
| --- | --- |
| `test` | Instalar dependências de desenvolvimento e executar pytest |
| `sast` | Executar Bandit e gerar relatório JSON |
| `dependency_check` | Executar OWASP Dependency-Check |
| `build` | Construir imagem Docker |
| `review` | Representar ambiente temporário para merge request |
| `stage` | Deploy manual em ambiente de stage |
| `dast` | Executar OWASP ZAP contra a URL de stage |

Resumo do pipeline:

```yaml
stages:
  - test
  - sast
  - dependency_check
  - build
  - review
  - stage
  - dast

unit_tests:
  stage: test
  script:
    - pytest -q

bandit_sast:
  stage: sast
  script:
    - bandit -r todo_project -x tests -f json -o bandit-report.json

dependency_check:
  stage: dependency_check
  script:
    - dependency-check.sh --project "task-manager-flask" --scan . --format HTML --out .

docker_build:
  stage: build
  script:
    - docker build -t task-manager-flask:$CI_COMMIT_SHORT_SHA .

zap_dast:
  stage: dast
  script:
    - zap-baseline.py -t "$STAGE_URL" -r zap-report.html
```

[INSERIR PRINT 9 - Pipeline GitLab ou arquivo .gitlab-ci.yml no editor]

## 6. Análise de ameaças e mitigações

| Ameaça | Mitigação aplicada |
| --- | --- |
| Acesso não autenticado a tarefas | Uso de `login_required` |
| Senhas em texto puro | Hash com Flask-Bcrypt |
| Edição/exclusão de tarefa de outro usuário | Validação de propriedade da tarefa |
| CSRF em exclusão de tarefas | Exclusão via POST com Flask-WTF |
| Segredo fixo no código | Uso de variável `SECRET_KEY` |
| Força bruta no login | Logs de falha e evento `possible_bruteforce` |
| Dependências vulneráveis | Dependency-Check configurado no pipeline |
| Vulnerabilidades web em execução | OWASP ZAP configurado para DAST no stage |

## 7. Monitoramento pós-implantação

Para monitoramento pós-implantação, a abordagem recomendada é utilizar logs da aplicação como fonte de eventos de segurança. Como a aplicação registra falhas de login e possíveis tentativas de força bruta, ferramentas como Wazuh ou Fail2ban podem ser configuradas para gerar alertas.

Recomendação principal:

- Wazuh para centralização, correlação e alerta de eventos de segurança.

Alternativa leve:

- Fail2ban para bloquear IPs com múltiplas falhas de autenticação.

Exemplo de regra lógica:

```text
Se o evento auth_failure ocorrer 5 vezes para o mesmo IP em curto intervalo,
gerar alerta de possível ataque de força bruta.
```

[INSERIR PRINT 10 - Exemplo de log ou desenho simples do monitoramento]

## 8. Resultados e lições aprendidas

O estudo de caso permitiu aplicar conceitos de desenvolvimento seguro e DevSecOps em uma aplicação Flask real. A aplicação base foi adaptada para um ambiente moderno com Python 3.12, recebeu melhorias de autenticação, auditoria, proteção contra ações indevidas e testes automatizados.

Resultados alcançados:

- Aplicação executando localmente no WSL.
- Rotas protegidas por autenticação.
- Logs de segurança implementados.
- Busca de tarefas implementada.
- Testes automatizados criados e aprovados.
- Bandit executado sem identificar problemas.
- Dockerfile e compose criados.
- Pipeline CI/CD configurado com testes, SAST, análise de dependências, build, stage e DAST.

Lições aprendidas:

- Projetos base antigos podem exigir atualização de dependências antes de qualquer implementação.
- Segurança deve ser considerada desde as rotas e métodos HTTP até logs e pipeline.
- Logs de autenticação são fundamentais para detectar abuso e possíveis ataques de força bruta.
- Testes automatizados ajudam a validar rapidamente requisitos e evitar regressões.
- CI/CD facilita a repetição das verificações de qualidade e segurança.

## 9. Arquivos principais da entrega

```text
/HDB/app/requirements.txt
/HDB/app/requirements-dev.txt
/HDB/app/todo_project/run.py
/HDB/app/todo_project/todo_project/__init__.py
/HDB/app/todo_project/todo_project/routes.py
/HDB/app/todo_project/todo_project/models.py
/HDB/app/todo_project/todo_project/forms.py
/HDB/app/todo_project/todo_project/templates/all_tasks.html
/HDB/app/tests/test_app.py
/HDB/app/Dockerfile
/HDB/app/docker-compose.yml
/HDB/app/.gitlab-ci.yml
/HDB/DOCS/planejamento_estudo_de_caso.md
/HDB/DOCS/registro_implementacao.md
/HDB/DOCS/relatorio_final_estudo_de_caso.md
```

## 10. Pendências para fechamento final

- Inserir prints das etapas críticas no DOCX.
- Ajustar permissão Docker no WSL para validar build e execução do container.
- Executar Dependency-Check e OWASP ZAP em ambiente com Docker liberado.
- Subir o projeto para GitLab, executar pipeline e capturar prints.
- Revisar tamanho final do documento para manter no limite de 4 páginas antes da conversão para PDF.

