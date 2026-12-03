from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from core.validadores import cnpj_valido
from fornecedores.forms import FornecedorForm
from fornecedores.models import Fornecedor


class ValidacaoCnpjTests(TestCase):
    """O formulário confere os dígitos verificadores do CNPJ."""

    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )
        self.client.force_login(usuario)

    def formulario(self, cnpj):
        return FornecedorForm(data={'razao_social': 'Empresa Teste', 'cnpj': cnpj})

    def test_aceita_cnpj_valido_com_e_sem_pontuacao(self):
        for cnpj in ['11.222.333/0001-81', '11222333000181']:
            with self.subTest(cnpj=cnpj):
                form = self.formulario(cnpj)
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual(form.cleaned_data['cnpj'], '11222333000181')

    def test_recusa_cnpj_com_digito_errado(self):
        form = self.formulario('11.222.333/0001-44')
        self.assertFalse(form.is_valid())
        self.assertIn('CNPJ inválido. Confira os números digitados.', form.errors['cnpj'])

    def test_recusa_cnpj_com_numeros_repetidos(self):
        form = self.formulario('11.111.111/1111-11')
        self.assertFalse(form.is_valid())
        self.assertIn('CNPJ inválido. Confira os números digitados.', form.errors['cnpj'])

    def test_pagina_mostra_o_erro_e_nao_salva(self):
        resposta = self.client.post(reverse('fornecedores_criar'), {
            'razao_social': 'Empresa Teste',
            'cnpj': '11.222.333/0001-44',
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'CNPJ inválido. Confira os números digitados.')
        self.assertFalse(Fornecedor.objects.exists())

    def test_dados_de_exemplo_tem_cnpjs_validos(self):
        call_command('loaddata', 'fornecedores', verbosity=0)
        for fornecedor in Fornecedor.objects.all():
            with self.subTest(fornecedor=str(fornecedor)):
                self.assertTrue(cnpj_valido(fornecedor.cnpj))
