from django.contrib.auth import get_user_model
from django.core.management import call_command
from django.test import TestCase
from django.urls import reverse

from clientes.forms import ClienteForm
from clientes.models import Cliente
from core.validadores import cnpj_valido, cpf_valido


class ValidacaoDocumentoTests(TestCase):
    """O formulário confere os dígitos verificadores do CPF e do CNPJ."""

    def setUp(self):
        usuario = get_user_model().objects.create_user(
            username='gerente',
            password='senha-de-teste-123',
        )
        self.client.force_login(usuario)

    def formulario(self, documento):
        return ClienteForm(data={'nome': 'Cliente Teste', 'documento': documento})

    def test_aceita_cpf_valido_com_e_sem_pontuacao(self):
        for documento in ['123.456.789-09', '12345678909']:
            with self.subTest(documento=documento):
                form = self.formulario(documento)
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual(form.cleaned_data['documento'], '12345678909')

    def test_aceita_cnpj_valido(self):
        form = self.formulario('11.222.333/0001-81')
        self.assertTrue(form.is_valid(), form.errors)
        self.assertEqual(form.cleaned_data['documento'], '11222333000181')

    def test_recusa_cpf_com_digito_errado(self):
        form = self.formulario('123.456.789-01')
        self.assertFalse(form.is_valid())
        self.assertIn('CPF inválido. Confira os números digitados.', form.errors['documento'])

    def test_recusa_cpf_com_numeros_repetidos(self):
        form = self.formulario('111.111.111-11')
        self.assertFalse(form.is_valid())
        self.assertIn('CPF inválido. Confira os números digitados.', form.errors['documento'])

    def test_recusa_cnpj_com_digito_errado(self):
        form = self.formulario('11.222.333/0001-44')
        self.assertFalse(form.is_valid())
        self.assertIn('CNPJ inválido. Confira os números digitados.', form.errors['documento'])

    def test_pagina_mostra_o_erro_e_nao_salva(self):
        resposta = self.client.post(reverse('clientes_criar'), {
            'nome': 'João Lima',
            'documento': '123.456.789-01',
        })
        self.assertEqual(resposta.status_code, 200)
        self.assertContains(resposta, 'CPF inválido. Confira os números digitados.')
        self.assertFalse(Cliente.objects.exists())

    def test_dados_de_exemplo_tem_documentos_validos(self):
        call_command('loaddata', 'clientes', verbosity=0)
        for cliente in Cliente.objects.all():
            with self.subTest(cliente=cliente.nome):
                if len(cliente.documento) == 11:
                    self.assertTrue(cpf_valido(cliente.documento))
                else:
                    self.assertTrue(cnpj_valido(cliente.documento))
