import asyncio
import json
import tempfile
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import AsyncMock, patch

from telethon import types, utils

from modulos.telegram.baixador_telegram import BaixadorTelegram
from modulos.telegram.fontes import ler_referencias, resolver_fontes


def dialogo(fonte, titulo):
    return SimpleNamespace(id=utils.get_peer_id(fonte), input_entity=fonte, title=titulo)


class TestFontesBusca(unittest.IsolatedAsyncioTestCase):
    async def test_resolve_lista_mista_com_aliases_e_id_ambiguo(self):
        canal = types.InputPeerChannel(1234567890, 55)
        grupo = types.InputPeerChat(42)
        outro_canal = types.InputPeerChannel(42, 56)
        publico = types.InputPeerChannel(2345678901, 57)

        async def iter_dialogos():
            yield dialogo(canal, 'Acervo de Estudos')
            yield dialogo(grupo, 'Biblioteca, turma 2')
            yield dialogo(outro_canal, 'Outro canal')

        client = SimpleNamespace(
            iter_dialogs=iter_dialogos,
            get_entity=AsyncMock(side_effect={'@acervo': canal, '@publicomock': publico}.get),
        )
        referencias = ler_referencias(
            '1234567890, -1001234567890, acervo de estudos, acervo, '
            '"Biblioteca, turma 2", 42, @PublicoMock'
        )

        with patch('builtins.print') as saida:
            fontes = await resolver_fontes(client, referencias)

        self.assertEqual([fonte for _, fonte in fontes.values()], [canal, grupo, publico])
        self.assertIn('ID ambíguo', str(saida.call_args))

    async def test_config_anterior_e_lista_salva_podem_ser_reutilizadas(self):
        app = BaixadorTelegram()
        app.config = {'group_username': 'Biblioteca, turma 2'}
        with patch('builtins.input', return_value=''):
            self.assertEqual(app.configurar_fontes(), ['Biblioteca, turma 2'])
        with patch('builtins.input', return_value='1234567890, @acervo'):
            self.assertEqual(app.configurar_fontes(), ['1234567890', '@acervo'])
        with patch('builtins.input', return_value=''):
            self.assertEqual(app.configurar_fontes(), ['1234567890', '@acervo'])

    async def test_busca_e_download_preservam_origem_com_ids_e_nomes_iguais(self):
        canal = types.InputPeerChannel(1234567890, 55)
        grupo = types.InputPeerChat(42)
        nome = 'estudos.pdf'
        levantamentos = []
        baixados = []

        async def iter_dialogos():
            yield dialogo(canal, 'Acervo')
            yield dialogo(grupo, 'Biblioteca')

        async def iter_mensagens(fonte):
            levantamentos.append(fonte)
            yield SimpleNamespace(id=1, file=SimpleNamespace(name=nome))

        async def obter_mensagem(fonte, *, ids):
            baixados.append((fonte, ids))

            async def baixar(caminho, **kwargs):
                Path(caminho).write_text(str(utils.get_peer_id(fonte)), encoding='utf-8')

            return SimpleNamespace(file=SimpleNamespace(size=1), download_media=baixar)

        client = SimpleNamespace(
            iter_dialogs=iter_dialogos, iter_messages=iter_mensagens, get_messages=obter_mensagem,
        )
        app = BaixadorTelegram()
        app.monitoring_event = asyncio.Event()
        app.concurrent_downloads = 2

        with tempfile.TemporaryDirectory(dir='.') as temp, patch('builtins.print'):
            raiz = Path(temp)
            app.cache_dir = raiz / 'cache'
            downloads = raiz / 'downloads'
            with patch('builtins.input', side_effect=['estudos', 'sair']):
                with self.assertRaises(SystemExit):
                    await app.buscar_arquivos(
                        client, ['1234567890', 'Biblioteca'], downloads, raiz / 'ocr', raiz / 'txt', False, False,
                    )

            self.assertEqual(baixados, [(canal, 1), (grupo, 1)])
            for fonte in (canal, grupo):
                id_fonte = utils.get_peer_id(fonte)
                self.assertEqual((downloads / str(id_fonte) / nome).read_text(encoding='utf-8'), str(id_fonte))
                self.assertEqual(
                    json.loads((app.cache_dir / f'{id_fonte}.json').read_text(encoding='utf-8')),
                    [{'id': 1, 'name': nome}],
                )
                await app.listar_arquivos(client, id_fonte, fonte)
            self.assertEqual(levantamentos, [canal, grupo])
