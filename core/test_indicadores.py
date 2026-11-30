from datetime import date
from decimal import Decimal

from django.contrib.auth import get_user_model
from django.test import TestCase
from django.urls import reverse

from core import indicadores
from estoque.models import ItemEstoque
from faturamento.models import Lancamento
from funcionarios.models import Funcionario
from manutencao.models import Equipamento, Manutencao
from unidades.models import Unidade


class DatasTests(TestCase):
    def test_inicio_do_mes(self):
        self.assertEqual(indicadores.inicio_do_mes(date(2026, 11, 25)), date(2026, 11, 1))

    def test_mes_anterior(self):
        self.assertEqual(
            indicadores.mes_anterior(date(2026, 11, 25)),
            (date(2026, 10, 1), date(2026, 10, 31)),
        )

    def test_mes_anterior_na_virada_do_ano(self):
        self.assertEqual(
            indicadores.mes_anterior(date(2027, 1, 10)),
            (date(2026, 12, 1), date(2026, 12, 31)),
        )


class IndicadoresTests(TestCase):
    """Cada indicador com dados montados no próprio teste."""

    HOJE = date(2026, 11, 25)

    @classmethod
    def setUpTestData(cls):
        cls.centro = Unidade.objects.create(nome='Unidade Centro', endereco='Rua A, 10')
        cls.jardim = Unidade.objects.create(nome='Unidade Jardim', endereco='Rua B, 20')

    def lancar(self, dia, valor):
        Lancamento.objects.create(
            unidade=self.centro, data=dia, valor=Decimal(valor), descricao='Vendas',
        )

    def item(self, nome, quantidade, minima):
        return ItemEstoque.objects.create(
            nome=nome, tipo=ItemEstoque.Tipo.INSUMO,
            unidade_medida=ItemEstoque.UnidadeMedida.KG, unidade=self.centro,
            quantidade=Decimal(quantidade), quantidade_minima=Decimal(minima),
        )

    def test_sem_dados_todos_os_indicadores_sao_zero(self):
        resumo = indicadores.resumo(self.HOJE)
        self.assertEqual(resumo['faturamento']['total'], 0)
        self.assertEqual(resumo['faturamento']['quantidade'], 0)
        self.assertEqual(resumo['faturamento']['total_mes_passado'], 0)
        self.assertEqual(resumo['estoque']['baixo'], 0)
        self.assertEqual(resumo['manutencoes']['em_aberto'], 0)
        self.assertEqual(resumo['funcionarios']['ativos'], 0)

    def test_faturamento_considera_so_o_mes_atual(self):
        self.lancar(date(2026, 11, 1), '1000.00')
        self.lancar(date(2026, 11, 25), '250.50')
        self.lancar(date(2026, 10, 31), '700.00')   # mês passado
        self.lancar(date(2026, 9, 30), '999.00')    # fora dos dois meses

        resultado = indicadores.faturamento(self.HOJE)
        self.assertEqual(resultado['total'], Decimal('1250.50'))
        self.assertEqual(resultado['quantidade'], 2)
        self.assertEqual(resultado['total_mes_passado'], Decimal('700.00'))
        self.assertEqual(resultado['de'], date(2026, 11, 1))
        self.assertEqual(resultado['ate'], self.HOJE)

    def test_estoque_baixo_inclui_quem_esta_exatamente_no_minimo(self):
        self.item('Farinha', '10', '50')     # abaixo
        self.item('Açúcar', '20', '20')      # no mínimo
        self.item('Sal', '30', '5')          # acima

        resultado = indicadores.estoque()
        self.assertEqual(resultado['baixo'], 2)
        self.assertEqual(resultado['total'], 3)

    def test_manutencoes_em_aberto_nao_contam_as_concluidas(self):
        forno = Equipamento.objects.create(nome='Forno', unidade=self.centro)
        for status in ['pendente', 'pendente', 'em_andamento', 'concluida']:
            Manutencao.objects.create(
                equipamento=forno, tipo='corretiva', descricao='Reparo',
                data=date(2026, 11, 10), status=status,
            )

        resultado = indicadores.manutencoes()
        self.assertEqual(resultado['pendentes'], 2)
        self.assertEqual(resultado['em_andamento'], 1)
        self.assertEqual(resultado['em_aberto'], 3)

    def test_funcionarios_ativos_e_unidades(self):
        for nome, unidade, situacao in [
            ('Ana', self.centro, 'ativo'),
            ('Bruno', self.centro, 'ativo'),
            ('Carla', self.jardim, 'ativo'),
            ('Davi', self.jardim, 'inativo'),
        ]:
            Funcionario.objects.create(
                nome=nome, unidade=unidade, cargo=Funcionario.Cargo.PADEIRO,
                data_admissao=date(2025, 3, 1), situacao=situacao,
            )

        resultado = indicadores.funcionarios()
        self.assertEqual(resultado['ativos'], 3)
        self.assertEqual(resultado['unidades'], 2)


class DashboardIndicadoresTests(TestCase):
    """Os indicadores aparecem no dashboard e levam às listagens filtradas."""

    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )
        self.client.force_login(usuario)

    def test_dashboard_mostra_os_quatro_indicadores(self):
        resposta = self.client.get(reverse('dashboard'))
        self.assertIn('indicadores', resposta.context)
        for rotulo in ['Faturamento do mês', 'Estoque baixo', 'Manutenções em aberto', 'Funcionários ativos']:
            with self.subTest(rotulo=rotulo):
                self.assertContains(resposta, rotulo)

    def test_sem_dados_mostra_zero_sem_erro(self):
        resposta = self.client.get(reverse('dashboard'))
        self.assertContains(resposta, 'R$ 0,00')
        self.assertContains(resposta, '0 itens')
        self.assertNotContains(resposta, 'cartao-alerta')

    def test_cartoes_levam_as_listagens_filtradas(self):
        resposta = self.client.get(reverse('dashboard'))
        self.assertContains(resposta, f'href="{reverse("estoque_lista")}?baixo=1"')
        self.assertContains(resposta, f'href="{reverse("manutencao_lista")}?status=aberta"')
        self.assertContains(resposta, f'href="{reverse("funcionarios_lista")}?situacao=ativo"')
        inicio = date.today().replace(day=1).isoformat()
        self.assertContains(resposta, f'?de={inicio}&amp;ate={date.today().isoformat()}')

    def test_estoque_baixo_destaca_o_cartao(self):
        centro = Unidade.objects.create(nome='Unidade Centro', endereco='Rua A, 10')
        ItemEstoque.objects.create(
            nome='Farinha', tipo=ItemEstoque.Tipo.INSUMO,
            unidade_medida=ItemEstoque.UnidadeMedida.KG, unidade=centro,
            quantidade=Decimal('5'), quantidade_minima=Decimal('50'),
        )
        resposta = self.client.get(reverse('dashboard'))
        self.assertContains(resposta, '1 item')
        self.assertContains(resposta, 'cartao-alerta')
