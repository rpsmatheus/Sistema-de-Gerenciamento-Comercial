from pathlib import Path

from django.conf import settings
from django.test import SimpleTestCase
from django.urls import URLPattern, URLResolver, get_resolver


def nomes_das_rotas(padroes=None):
    """Todos os name= definidos nos urls.py do projeto, menos os do admin."""
    padroes = get_resolver().url_patterns if padroes is None else padroes
    nomes = set()
    for padrao in padroes:
        if isinstance(padrao, URLResolver):
            if padrao.app_name == 'admin':
                continue
            nomes |= nomes_das_rotas(padrao.url_patterns)
        elif isinstance(padrao, URLPattern) and padrao.name:
            nomes.add(padrao.name)
    return nomes


class DocumentacaoDasRotasTests(SimpleTestCase):
    """O docs/rotas.md acompanha as rotas que existem de verdade."""

    def setUp(self):
        self.rotas_md = (Path(settings.BASE_DIR) / 'docs' / 'rotas.md').read_text(encoding='utf-8')

    def test_toda_rota_do_sistema_esta_documentada(self):
        for nome in sorted(nomes_das_rotas()):
            with self.subTest(rota=nome):
                self.assertIn(f'`{nome}`', self.rotas_md)

    def test_nenhuma_rota_ficou_como_planejada(self):
        self.assertNotIn('| Sprint ', self.rotas_md)
