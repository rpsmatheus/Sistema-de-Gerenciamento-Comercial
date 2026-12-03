from datetime import date, timedelta
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from core import indicadores
from estoque.models import ItemEstoque
from manutencao.models import Equipamento, Manutencao
from unidades.models import Unidade


class AlertasTests(TestCase):
    """Listas de itens para repor e de manutenções em aberto."""

    HOJE = date(2026, 11, 25)

    @classmethod
    def setUpTestData(cls):
        cls.centro = Unidade.objects.create(nome='Unidade Centro', endereco='Rua A, 10')
        cls.forno = Equipamento.objects.create(nome='Forno de lastro', unidade=cls.centro)

    def item(self, nome, quantidade, minima):
        return ItemEstoque.objects.create(
            nome=nome, tipo=ItemEstoque.Tipo.INSUMO,
            unidade_medida=ItemEstoque.UnidadeMedida.KG, unidade=self.centro,
            quantidade=Decimal(quantidade), quantidade_minima=Decimal(minima),
        )

    def manutencao(self, dia, status, descricao='Reparo'):
        return Manutencao.objects.create(
            equipamento=self.forno, tipo='corretiva', descricao=descricao,
            data=dia, status=status,
        )

    def test_itens_em_falta_traz_so_os_que_estao_no_minimo_ou_abaixo(self):
        self.item('Farinha', '10', '50')
        self.item('Sal', '30', '5')
        itens = indicadores.itens_em_falta()
        self.assertEqual([item.nome for item in itens], ['Farinha'])
        self.assertEqual(itens[0].falta, Decimal('40'))

    def test_itens_em_falta_respeita_o_limite(self):
        for numero in range(7):
            self.item(f'Insumo {numero}', '0', '10')
        self.assertEqual(len(indicadores.itens_em_falta()), 5)
        self.assertEqual(len(indicadores.itens_em_falta(limite=3)), 3)

    def test_proximas_manutencoes_ignora_concluidas_e_ordena_por_data(self):
        self.manutencao(date(2026, 11, 20), 'concluida', 'Já feita')
        self.manutencao(date(2026, 11, 30), 'pendente', 'Troca de resistência')
        self.manutencao(date(2026, 11, 10), 'em_andamento', 'Ajuste da porta')
        manutencoes = indicadores.proximas_manutencoes(self.HOJE)
        self.assertEqual(
            [m.descricao for m in manutencoes],
            ['Ajuste da porta', 'Troca de resistência'],
        )

    def test_pendente_com_data_passada_esta_atrasada(self):
        self.manutencao(date(2026, 11, 20), 'pendente', 'Atrasada')
        self.manutencao(date(2026, 11, 20), 'em_andamento', 'Em andamento')
        self.manutencao(date(2026, 11, 25), 'pendente', 'Para hoje')
        situacao = {
            m.descricao: m.atrasada for m in indicadores.proximas_manutencoes(self.HOJE)
        }
        self.assertEqual(
            situacao,
            {'Atrasada': True, 'Em andamento': False, 'Para hoje': False},
        )


class DashboardAlertasTests(TestCase):
    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )
        self.client.force_login(usuario)
        self.centro = Unidade.objects.create(nome='Unidade Centro', endereco='Rua A, 10')

    def test_sem_alertas_mostra_mensagens_de_tudo_em_dia(self):
        resposta = self.client.get(reverse('dashboard'))
        self.assertContains(resposta, 'Nenhum item abaixo do mínimo.')
        self.assertContains(resposta, 'Nenhuma manutenção em aberto.')

    def test_paineis_mostram_itens_e_manutencoes_com_links(self):
        item = ItemEstoque.objects.create(
            nome='Farinha de trigo', tipo=ItemEstoque.Tipo.INSUMO,
            unidade_medida=ItemEstoque.UnidadeMedida.KG, unidade=self.centro,
            quantidade=Decimal('12.5'), quantidade_minima=Decimal('50'),
        )
        forno = Equipamento.objects.create(nome='Forno de lastro', unidade=self.centro)
        manutencao = Manutencao.objects.create(
            equipamento=forno, tipo='corretiva', descricao='Troca de resistência',
            data=date.today() - timedelta(days=3), status='pendente',
        )

        resposta = self.client.get(reverse('dashboard'))
        self.assertContains(resposta, 'Farinha de trigo')
        self.assertContains(resposta, 'faltam 37,5')
        self.assertContains(resposta, f'href="{reverse("estoque_movimentar", args=[item.pk])}"')
        self.assertContains(resposta, 'Troca de resistência')
        self.assertContains(resposta, 'Atrasada')
        self.assertContains(resposta, f'href="{reverse("manutencao_editar", args=[manutencao.pk])}"')
        self.assertContains(resposta, 'Ver todos →')
        self.assertContains(resposta, 'Ver todas →')
