# 🍞 Sistema de Gerenciamento Comercial e Produtivo

Sistema web para o gerenciamento comercial e produtivo de uma empresa de **pães artesanais**, desenvolvido em **Django** e **PostgreSQL** como projeto da disciplina de Programação Web (UFOP).

O projeto foi concluído em **7 sprints**, com **os sete módulos planejados prontos**: unidades, clientes, fornecedores, funcionários, estoque, faturamento e manutenção. Todos têm listagem com busca e filtros, cadastro, edição e exclusão. O dashboard mostra os indicadores do mês e o que precisa de atenção, e o sistema é coberto por **336 testes automatizados**.

> A ideia nasceu na disciplina de Engenharia de Software II. Nesta versão o sistema foi **reconstruído do zero**, com escopo revisado e usando as tecnologias vistas em Programação Web.

🔗 **Quadro Kanban:** (https://github.com/users/rpsmatheus/projects/3/views/1)

---

## Sumário

1. [Resumo do projeto](#1-resumo-do-projeto)
2. [Ideia geral do sistema](#2-ideia-geral-do-sistema)
3. [Funcionalidades](#3-funcionalidades)
4. [Tecnologias](#4-tecnologias)
5. [Páginas e rotas](#5-páginas-e-rotas)
6. [Modelo de dados](#6-modelo-de-dados)
7. [Arquitetura do código](#7-arquitetura-do-código)
8. [Regras de negócio e validações](#8-regras-de-negócio-e-validações)
9. [Testes automatizados](#9-testes-automatizados)
10. [Histórico das sprints](#10-histórico-das-sprints)
11. [Organização do trabalho no GitHub](#11-organização-do-trabalho-no-github)
12. [Como rodar o projeto](#12-como-rodar-o-projeto)
13. [Como conferir os dados no banco](#13-como-conferir-os-dados-no-banco)
14. [Possíveis evoluções](#14-possíveis-evoluções)
15. [Equipe](#15-equipe)

---

## 1. Resumo do projeto

| Indicador | Pronto | Planejado |
| --- | --- | --- |
| Módulos de negócio | 7 | 7 |
| Tabelas do sistema (models) | 9 | 9 |
| Rotas | 39 | 38 |
| Testes automatizados | 336 | — |
| Sprints concluídas | 7 | 7 |

A rota a mais é a exportação do faturamento em CSV, acrescentada na Sprint 7. O roteiro da apresentação final está em [`docs/apresentacao.md`](docs/apresentacao.md).

---

## 2. Ideia geral do sistema

Uma empresa de pães artesanais com mais de uma unidade precisa acompanhar, no dia a dia, quem são seus clientes e fornecedores, quanto tem de insumo e de produto em estoque, quem trabalha em cada unidade, quanto cada unidade faturou e em que estado estão seus equipamentos, como fornos, masseiras e câmaras frias. Sem um sistema, essas informações ficam espalhadas em planilhas e cadernos.

O sistema centraliza tudo em uma única interface web, de uso do **gerente** da empresa.

---

## 3. Funcionalidades

| Módulo | O que o gerente consegue fazer |
| --- | --- |
| **Autenticação** | Entrar e sair do sistema. Nenhuma página interna abre sem login |
| **Dashboard** | Ver o faturamento do mês, os itens com estoque baixo, as manutenções em aberto e os funcionários ativos; ver os itens para repor e as manutenções em aberto; abrir qualquer módulo |
| **Unidades** | Cadastrar as lojas e a fábrica. Uma unidade com registros ligados a ela não pode ser removida |
| **Clientes** | Cadastrar pessoas e empresas, com CPF ou CNPJ digitado com ou sem pontuação e conferido pelos dígitos verificadores |
| **Fornecedores** | Cadastrar fornecedores com CNPJ conferido pelos dígitos verificadores, contato e observações |
| **Funcionários** | Cadastrar a equipe de cada unidade, com cargo, data de admissão e situação, e filtrar por unidade e situação |
| **Estoque** | Cadastrar produtos e insumos, registrar entradas e saídas, ver o alerta de estoque baixo e o histórico de movimentações |
| **Faturamento** | Lançar o faturamento de cada unidade, ver o total do período, geral e por unidade, e baixar os lançamentos filtrados em CSV para abrir no Excel |
| **Manutenção** | Cadastrar equipamentos, registrar manutenções preventivas e corretivas, acompanhar o status e o custo |

### Recursos comuns a todas as listagens

| Recurso | Descrição |
| --- | --- |
| Busca | Por qualquer parte do texto, sem diferenciar maiúsculas de minúsculas |
| Filtros | Por unidade, tipo, situação, status e período, conforme o módulo |
| Paginação | A busca e os filtros continuam valendo ao trocar de página |
| Mensagens | Confirmação de cada cadastro, edição e exclusão, e avisos de erro em português |
| Páginas de erro | Páginas próprias para endereço inexistente (404) e erro no servidor (500) |
| Exclusão | Página de confirmação antes de remover qualquer registro |
| Listas vazias | Mensagens diferentes para "nada cadastrado" e "nada encontrado" |
| Telefones | Digitados com ou sem pontuação e gravados no padrão (31) 99999-0001 |
| Menu | Destaca o módulo aberto, inclusive nos formulários de cadastro e edição |

---

## 4. Tecnologias

| Camada | Tecnologia |
| --- | --- |
| Linguagem | Python 3 |
| Framework web | Django 5.2 |
| Banco de dados | PostgreSQL, com o driver `psycopg` |
| Configuração | Arquivo `.env`, lido com `python-dotenv`, com os dados de conexão fora do código |
| Front-end | Django Templates, HTML e Tailwind CSS |
| Interatividade | JavaScript (menu responsivo e confirmação de ações) |
| Versionamento | Git e GitHub: issues, pull requests, milestones e quadro Kanban |

### Recursos do Django utilizados

| Recurso | Onde é usado |
| --- | --- |
| Models e ORM | As nove tabelas do sistema; nenhuma consulta escrita em SQL no código |
| Migrations | Uma por app, versionadas no repositório |
| `ForeignKey` com `PROTECT`, `SET_NULL` e `CASCADE` | Ligações entre tabelas, cada uma com o comportamento adequado ao remover o registro principal |
| `TextChoices` | Cargo, situação, tipo de item, unidade de medida, tipo e status de manutenção |
| `UniqueConstraint` e `CheckConstraint` | Regras gravadas no próprio banco: item único por unidade e estoque nunca negativo |
| Class-Based Views genéricas | `ListView`, `CreateView`, `UpdateView`, `DeleteView` e `FormView` |
| ModelForms | Um formulário por entidade, com validações próprias |
| Transações (`transaction.atomic`) e `select_for_update` | Entradas e saídas de estoque gravadas por inteiro ou não gravadas |
| `aggregate` e `annotate` | Totais de faturamento, custo, contagem de manutenções e indicadores do dashboard calculados pelo banco |
| Mixin próprio (`BuscaMixin`) | Busca e paginação reaproveitadas por todas as listagens |
| Filtros de template próprios | `quantidade` (12,5 kg) e `moeda` (R$ 1.234,56) |
| `django.contrib.auth` e `messages` | Login, proteção das páginas e mensagens de feedback |
| Django Admin | Todas as tabelas registradas, com busca e filtros |
| Fixtures | Dados de exemplo para os sete módulos |
| `TestCase` | 259 testes automatizados |

---

## 5. Páginas e rotas

Todas as rotas, exceto `/login/`, exigem usuário autenticado. A lista completa, com o nome de cada rota, está em [`docs/rotas.md`](docs/rotas.md).

| Módulo | Rotas |
| --- | --- |
| Acesso | `/`, `/login/`, `/logout/`, `/admin/` |
| Unidades | `/unidades/`, `/unidades/novo/`, `/unidades/<id>/editar/`, `/unidades/<id>/excluir/` |
| Clientes | `/clientes/`, `/clientes/novo/`, `/clientes/<id>/editar/`, `/clientes/<id>/excluir/` |
| Fornecedores | `/fornecedores/`, `/fornecedores/novo/`, `/fornecedores/<id>/editar/`, `/fornecedores/<id>/excluir/` |
| Funcionários | `/funcionarios/`, `/funcionarios/novo/`, `/funcionarios/<id>/editar/`, `/funcionarios/<id>/excluir/` |
| Estoque | `/estoque/`, `/estoque/novo/`, `/estoque/<id>/editar/`, `/estoque/<id>/excluir/`, `/estoque/<id>/movimentar/`, `/estoque/movimentacoes/` |
| Faturamento | `/faturamento/`, `/faturamento/novo/`, `/faturamento/<id>/editar/`, `/faturamento/<id>/excluir/`, `/faturamento/exportar/` |
| Manutenção | `/manutencao/`, `/manutencao/nova/`, `/manutencao/<id>/editar/`, `/manutencao/<id>/excluir/` |
| Equipamentos | `/manutencao/equipamentos/`, `/manutencao/equipamentos/novo/`, `/manutencao/equipamentos/<id>/editar/`, `/manutencao/equipamentos/<id>/excluir/` |

As listagens aceitam busca pelo parâmetro `q`, como `/clientes/?q=maria`, e filtros próprios de cada módulo, como `/faturamento/?unidade=1&de=2026-11-01&ate=2026-11-30`.

---

## 6. Modelo de dados

```mermaid
erDiagram
    UNIDADE ||--o{ FUNCIONARIO : emprega
    UNIDADE ||--o{ ITEM_ESTOQUE : armazena
    UNIDADE ||--o{ LANCAMENTO : fatura
    UNIDADE ||--o{ EQUIPAMENTO : possui
    FORNECEDOR |o--o{ ITEM_ESTOQUE : fornece
    FORNECEDOR |o--o{ MANUTENCAO : presta
    ITEM_ESTOQUE ||--o{ MOVIMENTACAO : sofre
    EQUIPAMENTO ||--o{ MANUTENCAO : recebe

    UNIDADE {
        string nome UK
        string endereco
        string telefone
    }
    CLIENTE {
        string nome
        string documento UK
        string telefone
        string email
        string endereco
    }
    FORNECEDOR {
        string razao_social
        string nome_fantasia
        string cnpj UK
        string contato
        string telefone
        string email
        text observacoes
    }
    FUNCIONARIO {
        string nome
        int unidade_id FK
        string cargo
        string telefone
        string email
        date data_admissao
        string situacao
    }
    ITEM_ESTOQUE {
        string nome
        string tipo
        string unidade_medida
        int unidade_id FK
        int fornecedor_id FK
        decimal quantidade
        decimal quantidade_minima
    }
    MOVIMENTACAO {
        int item_id FK
        string tipo
        decimal quantidade
        decimal saldo_apos
        datetime data
        string observacao
    }
    LANCAMENTO {
        int unidade_id FK
        date data
        decimal valor
        string descricao
    }
    EQUIPAMENTO {
        string nome
        int unidade_id FK
        string marca_modelo
        date data_aquisicao
        text observacoes
    }
    MANUTENCAO {
        int equipamento_id FK
        string tipo
        string descricao
        date data
        decimal custo
        string status
        int fornecedor_id FK
    }
```

### O que acontece ao remover um registro ligado a outro

| Ligação | `on_delete` | Efeito |
| --- | --- | --- |
| Funcionário, item de estoque, lançamento e equipamento → Unidade | `PROTECT` | A unidade não pode ser removida enquanto tiver esses registros. O sistema mostra quais registros impedem a exclusão |
| Item de estoque e manutenção → Fornecedor | `SET_NULL` | O registro continua existindo, sem fornecedor |
| Movimentação → Item de estoque | `CASCADE` | O histórico do item é removido junto com ele |
| Manutenção → Equipamento | `CASCADE` | O histórico do equipamento é removido junto com ele |

---

## 7. Arquitetura do código

O projeto segue o padrão **MTV** do Django e tem **um app por módulo**. Cada app guarda seus próprios models, formulários, views, rotas, templates, testes e dados de exemplo.

```text
.
├── config/                  configurações e rotas principais
├── core/                    login, dashboard, indicadores, validadores, menu ativo, BuscaMixin, filtro de moeda
│                            e o comando carregar_exemplos
├── unidades/
├── clientes/
├── fornecedores/
├── funcionarios/
├── estoque/                 inclui services.py, com a regra de entradas e saídas
├── faturamento/
├── manutencao/              equipamentos e manutenções, com rotas e views separadas
├── templates/               layout base, menu, componentes comuns e páginas de erro
├── static/                  CSS e JavaScript
└── docs/                    rotas, guia do banco e consultas de demonstração
```

### Peças reutilizadas por todos os módulos

| Peça | Arquivo | O que faz |
| --- | --- | --- |
| Layout base | `templates/base.html` | Menu, mensagens de feedback e rodapé |
| Formulário | `templates/partials/formulario.html` | Desenha qualquer formulário, com erros e campos obrigatórios marcados |
| Busca | `core/mixins.py` | Busca por texto em qualquer listagem, com uma linha de configuração |
| Paginação | `templates/partials/paginacao.html` | Navegação entre páginas, mantendo busca e filtros |
| Exclusão | `templates/cadastros/confirmar_exclusao.html` | Confirmação antes de remover, igual em todos os módulos |
| Moeda | `core/templatetags/core_tags.py` | Valores no formato R$ 1.234,56 |
| Validação de documentos | `core/validadores.py` | Confere os dígitos verificadores de CPF e CNPJ |
| Indicadores | `core/indicadores.py` | Calcula os números e as listas do dashboard |
| Telefone | `core/validadores.py` | Padroniza o telefone nos quatro cadastros que o têm |
| Menu ativo | `core/context_processors.py` | Entrega a todos os templates o módulo aberto, para o menu destacá-lo |
| Dados de exemplo | `core/management/commands/carregar_exemplos.py` | Carrega os sete arquivos de exemplo na ordem certa e mostra o total de cada tabela |

---

## 8. Regras de negócio e validações

| Regra | Módulo | Onde fica |
| --- | --- | --- |
| Nome de unidade não pode repetir | Unidades | Banco e formulário |
| Unidade com registros ligados não pode ser removida | Unidades | Banco (`PROTECT`) e view |
| CPF com 11 ou CNPJ com 14 dígitos, com dígitos verificadores corretos, gravado só com números | Clientes | Formulário |
| CNPJ com 14 dígitos, dígitos verificadores corretos e único | Fornecedores | Formulário e banco |
| Telefone com DDD, com 10 ou 11 dígitos, gravado no padrão (31) 99999-0001 | Unidades, clientes, fornecedores e funcionários | Formulário |
| Data de admissão não pode estar no futuro | Funcionários | Formulário |
| Mesmo item não pode repetir na mesma unidade | Estoque | Banco (`UniqueConstraint`) |
| A quantidade em estoque só muda por entradas e saídas | Estoque | Formulário e serviço |
| Saída maior que o saldo é bloqueada, sem alterar nada | Estoque | Serviço, com transação e trava de linha |
| Estoque nunca fica negativo | Estoque | Banco (`CheckConstraint`) |
| Lançamento de faturamento com valor maior que zero e sem data futura | Faturamento | Model e formulário |
| Data de aquisição de equipamento não pode estar no futuro | Manutenção | Formulário |
| Manutenção concluída não pode ter data no futuro | Manutenção | Formulário |

### A regra do estoque

Toda entrada ou saída passa pela função `registrar_movimentacao`, em `estoque/services.py`:

1. Abre uma **transação**: o saldo do item e o histórico são gravados juntos, ou nada é gravado.
2. **Trava a linha do item** no banco com `select_for_update`. Se duas pessoas registrarem saídas ao mesmo tempo, a segunda espera e enxerga o saldo atualizado.
3. Recusa a saída que deixaria o estoque negativo.
4. Atualiza o saldo e grava a movimentação com o saldo resultante.

---

## 9. Testes automatizados

```bash
python manage.py test
```

| App | Testes | O que cobrem |
| --- | --- | --- |
| `core` | 77 | Login, logout, proteção das páginas, dashboard, indicadores, alertas, validação de CPF, CNPJ e telefone, menu ativo, páginas de erro, comando de dados de exemplo, documentação das rotas, busca e formato de moeda |
| `unidades` | 28 | Cadastro, busca e proteção contra exclusão |
| `clientes` | 38 | Cadastro, dígitos verificadores de CPF e CNPJ, dados de exemplo e busca |
| `fornecedores` | 29 | Cadastro, dígitos verificadores do CNPJ, dados de exemplo e busca |
| `funcionarios` | 26 | Cadastro, ligação com a unidade, filtros e paginação |
| `estoque` | 61 | Regras dos models, serviço de movimentação, páginas, filtros e histórico |
| `faturamento` | 33 | Cadastro, validações, filtros, totais e exportação em CSV |
| `manutencao` | 44 | Equipamentos, manutenções, filtros, status e custos |
| **Total** | **336** | |

Os testes rodam em um banco temporário, criado e apagado pelo Django a cada execução, sem tocar nos dados reais.

---

## 10. Histórico das sprints

| Sprint | Entregas |
| --- | --- |
| **1 — Planejamento e base** | README, rotas documentadas, Kanban, milestones, modelos de issue e de PR, guia de contribuição, projeto Django, layout com Tailwind, login e dashboard |
| **Migração** | Troca do SQLite pelo PostgreSQL, por recomendação da professora, com guia de instalação e dados de conexão em `.env` |
| **2 — Primeiros cadastros** | Componentes reutilizáveis de formulário, paginação e exclusão; cadastros de unidades e clientes |
| **3 — Cadastros restantes** | Busca reutilizável em todas as listagens; cadastros de fornecedores e funcionários; primeira ligação entre tabelas |
| **4 — Estoque** | Itens por unidade, entradas e saídas com transação, bloqueio de estoque negativo, alerta de estoque baixo e histórico |
| **5 — Faturamento e manutenção** | Lançamentos com totais por período e por unidade; equipamentos e manutenções com status e custo; aviso automático de exclusão de unidades |
| **6 — Dashboard e qualidade** | Indicadores do mês e painéis de alerta no dashboard; conferência dos dígitos verificadores de CPF e CNPJ; páginas de erro próprias; 45 testes novos |
| **7 — Finalização** | Comando `carregar_exemplos`; telefones padronizados; menu destacando o módulo aberto; exportação do faturamento em CSV; documentação final e roteiro da apresentação; 32 testes novos |

---

## 11. Organização do trabalho no GitHub

Toda mudança seguiu o mesmo fluxo:

1. Cada tarefa é uma **issue**, com responsável, etiqueta do módulo e milestone da sprint.
2. A tarefa é feita em uma **branch** própria, criada a partir da `main`.
3. O trabalho é dividido em **commits** pequenos e padronizados (`feat:`, `fix:`, `docs:`, `test:`, `style:`, `chore:`).
4. Um **pull request** liga a branch à issue com `Closes #N`.
5. Outro integrante **revisa**: baixa a branch, roda os testes e testa no navegador.
6. Depois do **merge**, a issue fecha sozinha e o cartão vai para "Concluído" no Kanban.

| Ferramenta | Uso |
| --- | --- |
| Quadro Kanban (GitHub Projects) | Backlog, A fazer, Em andamento, Em revisão e Concluído |
| Milestones | Um por sprint, com prazo e barra de progresso |
| Etiquetas | Uma por módulo, mais `bug`, `documentação` e `configuração` |
| Modelos de issue e de PR | Descrição, critérios de aceite e lista de verificação padronizados |
| [`CONTRIBUTING.md`](CONTRIBUTING.md) | Regras de branch, commit, revisão e padrões de código |

Em cada sprint, as tarefas foram divididas em etapas com dependências claras, e pessoas de módulos diferentes trabalharam ao mesmo tempo. Os cinco integrantes tiveram tarefas de código e de revisão.

---

## 12. Como rodar o projeto

Pré-requisitos: **Python 3.10+**, **Git** e **PostgreSQL**. A criação do banco e do usuário está em [`docs/banco-de-dados.md`](docs/banco-de-dados.md).

```bash
git clone https://github.com/rpsmatheus/Sistema-de-Gerenciamento-Comercial.git
cd Sistema-de-Gerenciamento-Comercial

python -m venv venv
source venv/bin/activate          # Windows: venv\Scripts\activate

pip install -r requirements.txt
cp .env.example .env              # Windows: copy .env.example .env

python manage.py migrate
python manage.py createsuperuser
python manage.py carregar_exemplos
python manage.py runserver
```

Acesse `http://127.0.0.1:8000/` e entre com o usuário criado.

### Comandos úteis

| Comando | O que faz |
| --- | --- |
| `python manage.py test` | Roda os testes automatizados |
| `python manage.py makemigrations` | Gera migrations depois de alterar um model |
| `python manage.py migrate` | Aplica as migrations no banco |
| `python manage.py carregar_exemplos` | Carrega os dados de exemplo dos sete módulos e mostra quantos registros há em cada tabela |
| `python manage.py carregar_exemplos --so-resumo` | Só mostra quantos registros há em cada tabela, sem carregar nada |
| `python manage.py dbshell` | Abre o terminal do PostgreSQL com os dados do `.env` |
| `python manage.py runserver --insecure` | Com `DEBUG=False` no `.env`, mostra as páginas de erro próprias sem perder o CSS |

---

## 13. Como conferir os dados no banco

Tudo o que é feito nas telas é gravado no PostgreSQL. Há duas formas de ver isso.

### Pelo terminal

Com o ambiente virtual ativo, na pasta do projeto:

```bash
python manage.py dbshell
```

O comando abre o `psql` já conectado ao banco `sistema_paes`. Algumas consultas:

```sql
\dt
SELECT id, nome, documento, criado_em FROM clientes_cliente ORDER BY id DESC LIMIT 5;
SELECT id, nome, quantidade, quantidade_minima FROM estoque_itemestoque ORDER BY id;
```

Para sair, digite `\q`. Outras consultas prontas, comentadas, estão em [`docs/consultas-banco.sql`](docs/consultas-banco.sql).

### Pelo pgAdmin

1. Abra o pgAdmin e crie uma conexão com host `localhost`, porta `5432`, usuário `paes` e a senha do `.env`.
2. Navegue até **Databases → sistema_paes → Schemas → public → Tables**.
3. Clique com o botão direito em uma tabela, como `clientes_cliente`, e escolha **View/Edit Data → All Rows**.
4. Depois de uma alteração no sistema, aperte **F5** na grade para ver o dado novo.

### Nomes das tabelas

| Tabela | Conteúdo |
| --- | --- |
| `unidades_unidade` | Unidades |
| `clientes_cliente` | Clientes |
| `fornecedores_fornecedor` | Fornecedores |
| `funcionarios_funcionario` | Funcionários |
| `estoque_itemestoque` | Itens de estoque e saldo atual |
| `estoque_movimentacao` | Entradas e saídas |
| `faturamento_lancamento` | Lançamentos de faturamento |
| `manutencao_equipamento` | Equipamentos |
| `manutencao_manutencao` | Manutenções |
| `auth_user` | Usuários do sistema, com a senha criptografada |
| `django_migrations` | Migrations já aplicadas |

---

## 14. Possíveis evoluções

O escopo planejado foi entregue. Ficam como ideias para uma continuação:

| Ideia | O que acrescentaria |
| --- | --- |
| Perfis de acesso | Atendente, padeiro e gerente vendo só os módulos de cada função |
| Pedidos de clientes | Encomendas ligadas a clientes, com baixa automática no estoque |
| Relatórios em PDF | Faturamento e manutenções por período, prontos para imprimir |
| Publicação em servidor | Sistema acessível pela internet, com `DEBUG=False` e arquivos estáticos servidos pelo servidor web |

---

## 15. Equipe

- Brenda Gabrielle
- Diogo Campos
- Matheus Rodrigues
- Pedro Henrique Gomes
- Thiago Henrique

---

Projeto acadêmico desenvolvido para a disciplina de Programação Web — Universidade Federal de Ouro Preto (UFOP).
