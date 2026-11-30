from django.test import SimpleTestCase

from core.validadores import cnpj_valido, cpf_valido, somente_digitos


class SomenteDigitosTests(SimpleTestCase):
    def test_remove_pontuacao_e_espacos(self):
        self.assertEqual(somente_digitos('123.456.789-09'), '12345678909')
        self.assertEqual(somente_digitos(' 11.222.333/0001-81 '), '11222333000181')

    def test_texto_vazio_ou_nulo(self):
        self.assertEqual(somente_digitos(''), '')
        self.assertEqual(somente_digitos(None), '')


class CpfTests(SimpleTestCase):
    def test_cpfs_validos(self):
        for cpf in ['12345678909', '52998224725', '11144477735']:
            with self.subTest(cpf=cpf):
                self.assertTrue(cpf_valido(cpf))

    def test_digito_verificador_errado(self):
        self.assertFalse(cpf_valido('12345678901'))
        self.assertFalse(cpf_valido('52998224724'))

    def test_todos_os_numeros_iguais(self):
        self.assertFalse(cpf_valido('11111111111'))
        self.assertFalse(cpf_valido('00000000000'))

    def test_tamanho_ou_caracteres_errados(self):
        self.assertFalse(cpf_valido('1234567890'))
        self.assertFalse(cpf_valido('123.456.789-09'))
        self.assertFalse(cpf_valido(''))


class CnpjTests(SimpleTestCase):
    def test_cnpjs_validos(self):
        for cnpj in ['11222333000181', '11444777000161', '04252011000110']:
            with self.subTest(cnpj=cnpj):
                self.assertTrue(cnpj_valido(cnpj))

    def test_digito_verificador_errado(self):
        self.assertFalse(cnpj_valido('11222333000144'))
        self.assertFalse(cnpj_valido('11444777000160'))

    def test_todos_os_numeros_iguais(self):
        self.assertFalse(cnpj_valido('11111111111111'))

    def test_tamanho_ou_caracteres_errados(self):
        self.assertFalse(cnpj_valido('1122233300018'))
        self.assertFalse(cnpj_valido('11.222.333/0001-81'))
