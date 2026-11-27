import csv
import re
from unicodedata import normalize

from telethon import types, utils
from telethon.errors import RPCError


TIPOS_FONTE = (types.InputPeerChat, types.InputPeerChannel)


def ler_referencias(texto):
    campos = next(csv.reader([texto], skipinitialspace=True, strict=True))
    return [campo.strip() for campo in campos if campo.strip()]


def normalizar_titulo(titulo):
    return normalize('NFC', titulo.strip().casefold())


async def resolver_fonte(client, dialogos, referencia):
    if re.fullmatch(r'[+-]?[0-9]+', referencia):
        numero = int(referencia)
        if numero >= 0:
            candidatos = [d for d in dialogos.values() if utils.resolve_id(d.id)[0] == numero]
            if len(candidatos) > 1:
                ids = ', '.join(str(d.id) for d in candidatos)
                raise ValueError(f'ID ambíguo. Use um destes IDs completos: {ids}')
            if candidatos:
                return candidatos[0].input_entity
            numero = utils.get_peer_id(types.PeerChannel(numero))

        if numero in dialogos:
            return dialogos[numero].input_entity
        fonte = await client.get_input_entity(numero)
        if not isinstance(fonte, TIPOS_FONTE) or utils.get_peer_id(fonte) != numero:
            raise ValueError('ID de grupo ou canal indisponível nesta sessão.')
        return fonte

    username, convite = utils.parse_username(referencia)
    if not referencia.startswith('@') and not convite and username in (None, referencia.lower()):
        titulo = normalizar_titulo(referencia)
        candidatos = [d for d in dialogos.values() if normalizar_titulo(d.title) == titulo]
        if len(candidatos) > 1:
            ids = ', '.join(str(d.id) for d in candidatos)
            raise ValueError(f'Nome ambíguo. Use um @username ou um destes IDs: {ids}')
        if candidatos:
            return candidatos[0].input_entity

    if username is None:
        raise ValueError('Grupo ou canal com esse título não encontrado nas suas conversas.')
    entidade = await client.get_entity(referencia if convite else f'@{username}')
    fonte = utils.get_input_peer(entidade)
    if not isinstance(fonte, TIPOS_FONTE):
        raise ValueError('O username não pertence a um grupo ou canal.')
    return fonte


async def resolver_fontes(client, referencias):
    dialogos = {
        dialogo.id: dialogo
        async for dialogo in client.iter_dialogs()
        if isinstance(dialogo.input_entity, TIPOS_FONTE)
    }
    fontes = {}
    for referencia in referencias:
        try:
            fonte = await resolver_fonte(client, dialogos, referencia)
        except (ValueError, TypeError, RPCError) as erro:
            print(f'⚠️  {referencia}: {erro}')
            continue
        fontes.setdefault(utils.get_peer_id(fonte), (referencia, fonte))
    return fontes
