from django.contrib.auth import get_user_model
from django.test import RequestFactory, TestCase
from django.urls import reverse

from core.context_processors import secao_atual


class SecaoAtualTests(TestCase):
    """A função que descobre o módulo pelo endereço."""

    def secao(self, caminho):
        return secao_atual(RequestFactory().get(caminho))['secao_atual']

    def test_primeira_parte_do_endereco(self):
        self.assertEqual(self.secao('/clientes/'), 'clientes')
        self.assertEqual(self.secao('/clientes/3/editar/'), 'clientes')
        self.assertEqual(self.secao('/estoque/movimentacoes/'), 'estoque')

    def test_equipamentos_contam_como_manutencao(self):
        self.assertEqual(self.secao('/manutencao/equipamentos/'), 'manutencao')

    def test_pagina_inicial_e_o_dashboard(self):
        self.assertEqual(self.secao('/'), 'dashboard')


class MenuAtivoTests(TestCase):
    """O menu destaca o módulo aberto, e só ele."""

    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )
        self.client.force_login(usuario)

    def item_ativo(self, resposta):
        return resposta.content.decode().count('aria-current="page"')

    def test_cada_modulo_destaca_o_proprio_item(self):
        paginas = {
            'dashboard': reverse('dashboard'),
            'unidades': reverse('unidades_lista'),
            'clientes': reverse('clientes_lista'),
            'fornecedores': reverse('fornecedores_lista'),
            'funcionarios': reverse('funcionarios_lista'),
            'estoque': reverse('estoque_lista'),
            'faturamento': reverse('faturamento_lista'),
            'manutencao': reverse('manutencao_lista'),
        }
        for secao, endereco in paginas.items():
            with self.subTest(secao=secao):
                resposta = self.client.get(endereco)
                self.assertEqual(resposta.context['secao_atual'], secao)
                self.assertEqual(self.item_ativo(resposta), 1)
                self.assertContains(resposta, 'menu-ativo')

    def test_formulario_de_cadastro_destaca_o_modulo(self):
        resposta = self.client.get(reverse('clientes_criar'))
        self.assertEqual(self.item_ativo(resposta), 1)
        self.assertEqual(resposta.context['secao_atual'], 'clientes')

    def test_pagina_de_erro_nao_destaca_nenhum_item(self):
        resposta = self.client.get('/pagina-que-nao-existe/')
        self.assertEqual(resposta.status_code, 404)
        self.assertEqual(self.item_ativo(resposta), 0)
