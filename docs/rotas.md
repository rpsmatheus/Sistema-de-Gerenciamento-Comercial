# Páginas e rotas

Referência das 39 rotas do sistema, todas implementadas ao fim da Sprint 7.

- **Rota**: caminho digitado no navegador.
- **Nome**: valor do `name=` no `urls.py`, usado em `{% url 'nome' %}` nos templates e em `reverse('nome')` no código.
- **Situação**: `Feito` quando a rota está implementada e testada.

Todas as rotas, exceto `/login/`, exigem usuário autenticado.

## Acesso e visão geral (app `core`)

| Rota | Nome | Página | Situação |
| --- | --- | --- | --- |
| `/` | `dashboard` | Dashboard com indicadores do mês, alertas e atalhos para os módulos | Feito |
| `/login/` | `login` | Formulário de acesso do gerente | Feito |
| `/logout/` | `logout` | Encerra a sessão (somente POST) | Feito |
| `/admin/` | — | Painel administrativo do Django | Feito |

## Padrão dos cadastros

Unidades, clientes, fornecedores e funcionários seguem o mesmo padrão de quatro rotas.

| Rota | Nome | Página | View genérica |
| --- | --- | --- | --- |
| `/<modulo>/` | `<modulo>_lista` | Listagem com busca e paginação | `ListView` |
| `/<modulo>/novo/` | `<modulo>_criar` | Formulário de cadastro | `CreateView` |
| `/<modulo>/<id>/editar/` | `<modulo>_editar` | Formulário de edição | `UpdateView` |
| `/<modulo>/<id>/excluir/` | `<modulo>_excluir` | Confirmação de exclusão | `DeleteView` |

## Unidades (app `unidades`)

| Rota | Nome | Situação |
| --- | --- | --- |
| `/unidades/` | `unidades_lista` | Feito |
| `/unidades/novo/` | `unidades_criar` | Feito |
| `/unidades/<id>/editar/` | `unidades_editar` | Feito |
| `/unidades/<id>/excluir/` | `unidades_excluir` | Feito |

## Clientes (app `clientes`)

| Rota | Nome | Situação |
| --- | --- | --- |
| `/clientes/` | `clientes_lista` | Feito |
| `/clientes/novo/` | `clientes_criar` | Feito |
| `/clientes/<id>/editar/` | `clientes_editar` | Feito |
| `/clientes/<id>/excluir/` | `clientes_excluir` | Feito |

## Fornecedores (app `fornecedores`)

| Rota | Nome | Situação |
| --- | --- | --- |
| `/fornecedores/` | `fornecedores_lista` | Feito |
| `/fornecedores/novo/` | `fornecedores_criar` | Feito |
| `/fornecedores/<id>/editar/` | `fornecedores_editar` | Feito |
| `/fornecedores/<id>/excluir/` | `fornecedores_excluir` | Feito |

## Funcionários (app `funcionarios`)

| Rota | Nome | Situação |
| --- | --- | --- |
| `/funcionarios/` | `funcionarios_lista` | Feito |
| `/funcionarios/novo/` | `funcionarios_criar` | Feito |
| `/funcionarios/<id>/editar/` | `funcionarios_editar` | Feito |
| `/funcionarios/<id>/excluir/` | `funcionarios_excluir` | Feito |

## Estoque (app `estoque`)

| Rota | Nome | Página | Situação |
| --- | --- | --- | --- |
| `/estoque/` | `estoque_lista` | Itens em estoque, com alerta de estoque baixo | Feito |
| `/estoque/novo/` | `estoque_criar` | Cadastro de produto ou insumo | Feito |
| `/estoque/<id>/editar/` | `estoque_editar` | Edição de item | Feito |
| `/estoque/<id>/excluir/` | `estoque_excluir` | Confirmação de exclusão | Feito |
| `/estoque/<id>/movimentar/` | `estoque_movimentar` | Registro de entrada ou saída | Feito |
| `/estoque/movimentacoes/` | `estoque_movimentacoes` | Histórico de movimentações | Feito |

## Faturamento (app `faturamento`)

| Rota | Nome | Página | Situação |
| --- | --- | --- | --- |
| `/faturamento/` | `faturamento_lista` | Lançamentos, com filtro por unidade e período | Feito |
| `/faturamento/exportar/` | `faturamento_exportar` | Baixa os lançamentos filtrados em CSV | Feito |
| `/faturamento/novo/` | `faturamento_criar` | Novo lançamento | Feito |
| `/faturamento/<id>/editar/` | `faturamento_editar` | Edição de lançamento | Feito |
| `/faturamento/<id>/excluir/` | `faturamento_excluir` | Confirmação de exclusão | Feito |

## Manutenção (app `manutencao`)

| Rota | Nome | Página | Situação |
| --- | --- | --- | --- |
| `/manutencao/` | `manutencao_lista` | Manutenções, com filtro por equipamento e status | Feito |
| `/manutencao/nova/` | `manutencao_criar` | Nova manutenção | Feito |
| `/manutencao/<id>/editar/` | `manutencao_editar` | Edição de manutenção | Feito |
| `/manutencao/<id>/excluir/` | `manutencao_excluir` | Confirmação de exclusão | Feito |
| `/manutencao/equipamentos/` | `equipamentos_lista` | Equipamentos cadastrados | Feito |
| `/manutencao/equipamentos/novo/` | `equipamentos_criar` | Cadastro de equipamento | Feito |
| `/manutencao/equipamentos/<id>/editar/` | `equipamentos_editar` | Edição de equipamento | Feito |
| `/manutencao/equipamentos/<id>/excluir/` | `equipamentos_excluir` | Confirmação de exclusão | Feito |
