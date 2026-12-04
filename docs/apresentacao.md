# Roteiro da apresentação final

Demonstração do sistema em cerca de 15 minutos, mostrando cada módulo funcionando e as alterações chegando ao banco de dados.

## Antes da apresentação

No computador que vai ser usado, na pasta do projeto e com o ambiente virtual ativo:

```bash
git switch main
git pull
python manage.py migrate
python manage.py test
python manage.py carregar_exemplos
python manage.py runserver
```

| Conferir | Esperado |
| --- | --- |
| `python manage.py test` | `Ran 336 tests` e `OK` |
| `python manage.py carregar_exemplos` | O resumo com as nove tabelas e "Dados de exemplo carregados." |
| `http://127.0.0.1:8000/` | A tela de login |
| Internet | Funcionando: o Tailwind é carregado pela internet |

Deixe dois terminais abertos lado a lado: um com o `runserver` e outro com `python manage.py dbshell`, para mostrar o banco. As consultas prontas estão em [`consultas-banco.sql`](consultas-banco.sql).

## Roteiro

| Parte | Tempo | O que mostrar |
| --- | --- | --- |
| 1. Ideia e organização | 2 min | O problema da empresa, o README e o quadro Kanban com as sete sprints concluídas |
| 2. Acesso e dashboard | 2 min | Login, indicadores do mês, painéis de alerta e o menu destacando o módulo aberto |
| 3. Cadastros | 3 min | Cliente com CPF inválido e válido, telefone sem pontuação salvo formatado e a unidade que não pode ser excluída |
| 4. Estoque | 3 min | Saída de um item, o saldo e o histórico no banco, e a saída maior que o saldo sendo recusada |
| 5. Faturamento e manutenção | 3 min | Filtro do mês, totais por unidade, exportação em CSV e uma manutenção mudando de status |
| 6. Qualidade | 2 min | Os 336 testes rodando e o resumo do `carregar_exemplos --so-resumo` |

### 1. Ideia e organização

- Uma empresa de pães artesanais com três unidades e as informações espalhadas em planilhas.
- No GitHub: o README, os milestones das sete sprints e o quadro Kanban com as issues em "Concluído".
- Um pull request qualquer, mostrando a issue ligada por `Closes #N` e a revisão de outro integrante.

### 2. Acesso e dashboard

1. Tente abrir `http://127.0.0.1:8000/clientes/` sem login: o sistema leva à tela de login.
2. Entre. Mostre os quatro cartões do dashboard e explique que os números vêm do banco a cada acesso.
3. Clique em "Estoque baixo": a listagem abre já filtrada, com a mesma quantidade do cartão.
4. Volte e mostre os painéis "Itens para repor" e "Manutenções em aberto", com a etiqueta "Atrasada".

### 3. Cadastros

1. Em Clientes, cadastre um cliente com o CPF `123.456.789-01`: aparece "CPF inválido".
2. Troque para `111.444.777-35` e o telefone para `31988887777`. O cliente é salvo com o telefone `(31) 98888-7777`.
3. No terminal do banco:

   ```sql
   SELECT id, nome, documento, telefone FROM clientes_cliente ORDER BY id DESC LIMIT 3;
   ```

   O cliente aparece com o CPF só com números e o telefone formatado.
4. Em Unidades, tente excluir a Fábrica: o sistema mostra os registros que impedem a exclusão.

### 4. Estoque

1. Registre uma saída de 5 kg de "Farinha de trigo".
2. No terminal do banco:

   ```sql
   SELECT id, nome, quantidade FROM estoque_itemestoque WHERE nome = 'Farinha de trigo';
   SELECT tipo, quantidade, saldo_apos, data FROM estoque_movimentacao ORDER BY id DESC LIMIT 3;
   ```

3. Tente uma saída maior que o saldo: o sistema recusa, e a mesma consulta mostra que nada mudou.

### 5. Faturamento e manutenção

1. Em Faturamento, clique em "Mês passado" e mostre os totais por unidade.
2. Clique em "Exportar CSV" e abra o arquivo no Excel ou no LibreOffice: as mesmas linhas da tela, com o total no final.
3. Em Manutenção, mude a manutenção atrasada da "Câmara fria" para "Em andamento". No dashboard, a etiqueta dela passa de "Atrasada" para "Em andamento".

### 6. Qualidade

```bash
python manage.py test
python manage.py carregar_exemplos --so-resumo
```

Os testes rodam em um banco temporário, criado e apagado a cada execução, sem tocar nos dados reais.

## Depois da apresentação

Para voltar os dados de exemplo ao estado original:

```bash
python manage.py carregar_exemplos
```

Os registros cadastrados durante a apresentação continuam no banco; o comando só restaura os registros de exemplo.
