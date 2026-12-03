"""Conferência de CPF e CNPJ pelos dígitos verificadores.

Os dois últimos números de um CPF ou de um CNPJ não são escolhidos:
eles são calculados a partir dos outros. Por isso dá para saber, sem
consultar a Receita Federal, se um número foi digitado errado.

Uso nos formulários:

    from core.validadores import cpf_valido, cnpj_valido, somente_digitos

    documento = somente_digitos('123.456.789-09')   # '12345678909'
    cpf_valido(documento)                           # True

Também padroniza telefones: formatar_telefone e validar_telefone.
"""
import re

from django.core.exceptions import ValidationError


def somente_digitos(texto):
    """Remove tudo o que não é número: "12.345.678/0001-95" vira "12345678000195"."""
    return re.sub(r'\D', '', texto or '')


def _digito(numeros, pesos):
    """Calcula um dígito verificador.

    Multiplica cada número pelo peso da mesma posição, soma tudo e
    pega o resto da divisão por 11. Resto menor que 2 vira 0; os
    demais viram 11 menos o resto. É a mesma regra para CPF e CNPJ:
    só os pesos mudam.
    """
    soma = sum(int(n) * p for n, p in zip(numeros, pesos))
    resto = soma % 11
    return '0' if resto < 2 else str(11 - resto)


def cpf_valido(cpf):
    """Diz se um CPF de 11 números tem os dígitos verificadores certos."""
    if len(cpf) != 11 or not cpf.isdigit():
        return False
    # "111.111.111-11" passa na conta, mas não é um CPF de verdade.
    if cpf == cpf[0] * 11:
        return False
    primeiro = _digito(cpf[:9], range(10, 1, -1))
    segundo = _digito(cpf[:9] + primeiro, range(11, 1, -1))
    return cpf[9:] == primeiro + segundo


def cnpj_valido(cnpj):
    """Diz se um CNPJ de 14 números tem os dígitos verificadores certos."""
    if len(cnpj) != 14 or not cnpj.isdigit():
        return False
    if cnpj == cnpj[0] * 14:
        return False
    pesos = [5, 4, 3, 2, 9, 8, 7, 6, 5, 4, 3, 2]
    primeiro = _digito(cnpj[:12], pesos)
    segundo = _digito(cnpj[:12] + primeiro, [6] + pesos)
    return cnpj[12:] == primeiro + segundo


def formatar_telefone(telefone):
    """Escreve um telefone com DDD no padrão "(31) 99999-0001".

    Aceita o número com ou sem pontuação. Devolve None quando a
    quantidade de dígitos não é de um telefone com DDD:
    10 dígitos (fixo) ou 11 dígitos (celular).
    """
    numeros = somente_digitos(telefone)
    if len(numeros) == 11:
        return f'({numeros[:2]}) {numeros[2:7]}-{numeros[7:]}'
    if len(numeros) == 10:
        return f'({numeros[:2]}) {numeros[2:6]}-{numeros[6:]}'
    return None


def validar_telefone(telefone):
    """Padroniza o telefone de um formulário ou recusa um número incompleto.

    Campo vazio continua vazio, porque o telefone não é obrigatório.
    Usado no método clean_telefone dos formulários.
    """
    if not telefone or not telefone.strip():
        return ''
    formatado = formatar_telefone(telefone)
    if formatado is None:
        raise ValidationError(
            'Informe o telefone com DDD: 10 dígitos para fixo ou 11 para celular.'
        )
    return formatado
