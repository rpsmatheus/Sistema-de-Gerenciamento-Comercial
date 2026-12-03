import csv
from datetime import date
from decimal import Decimal
from io import StringIO
from unittest import mock

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from faturamento.models import Lancamento
from unidades.models import Unidade


class ExportarCsvTests(TestCase):
    """Exportação dos lançamentos filtrados em CSV."""

    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )
        self.client.force_login(usuario)
        self.centro = Unidade.objects.create(nome='Unidade Centro', endereco='Rua A, 10')
        self.jardim = Unidade.objects.create(nome='Unidade Jardim', endereco='Rua B, 20')
        Lancamento.objects.create(
            unidade=self.centro, data=date(2026, 11, 3),
            valor=Decimal('1234.50'), descricao='Vendas do balcão',
        )
        Lancamento.objects.create(
            unidade=self.jardim, data=date(2026, 11, 10),
            valor=Decimal('800.00'), descricao='Encomenda de café da manhã',
        )
        Lancamento.objects.create(
            unidade=self.centro, data=date(2026, 10, 20),
            valor=Decimal('99.90'), descricao='Vendas de outubro',
        )

    def exportar(self, **parametros):
        return self.client.get(reverse('faturamento_exportar'), parametros)

    def linhas(self, resposta):
        texto = resposta.content.decode('utf-8-sig')  # utf-8-sig tira a marca BOM
        return list(csv.reader(StringIO(texto), delimiter=';'))

    def test_exige_login(self):
        self.client.logout()
        url = reverse('faturamento_exportar')
        self.assertRedirects(self.client.get(url), f'/login/?next={url}')

    def test_resposta_e_um_arquivo_csv_para_baixar(self):
        with mock.patch('faturamento.views.timezone.localdate', return_value=date(2026, 12, 2)):
            resposta = self.exportar()
        self.assertEqual(resposta.status_code, 200)
        self.assertEqual(resposta['Content-Type'], 'text/csv; charset=utf-8')
        self.assertEqual(
            resposta['Content-Disposition'],
            'attachment; filename="faturamento_2026-12-02.csv"',
        )
        self.assertTrue(resposta.content.startswith('﻿'.encode('utf-8')))

    def test_cabecalho_linhas_e_total(self):
        linhas = self.linhas(self.exportar())
        self.assertEqual(linhas[0], ['Data', 'Unidade', 'Descrição', 'Valor (R$)'])
        self.assertEqual(linhas[1], ['10/11/2026', 'Unidade Jardim', 'Encomenda de café da manhã', '800,00'])
        self.assertEqual(len(linhas), 5)  # cabeçalho + 3 lançamentos + total
        self.assertEqual(linhas[-1], ['', '', 'Total', '2134,40'])

    def test_respeita_os_filtros_da_listagem(self):
        linhas = self.linhas(self.exportar(
            unidade=self.centro.pk, de='2026-11-01', ate='2026-11-30',
        ))
        self.assertEqual(len(linhas), 3)
        self.assertEqual(linhas[1][2], 'Vendas do balcão')
        self.assertEqual(linhas[-1], ['', '', 'Total', '1234,50'])

    def test_respeita_a_busca(self):
        linhas = self.linhas(self.exportar(q='encomenda'))
        self.assertEqual([linha[2] for linha in linhas[1:-1]], ['Encomenda de café da manhã'])

    def test_sem_resultados_traz_so_cabecalho_e_total_zero(self):
        linhas = self.linhas(self.exportar(q='nada parecido'))
        self.assertEqual(linhas, [
            ['Data', 'Unidade', 'Descrição', 'Valor (R$)'],
            ['', '', 'Total', '0,00'],
        ])

    def test_botao_da_listagem_leva_os_filtros(self):
        resposta = self.client.get(reverse('faturamento_lista'), {'unidade': self.centro.pk, 'page': 1})
        self.assertContains(
            resposta,
            f'href="{reverse("faturamento_exportar")}?unidade={self.centro.pk}"',
        )
        self.assertContains(resposta, 'Exportar CSV')

    def test_listagem_vazia_nao_mostra_o_botao(self):
        resposta = self.client.get(reverse('faturamento_lista'), {'q': 'nada parecido'})
        self.assertNotContains(resposta, 'Exportar CSV')
