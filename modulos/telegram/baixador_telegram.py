import os
import json
import csv
import asyncio
import threading
from tempfile import NamedTemporaryFile
from telethon import TelegramClient
from telethon.errors import RPCError, SessionPasswordNeededError
from getpass import getpass
from datetime import datetime
from tqdm import tqdm

from modulos import __version__
from modulos.core.config import carregar_config, salvar_config, entrada_config
from modulos.core.dependency_checker import verificar_dependencias
from modulos.telegram.fontes import ler_referencias, resolver_fontes
from modulos.utils.input_utils import monitorar_pular_download, combinar_nome, safe_input, BACK_SIGNAL
from modulos.utils.pdf_utils import aplicar_ocr
from modulos.utils.ui_utils import exibir_boas_vindas

class BaixadorTelegram:
    def __init__(self):
        self.config = carregar_config()
        self.download_state = {'skip_download': False}
        self.concurrent_downloads = 1
        self.cache_dir = 'file_cache'

    def configurar_fontes(self):
        padrao = self.config.get('fontes_busca')
        legado = self.config.get('group_username')
        if not padrao and legado:
            padrao = '"' + legado.replace('"', '""') + '"' if ',' in legado or '"' in legado else legado
        while True:
            texto = safe_input('Grupos ou canais separados por vírgula (ID, nome ou @username)', default=padrao)
            if texto == BACK_SIGNAL:
                continue
            try:
                referencias = ler_referencias(texto)
            except csv.Error:
                print('❗ Confira as aspas da lista. Use aspas duplas em nomes com vírgula.')
                continue
            if referencias:
                self.config['fontes_busca'] = texto
                return referencias
            print('❗ Informe pelo menos um grupo ou canal.')

    async def levantar_arquivos(self, client, fonte):
        arquivos = []
        count = 0
        inicio = datetime.now()
        async for msg in client.iter_messages(fonte):
            if msg.file and msg.file.name:
                arquivos.append({'id': msg.id, 'name': msg.file.name})
            count += 1
            if count % 100 == 0:
                duracao = datetime.now() - inicio
                print(f"🔄 Lidas {count} mensagens... Tempo: {str(duracao).split('.')[0]}")
        print(f"\n📦 Total de arquivos listados: {len(arquivos)}")
        return arquivos

    async def listar_arquivos(self, client, id_fonte, fonte):
        caminho = os.path.join(self.cache_dir, f'{id_fonte}.json')
        try:
            with open(caminho, encoding='utf-8') as arquivo:
                arquivos = json.load(arquivo)
            print('🗂️  Usando levantamento anterior.')
            return arquivos
        except (FileNotFoundError, json.JSONDecodeError, UnicodeDecodeError):
            print('🔄 Atualizando levantamento de arquivos...')

        arquivos = await self.levantar_arquivos(client, fonte)
        os.makedirs(self.cache_dir, exist_ok=True)
        temporario = NamedTemporaryFile(mode='w', encoding='utf-8', dir=self.cache_dir, delete=False)
        try:
            with temporario:
                json.dump(arquivos, temporario, indent=2, ensure_ascii=False)
            os.replace(temporario.name, caminho)
        finally:
            if os.path.exists(temporario.name):
                os.unlink(temporario.name)
        print(f'💾 Levantamento salvo em cache: {caminho}')
        return arquivos

    async def baixar_arquivo(self, client, arq, fonte, downloads_dir, destino_ocr, destino_txt, processar_ocr, processar_txt):
        try:
            if self.download_state['skip_download']:
                print(f"⏭️  {arq['name']} foi pulado.")
                self.download_state['skip_download'] = False
                return

            file_path = os.path.join(downloads_dir, os.path.basename(arq['name']))

            if os.path.exists(file_path):
                print(f"✅ {arq['name']} já existe. Pulando download.")
                return

            msg = await client.get_messages(fonte, ids=arq['id'])
            print(f"⬇️  Baixando: {arq['name']}")

            with tqdm(total=msg.file.size or 0, unit='B', unit_scale=True, desc=arq['name'][:40]) as bar:
                def progresso(bytes_enviados, tamanho_total):
                    bar.total = tamanho_total
                    bar.update(bytes_enviados - bar.n)

                await msg.download_media(file_path, progress_callback=progresso)

            if file_path.lower().endswith(".pdf"):
                aplicar_ocr(file_path, destino_ocr, destino_txt, processar_ocr, processar_txt)

        except Exception as e:
            print(f"❌ Erro ao baixar {arq['name']}: {e}")

    async def main_async(self):
        exibir_boas_vindas(__version__)
        verificar_dependencias()

        print("🛠️  Cadastro do aplicativo no Telegram")
        print("🔗 Verifique se você já criou o app em: https://my.telegram.org/apps")
        print("✅ Cadastro confirmado.")
        print("\nPara continuar, precisaremos configurar algumas credenciais (API ID, Hash, etc).")
        safe_input("👉 Pressione Enter para começar a configuração...")
        print()

        api_id = entrada_config(self.config, "api_id", "Digite o API ID", obrigatorio=True)
        api_hash = entrada_config(self.config, "api_hash", "Digite o API HASH", obrigatorio=True)
        phone = entrada_config(self.config, "phone", "Digite seu telefone (com DDI)", obrigatorio=True)
        referencias = self.configurar_fontes()

        downloads_dir = entrada_config(self.config, "downloads_dir", "Diretório de destino dos downloads", padrao=os.path.join(os.getcwd(), "downloads"))
        destino_ocr = entrada_config(self.config, "destino_ocr", "Pasta para armazenar PDFs com OCR", padrao=os.path.join(downloads_dir, "ocrpdf"))
        destino_txt = entrada_config(self.config, "destino_txt", "Pasta para armazenar arquivos TXT extraídos", padrao=os.path.join(downloads_dir, "textospdf"))

        os.makedirs(downloads_dir, exist_ok=True)
        os.makedirs(destino_ocr, exist_ok=True)
        os.makedirs(destino_txt, exist_ok=True)

        valor = safe_input(f"Downloads simultâneos?", default=str(self.config.get('concurrent_downloads', 1)))
        if valor and valor.isdigit():
            self.concurrent_downloads = int(valor)
            self.config['concurrent_downloads'] = self.concurrent_downloads
        elif not valor:
            self.concurrent_downloads = int(self.config.get('concurrent_downloads', 1))

        processar_ocr = safe_input("Deseja aplicar OCR aos PDFs? (S/N)", default="S").strip().lower() != 'n'
        processar_txt = safe_input("Deseja extrair texto dos PDFs? (S/N)", default="S").strip().lower() != 'n'
        self.config['processar_ocr'] = processar_ocr
        self.config['processar_txt'] = processar_txt
        salvar_config(self.config)

        print("🔐 Conectando ao Telegram...\n")
        client = TelegramClient('session_name', int(api_id), api_hash)
        try:
            await client.start(phone)

            if not await client.is_user_authorized():
                try:
                    await client.send_code_request(phone)
                    code = safe_input('Código recebido')
                    await client.sign_in(phone, code)
                except SessionPasswordNeededError:
                    pw = getpass('Senha em duas etapas (pressione Enter se não quiser alterar): ')
                    await client.sign_in(password=pw)

            await self.buscar_arquivos(
                client, referencias, downloads_dir, destino_ocr, destino_txt, processar_ocr, processar_txt
            )
        finally:
            await client.disconnect()

    async def buscar_arquivos(self, client, referencias, downloads_dir, destino_ocr, destino_txt, processar_ocr, processar_txt):
        fontes = await resolver_fontes(client, referencias)
        arquivos = []
        destinos = {}
        for id_fonte, (referencia, fonte) in fontes.items():
            print(f'\n📂 {referencia} ({id_fonte})')
            try:
                encontrados = await self.listar_arquivos(client, id_fonte, fonte)
            except (ValueError, RPCError) as erro:
                print(f'⚠️  Não foi possível listar arquivos de {referencia}: {erro}')
                continue
            arquivos.extend((id_fonte, arquivo) for arquivo in encontrados)
            pastas = (downloads_dir, destino_ocr, destino_txt)
            if len(referencias) > 1:
                pastas = tuple(os.path.join(pasta, str(id_fonte)) for pasta in pastas)
                os.makedirs(pastas[0], exist_ok=True)
            destinos[id_fonte] = pastas

        if not destinos:
            print('❗ Nenhum grupo ou canal pôde ser consultado.')
            return

        while True:
            try:
                print("\n🔎 DIGITE TERMOS PARA BUSCA")
                print("   [Enter] = Repetir última busca | [sair/exit] = Encerrar")
                print("   [Exemplos: isaiah AND scroll | \"dead sea\" | genesis]")
                termos = safe_input("➤ Termos").strip()
            except KeyboardInterrupt:
                print("\n⛔ Operação interrompida. Retornando à busca...")
                continue
            
            if termos == BACK_SIGNAL:
                 continue

            if termos.lower() == 'sair':
                print("👋 Encerrando busca.")
                break

            arquivos_filtrados = [(id_fonte, a) for id_fonte, a in arquivos if combinar_nome(a['name'], termos)]
            print(f"\n🔍 Arquivos encontrados com filtro: {len(arquivos_filtrados)}")

            # Ativa monitoramento de 'p' apenas durante os downloads
            self.monitoring_event.set()
            try:
                tamanho_lote = self.concurrent_downloads or len(arquivos_filtrados) or 1
                for i in range(0, len(arquivos_filtrados), tamanho_lote):
                    await asyncio.gather(*(
                        self.baixar_arquivo(
                            client, arq, fontes[id_fonte][1], *destinos[id_fonte], processar_ocr, processar_txt
                        )
                        for id_fonte, arq in arquivos_filtrados[i:i + tamanho_lote]
                    ))
            except KeyboardInterrupt:
                print("\n⛔ Downloads interrompidos. Retornando à busca...")
            finally:
                # Desativa monitoramento para liberar stdin para o menu principal
                self.monitoring_event.clear()

        print("\n✅ Fim do programa.")

    def executar(self):
        # Evento para controlar quando a thread de monitoramento pode ler o stdin
        self.monitoring_event = threading.Event()
        
        try:
            thread_pular = threading.Thread(target=monitorar_pular_download, args=(self.download_state, self.monitoring_event), daemon=True)
            thread_pular.start()
            asyncio.run(self.main_async())
        except KeyboardInterrupt:
            print("\n⛔ Programa finalizado pelo usuário. Reiniciando...")
            asyncio.run(self.main_async())
