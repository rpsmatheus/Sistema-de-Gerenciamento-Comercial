"""Números do dashboard, calculados pelo banco a cada acesso.

Cada função faz poucas consultas e devolve só o que a tela precisa.
Os nomes dos campos seguem os models de cada app.
"""
from datetime import date, timedelta

from django.db.models import Count, F, Q, Sum

from estoque.models import ItemEstoque
from faturamento.models import Lancamento
from funcionarios.models import Funcionario
from manutencao.models import Manutencao


def inicio_do_mes(dia):
    """Primeiro dia do mês de uma data: 25/11/2026 vira 01/11/2026."""
    return dia.replace(day=1)


def mes_anterior(dia):
    """Primeiro e último dia do mês anterior ao de uma data."""
    ultimo = inicio_do_mes(dia) - timedelta(days=1)
    return inicio_do_mes(ultimo), ultimo


def faturamento(hoje=None):
    """Total e quantidade de lançamentos do mês atual e total do mês passado."""
    hoje = hoje or date.today()
    do_mes = Lancamento.objects.filter(data__gte=inicio_do_mes(hoje), data__lte=hoje)
    totais = do_mes.aggregate(total=Sum('valor'), quantidade=Count('pk'))

    de, ate = mes_anterior(hoje)
    passado = Lancamento.objects.filter(data__gte=de, data__lte=ate).aggregate(total=Sum('valor'))

    # Sum devolve None quando não há lançamentos; "or 0" troca por zero.
    return {
        'total': totais['total'] or 0,
        'quantidade': totais['quantidade'],
        'total_mes_passado': passado['total'] or 0,
        'de': inicio_do_mes(hoje),
        'ate': hoje,
    }


def estoque():
    """Quantos itens estão na quantidade mínima ou abaixo dela."""
    return {
        'baixo': ItemEstoque.objects.filter(quantidade__lte=F('quantidade_minima')).count(),
        'total': ItemEstoque.objects.count(),
    }


def manutencoes():
    """Manutenções em aberto, separadas em pendentes e em andamento."""
    contagem = Manutencao.objects.aggregate(
        pendentes=Count('pk', filter=Q(status=Manutencao.Status.PENDENTE)),
        em_andamento=Count('pk', filter=Q(status=Manutencao.Status.EM_ANDAMENTO)),
    )
    contagem['em_aberto'] = contagem['pendentes'] + contagem['em_andamento']
    return contagem


def funcionarios():
    """Funcionários ativos e em quantas unidades eles trabalham."""
    ativos = Funcionario.objects.filter(situacao=Funcionario.Situacao.ATIVO)
    return {
        'ativos': ativos.count(),
        'unidades': ativos.values('unidade').distinct().count(),
    }


def itens_em_falta(limite=5):
    """Itens no mínimo ou abaixo dele, com a quantidade que falta para o mínimo."""
    # list() executa a consulta agora, para podermos acrescentar o campo "falta".
    itens = list(
        ItemEstoque.objects
        .filter(quantidade__lte=F('quantidade_minima'))
        .select_related('unidade')
        .order_by('nome', 'unidade__nome')[:limite]
    )
    for item in itens:
        item.falta = item.quantidade_minima - item.quantidade
    return itens


def proximas_manutencoes(hoje=None, limite=5):
    """Manutenções em aberto, das mais antigas para as mais novas.

    Uma manutenção pendente com data anterior a hoje está atrasada:
    devia ter começado e ainda não começou.
    """
    hoje = hoje or date.today()
    manutencoes = list(
        Manutencao.objects
        .exclude(status=Manutencao.Status.CONCLUIDA)
        .select_related('equipamento__unidade')
        .order_by('data', 'pk')[:limite]
    )
    for manutencao in manutencoes:
        manutencao.atrasada = (
            manutencao.status == Manutencao.Status.PENDENTE and manutencao.data < hoje
        )
    return manutencoes


def resumo(hoje=None):
    """Todos os indicadores do dashboard em um só dicionário."""
    return {
        'faturamento': faturamento(hoje),
        'estoque': estoque(),
        'manutencoes': manutencoes(),
        'funcionarios': funcionarios(),
    }
