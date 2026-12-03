from io import StringIO

from django.core.management import call_command
from django.test import TestCase

from clientes.models import Cliente
from estoque.models import ItemEstoque
from faturamento.models import Lancamento
from manutencao.models import Manutencao
from unidades.models import Unidade


class CarregarExemplosTests(TestCase):
    """O comando python manage.py carregar_exemplos."""

    def rodar(self, *opcoes):
        saida = StringIO()
        call_command('carregar_exemplos', *opcoes, stdout=saida)
        return saida.getvalue()

    def test_carrega_os_sete_modulos(self):
        self.rodar()
        self.assertEqual(Unidade.objects.count(), 3)
        self.assertTrue(Cliente.objects.exists())
        self.assertTrue(ItemEstoque.objects.exists())
        self.assertTrue(Lancamento.objects.exists())
        self.assertTrue(Manutencao.objects.exists())

    def test_mostra_o_resumo_com_as_tabelas(self):
        saida = self.rodar()
        self.assertIn('Registros no banco:', saida)
        self.assertIn('Unidades', saida)
        self.assertIn('Manutenções', saida)
        self.assertIn(f'Clientes{Cliente.objects.count():>14}', saida)
        self.assertIn('Dados de exemplo carregados.', saida)

    def test_rodar_duas_vezes_nao_duplica(self):
        self.rodar()
        antes = Cliente.objects.count(), Lancamento.objects.count()
        self.rodar()
        self.assertEqual((Cliente.objects.count(), Lancamento.objects.count()), antes)

    def test_desfaz_alteracoes_nos_registros_de_exemplo(self):
        self.rodar()
        item = ItemEstoque.objects.get(pk=1)
        quantidade_original = item.quantidade
        ItemEstoque.objects.filter(pk=1).update(quantidade=0)

        self.rodar()
        item.refresh_from_db()
        self.assertEqual(item.quantidade, quantidade_original)

    def test_so_resumo_nao_carrega_nada(self):
        saida = self.rodar('--so-resumo')
        self.assertFalse(Cliente.objects.exists())
        self.assertIn('Registros no banco:', saida)
        self.assertIn(f'Clientes{0:>14}', saida)
        self.assertNotIn('Dados de exemplo carregados.', saida)
