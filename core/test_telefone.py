import json
from datetime import date
from pathlib import Path

from django.conf import settings
from django.core.exceptions import ValidationError
from django.test import SimpleTestCase, TestCase

from clientes.forms import ClienteForm
from core.validadores import formatar_telefone, validar_telefone
from fornecedores.forms import FornecedorForm
from funcionarios.forms import FuncionarioForm
from unidades.forms import UnidadeForm
from unidades.models import Unidade

MENSAGEM = 'Informe o telefone com DDD: 10 dígitos para fixo ou 11 para celular.'


class FormatarTelefoneTests(SimpleTestCase):
    def test_celular_com_11_digitos(self):
        self.assertEqual(formatar_telefone('31999990001'), '(31) 99999-0001')

    def test_fixo_com_10_digitos(self):
        self.assertEqual(formatar_telefone('3133331001'), '(31) 3333-1001')

    def test_aceita_qualquer_pontuacao(self):
        for telefone in ['(31) 99999-0001', '31 99999 0001', '31.99999.0001']:
            with self.subTest(telefone=telefone):
                self.assertEqual(formatar_telefone(telefone), '(31) 99999-0001')

    def test_quantidade_errada_de_digitos(self):
        for telefone in ['99999-0001', '319999900011', '123']:
            with self.subTest(telefone=telefone):
                self.assertIsNone(formatar_telefone(telefone))


class ValidarTelefoneTests(SimpleTestCase):
    def test_vazio_continua_vazio(self):
        self.assertEqual(validar_telefone(''), '')
        self.assertEqual(validar_telefone('   '), '')

    def test_devolve_o_telefone_formatado(self):
        self.assertEqual(validar_telefone('3133331001'), '(31) 3333-1001')

    def test_recusa_telefone_sem_ddd(self):
        with self.assertRaisesMessage(ValidationError, MENSAGEM):
            validar_telefone('99999-0001')


class TelefoneNosFormulariosTests(TestCase):
    """Os quatro cadastros com telefone padronizam o número ao salvar."""

    @classmethod
    def setUpTestData(cls):
        cls.unidade = Unidade.objects.create(nome='Unidade Centro', endereco='Rua A, 10')

    def formularios(self, telefone):
        return {
            'unidades': UnidadeForm(data={
                'nome': 'Unidade Nova', 'endereco': 'Rua B, 20', 'telefone': telefone,
            }),
            'clientes': ClienteForm(data={
                'nome': 'Cliente Teste', 'documento': '123.456.789-09', 'telefone': telefone,
            }),
            'fornecedores': FornecedorForm(data={
                'razao_social': 'Empresa Teste', 'cnpj': '11.222.333/0001-81', 'telefone': telefone,
            }),
            'funcionarios': FuncionarioForm(data={
                'nome': 'Ana Souza', 'unidade': self.unidade.pk, 'cargo': 'padeiro',
                'data_admissao': date(2025, 3, 1), 'situacao': 'ativo', 'telefone': telefone,
            }),
        }

    def test_numero_sem_pontuacao_e_salvo_formatado(self):
        for app, form in self.formularios('31999990001').items():
            with self.subTest(app=app):
                self.assertTrue(form.is_valid(), form.errors)
                self.assertEqual(form.cleaned_data['telefone'], '(31) 99999-0001')

    def test_numero_incompleto_e_recusado(self):
        for app, form in self.formularios('9999-0001').items():
            with self.subTest(app=app):
                self.assertFalse(form.is_valid())
                self.assertIn(MENSAGEM, form.errors['telefone'])

    def test_telefone_continua_opcional(self):
        for app, form in self.formularios('').items():
            with self.subTest(app=app):
                self.assertTrue(form.is_valid(), form.errors)

    def test_dados_de_exemplo_tem_telefones_validos(self):
        for app in ['unidades', 'clientes', 'fornecedores', 'funcionarios']:
            arquivo = Path(settings.BASE_DIR) / app / 'fixtures' / f'{app}.json'
            for registro in json.loads(arquivo.read_text(encoding='utf-8')):
                telefone = registro['fields'].get('telefone', '')
                if telefone:
                    with self.subTest(app=app, telefone=telefone):
                        self.assertEqual(formatar_telefone(telefone), telefone)
