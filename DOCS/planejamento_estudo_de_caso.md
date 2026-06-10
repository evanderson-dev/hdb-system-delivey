# Planejamento do Estudo de Caso

## 1. Leitura do enunciado e premissas

O arquivo `DOCS/estudo_de_caso.md` descreve um estudo de caso de SDLC, DevOps, DevSecOps, Docker, CI/CD, SAST, DAST, monitoramento e entrega final em PDF.

Existe uma inconsistência no texto: o título e a seção de arquitetura citam um sistema de pedidos de delivery, mas a introdução, os requisitos e o repositório base indicado citam um sistema de gerenciamento de tarefas pessoais. Para manter aderência ao material fornecido, adotaremos como escopo principal uma aplicação web de gerenciamento de tarefas pessoais em Flask, adaptada a partir do repositório base indicado:

`https://github.com/AdityaBagad/Task-Manager-using-Flask.git`

Caso seja necessário defender essa decisão no relatório, a justificativa será: o repositório base e os requisitos funcionais obrigatórios do enunciado apontam para tarefas pessoais; portanto, a entrega será estruturada sobre esse domínio, mantendo os requisitos de autenticação, logs, Docker, pipeline e segurança.

## 2. Objetivo da entrega

Construir, empacotar, testar, analisar e documentar uma aplicação Flask de gerenciamento de tarefas pessoais com autenticação obrigatória, logs via syslog, pipeline CI/CD, análise estática, análise de dependências, análise dinâmica com OWASP ZAP, proposta de monitoramento e relatório final em PDF.

## 3. Escopo funcional

Requisitos funcionais:

- Autenticar usuário antes de qualquer ação protegida.
- Registrar usuário ou disponibilizar usuário inicial de teste, conforme a aplicação base permitir.
- Criar tarefas.
- Visualizar tarefas.
- Editar tarefas.
- Excluir tarefas.
- Pesquisar tarefas por palavra-chave.
- Registrar eventos importantes da aplicação em log.
- Registrar sucesso e falha de autenticação.
- Registrar eventos suspeitos, como múltiplas falhas de login.

Requisitos não funcionais:

- Aplicação deve executar em Linux/WSL e em container Docker.
- Aplicação deve ter configuração reproduzível por `requirements.txt`.
- Senhas devem ser armazenadas com hash seguro.
- Rotas protegidas devem exigir sessão autenticada.
- Segredos devem ser configuráveis por variável de ambiente.
- Logs devem ser gerados em formato útil para auditoria.
- Pipeline deve executar testes e análises de segurança.
- O relatório final deve ter no máximo 4 páginas.

## 4. Arquitetura proposta

Componentes:

- Front-end: HTML, CSS e JavaScript servidos pelo Flask.
- Back-end: Python com Flask.
- Banco de dados: SQLite para ambiente acadêmico/local, salvo em volume quando executado via Docker.
- Autenticação: sessão Flask com senha hasheada.
- Logs: integração com syslog local e fallback para console quando executado em container.
- Container: Dockerfile para empacotar a aplicação.
- CI/CD: `.gitlab-ci.yml`, com alternativa futura para GitHub Actions se o ambiente GitLab ficar pesado.

Fluxo principal:

1. Usuário acessa a aplicação.
2. Aplicação redireciona para login caso o usuário não esteja autenticado.
3. Usuário autentica.
4. Sistema registra sucesso ou falha no syslog.
5. Usuário gerencia tarefas.
6. Sistema registra ações relevantes.
7. Pipeline valida código, testes e segurança.
8. Aplicação containerizada é analisada pelo OWASP ZAP.

## 5. Ameaças e mitigações

| Ameaça | Risco | Mitigação |
| --- | --- | --- |
| Acesso sem autenticação | Exposição de tarefas privadas | Decorator `login_required` em todas as rotas protegidas |
| Senhas em texto puro | Comprometimento de credenciais | Hash de senha com Werkzeug |
| Força bruta no login | Descoberta de senha | Log de falhas, limitação simples por IP/sessão e recomendação de Fail2ban/Wazuh |
| CSRF | Ações indevidas autenticadas | Uso de tokens CSRF se Flask-WTF for adotado ou validação mínima nos formulários |
| Injeção SQL | Vazamento ou alteração de dados | ORM ou queries parametrizadas |
| Segredos no código | Vazamento de chave da aplicação | Uso de variáveis de ambiente |
| Dependências vulneráveis | Exploração por biblioteca insegura | OWASP Dependency-Check no pipeline |
| Falhas web comuns | XSS, headers ausentes, exposição indevida | Testes com OWASP ZAP, validação de entrada e headers básicos |

## 6. Plano de execução

### Etapa 1 - Preparação do projeto

- Clonar o repositório base dentro do workspace.
- Avaliar estrutura, dependências, rotas, banco e templates.
- Definir se a base será mantida integralmente ou se criaremos uma versão limpa inspirada nela.
- Criar ambiente virtual Python.
- Executar a aplicação localmente.

Evidências para o relatório:

- Print da aplicação rodando.
- Print da estrutura do projeto ou terminal com execução inicial.

### Etapa 2 - Requisitos e segurança inicial

- Garantir autenticação antes de qualquer ação.
- Implementar ou corrigir hash de senha.
- Adicionar logs de autenticação e ações principais.
- Configurar segredo via variável de ambiente.
- Revisar rotas públicas e protegidas.

Evidências:

- Print de login.
- Print de tentativa de acesso sem autenticação.
- Trecho de log com login bem-sucedido e falha.

### Etapa 3 - CRUD e busca de tarefas

- Validar criação, edição, exclusão e listagem de tarefas.
- Implementar busca por palavra-chave se não existir.
- Criar testes automatizados para fluxos principais.

Evidências:

- Print da tela de tarefas.
- Print da busca funcionando.
- Saída dos testes.

### Etapa 4 - Docker

- Criar `Dockerfile`.
- Criar `.dockerignore`.
- Opcionalmente criar `docker-compose.yml` para facilitar execução.
- Testar aplicação em container.

Evidências:

- Print do container rodando.
- Print da aplicação acessada pelo navegador.

### Etapa 5 - CI

- Criar `.gitlab-ci.yml`.
- Stages iniciais: `lint`, `test`, `sast`, `dependency_check`, `build`.
- Executar testes automatizados.
- Executar Bandit.
- Executar OWASP Dependency-Check.

Evidências:

- Print do pipeline.
- Trecho do `.gitlab-ci.yml`.
- Resultados de testes e análises.

### Etapa 6 - DAST

- Subir aplicação em container.
- Executar OWASP ZAP via Docker contra a URL da aplicação.
- Gerar relatório.
- Corrigir achados relevantes e repetir análise.

Evidências:

- Print do ZAP ou saída do comando.
- Resumo dos alertas encontrados e mitigados.

### Etapa 7 - CD e ambientes

- Documentar branches `development`, `stage` e `production`.
- Definir jobs de review, stage e deploy manual.
- Incluir DAST no ambiente de stage.

Evidências:

- Trecho final do pipeline.
- Print de job manual ou ambiente, se disponível.

### Etapa 8 - Monitoramento

- Pesquisar e justificar ferramenta de monitoramento.
- Recomendação principal: Wazuh ou Fail2ban para alertas baseados em logs de autenticação.
- Como alternativa mais leve: Promtail/Loki/Grafana para centralização e visualização de logs.
- Documentar regra de alerta para múltiplas falhas de login.

Evidências:

- Print ou diagrama simples da solução de monitoramento.
- Exemplo de log monitorado.

### Etapa 9 - Relatório final

- Consolidar evidências.
- Reduzir texto para no máximo 4 páginas.
- Incluir versão final do pipeline `.gitlab-ci.yml`.
- Gerar PDF.

## 7. Estrutura sugerida do relatório final

Título: Sistema Seguro de Gerenciamento de Tarefas com Flask, Docker e DevSecOps

Página 1:

- Contexto e objetivo.
- Requisitos funcionais e não funcionais.
- Arquitetura resumida.
- Tecnologias utilizadas.

Página 2:

- Desenvolvimento da aplicação.
- Autenticação obrigatória.
- Logs via syslog.
- Dockerização.
- Prints principais da aplicação.

Página 3:

- Pipeline CI/CD.
- Testes automatizados.
- Bandit.
- OWASP Dependency-Check.
- OWASP ZAP.
- Prints dos resultados.

Página 4:

- Monitoramento pós-implantação.
- Principais ameaças e mitigações.
- Resultados alcançados.
- Lições aprendidas.
- Conteúdo final ou resumo do `.gitlab-ci.yml`.

Observação: se o arquivo `.gitlab-ci.yml` ficar grande demais para caber nas 4 páginas, colocaremos no relatório uma versão compacta legível e manteremos o arquivo completo no repositório como artefato de entrega.

## 8. Por onde começar

O melhor primeiro passo é preparar a aplicação base:

1. Clonar o repositório indicado para uma pasta de aplicação, por exemplo `app/`.
2. Criar e ativar um ambiente virtual Python.
3. Instalar dependências.
4. Executar a aplicação localmente.
5. Auditar rapidamente rotas, autenticação e modelo de dados.

Comandos iniciais previstos:

```bash
cd /HDB
git clone https://github.com/AdityaBagad/Task-Manager-using-Flask.git app
cd app
python3 -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
python run.py
```

Depois dessa validação, iniciaremos as alterações de segurança e logging.

## 9. Entregáveis do repositório

Ao final, o repositório deve conter:

- Código-fonte da aplicação Flask.
- `requirements.txt`.
- Testes automatizados.
- `Dockerfile`.
- `.dockerignore`.
- `docker-compose.yml`, se útil.
- `.gitlab-ci.yml`.
- Relatórios ou saídas de Bandit, Dependency-Check e ZAP.
- Documentação em `DOCS/`.
- Relatório final em PDF.

