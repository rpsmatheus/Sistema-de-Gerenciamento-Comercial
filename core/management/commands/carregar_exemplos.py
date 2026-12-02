"""Carrega os dados de exemplo dos sete módulos com um só comando.

Uso:
    python manage.py carregar_exemplos               carrega e mostra o resumo
    python manage.py carregar_exemplos --so-resumo   só mostra o resumo

Substitui a linha comprida:
    python manage.py loaddata unidades clientes fornecedores funcionarios estoque faturamento manutencao

Os arquivos são carregados na ordem certa: primeiro as unidades e os
fornecedores, de quem os outros dependem. Rodar o comando de novo não
duplica nada: cada registro tem um "pk" fixo e é atualizado.
"""
from django.apps import apps
from django.core.management import call_command
from django.core.management.base import BaseCommand

# Ordem de carga: um arquivo só pode apontar para registros já carregados.
FIXTURES = [
    'unidades',
    'clientes',
    'fornecedores',
    'funcionarios',
    'estoque',
    'faturamento',
    'manutencao',
]

# Tabelas mostradas no resumo final: (rótulo, "app.Model").
TABELAS = [
    ('Unidades', 'unidades.Unidade'),
    ('Clientes', 'clientes.Cliente'),
    ('Fornecedores', 'fornecedores.Fornecedor'),
    ('Funcionários', 'funcionarios.Funcionario'),
    ('Itens de estoque', 'estoque.ItemEstoque'),
    ('Movimentações', 'estoque.Movimentacao'),
    ('Lançamentos', 'faturamento.Lancamento'),
    ('Equipamentos', 'manutencao.Equipamento'),
    ('Manutenções', 'manutencao.Manutencao'),
]


class Command(BaseCommand):
    help = 'Carrega os dados de exemplo dos sete módulos e mostra quantos registros há em cada tabela.'

    def add_arguments(self, parser):
        parser.add_argument(
            '--so-resumo',
            action='store_true',
            help='Não carrega nada; só mostra quantos registros há em cada tabela.',
        )

    def handle(self, *args, **options):
        if not options['so_resumo']:
            self.stdout.write('Carregando os dados de exemplo...')
            # verbosity=0 esconde a mensagem do loaddata; o resumo abaixo a substitui.
            call_command('loaddata', *FIXTURES, verbosity=0)
            self.stdout.write('')

        self.mostrar_resumo()

        if not options['so_resumo']:
            self.stdout.write('')
            self.stdout.write(self.style.SUCCESS('Dados de exemplo carregados.'))

    def mostrar_resumo(self):
        self.stdout.write('Registros no banco:')
        for rotulo, modelo in TABELAS:
            total = apps.get_model(modelo).objects.count()
            # :<18 alinha os rótulos à esquerda em 18 colunas; :>4 alinha os números à direita.
            self.stdout.write(f'  {rotulo:<18}{total:>4}')
