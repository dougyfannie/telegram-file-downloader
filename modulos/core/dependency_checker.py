import shutil
import sys
import subprocess

def verificar_ferramenta(nome):
    path = shutil.which(nome)
    if path:
        print(f"✅  Ferramenta '{nome}' encontrada: {path}")
        return True
    else:
        print(f"❌  Ferramenta '{nome}' NÃO encontrada.")
        return False

def verificar_dependencias():
    print("🔍  Verificando dependências do sistema...\n")
    
    ferramentas = ["ocrmypdf", "pdftotext", "tesseract"]
    faltando = []

    for ferramenta in ferramentas:
        if not verificar_ferramenta(ferramenta):
            faltando.append(ferramenta)

    if faltando:
        print("\n⚠️  ATENÇÃO: Algumas dependências externas estão faltando!")
        print("    Para o funcionamento completo (OCR e extração de texto), instale:")
        print(f"    -> {', '.join(faltando)}")
        
        if sys.platform == "darwin":
            print("\n🍎  No macOS (via Homebrew):")
            print(f"    brew install {' '.join(faltando)}")
            if "pdftotext" in faltando:
                print("    (pdftotext faz parte do pacote 'poppler') -> brew install poppler")
        elif sys.platform.startswith("linux"):
            print("\n🐧  No Linux (Ubuntu/Debian):")
            print("    sudo apt update")
            print(f"    sudo apt install {' '.join(faltando)}")
            if "pdftotext" in faltando:
                print("    (pdftotext faz parte do pacote 'poppler-utils') -> sudo apt install poppler-utils")
        
        print("\nO programa continuará, mas as funções relacionadas a essas ferramentas falharão.\n")
        input("Pressione Enter para continuar ciente disso...")
    else:
        print("\n✅  Todas as dependências do sistema estão instaladas!\n")
