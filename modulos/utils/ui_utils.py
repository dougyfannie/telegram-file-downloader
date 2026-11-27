import os
import platform
import shutil

def limpar_tela():
    sistema = platform.system()
    if sistema == "Windows":
        os.system("cls")
    else:
        os.system("clear")

def exibir_boas_vindas(version):
    limpar_tela()
    largura_terminal = shutil.get_terminal_size().columns
    print("=" * largura_terminal)
    print(f"Telegram File Downloader Pro v{version}".center(largura_terminal))
    print("=" * largura_terminal)
    print()
    print("🚀  Bem-vindo ao sistema de download e processamento de arquivos do Telegram!".center(largura_terminal))
    print("    Este aplicativo permite buscar, baixar e aplicar OCR em documentos PDF.".center(largura_terminal))
    print()
    print("=" * largura_terminal)
    print("\n")
