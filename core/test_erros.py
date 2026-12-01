from django.contrib.auth import get_user_model
from django.template.loader import render_to_string
from django.test import TestCase
from django.urls import reverse


class PaginasDeErroTests(TestCase):
    """Os testes rodam com DEBUG desligado, como em produção."""

    def setUp(self):
        self.usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )

    def test_rota_inexistente_mostra_a_pagina_404_propria(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get('/pagina-que-nao-existe/')
        self.assertEqual(resposta.status_code, 404)
        self.assertTemplateUsed(resposta, '404.html')
        self.assertContains(resposta, 'Página não encontrada', status_code=404)
        self.assertContains(resposta, f'href="{reverse("dashboard")}"', status_code=404)

    def test_registro_inexistente_tambem_mostra_404(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get(reverse('clientes_editar', args=[9999]))
        self.assertEqual(resposta.status_code, 404)
        self.assertTemplateUsed(resposta, '404.html')

    def test_404_mostra_o_menu_para_quem_esta_logado(self):
        self.client.force_login(self.usuario)
        resposta = self.client.get('/pagina-que-nao-existe/')
        self.assertContains(resposta, 'Olá, gerente', status_code=404)

    def test_404_abre_para_visitante_sem_menu(self):
        resposta = self.client.get('/pagina-que-nao-existe/')
        self.assertEqual(resposta.status_code, 404)
        self.assertNotContains(resposta, 'Sair', status_code=404)

    def test_pagina_500_nao_depende_do_layout(self):
        html = render_to_string('500.html')
        self.assertIn('Algo deu errado no servidor', html)
        self.assertIn('href="/"', html)
        self.assertNotIn('{%', html)
