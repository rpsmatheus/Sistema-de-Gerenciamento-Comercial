"""Variáveis entregues a TODOS os templates do sistema.

Um context processor é uma função que recebe a requisição e devolve um
dicionário. O Django junta esse dicionário ao contexto de qualquer
template, sem a view precisar fazer nada. Ele é ativado na lista
TEMPLATES -> OPTIONS -> context_processors do config/settings.py.
"""


def secao_atual(request):
    """Diz em qual módulo o usuário está, pela primeira parte do endereço.

    /clientes/3/editar/            -> 'clientes'
    /manutencao/equipamentos/      -> 'manutencao'
    /                              -> 'dashboard'
    """
    primeira_parte = request.path.strip('/').split('/')[0]
    return {'secao_atual': primeira_parte or 'dashboard'}
