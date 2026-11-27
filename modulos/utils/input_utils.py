import sys

try:
    import readline
except ImportError:
    pass  # readline not available (e.g., Windows)

BACK_SIGNAL = "__BACK_SIGNAL__"

def safe_input(prompt, default=None):
    """
    Entrada segura com suporte a histórico (readline) e comandos de navegação.
    """
    prompt_text = f"{prompt}"
    if default:
        prompt_text += f" [{default}]"
    prompt_text += ": "

    try:
        if default:
             # Pre-fill buffer trick is complex across platforms, keeping simple default display for now
             pass
        
        texto = input(prompt_text).strip()

        if not texto and default is not None:
            return default

        # Comandos de saída
        if texto.lower() in ['exit', 'sair', 'quit']:
            print("\n👋 Encerrando programa...")
            sys.exit(0)
        
        # Comandos de voltar
        if texto.lower() in ['back', 'voltar']:
            return BACK_SIGNAL

        return texto

    except KeyboardInterrupt:
        print("\n\n⛔ Interrupção detectada (Ctrl+C). Encerrando...")
        sys.exit(0)
    except EOFError:
        print("\n👋 Encerrando programa (EOF)...")
        sys.exit(0)

import select
import time

def monitorar_pular_download(estado_global, monitoring_event):
    """
    Monitora a entrada do usuário para pular downloads de forma não-bloqueante.
    Só lê do stdin se monitoring_event estiver setado.
    """
    print("\n⏭️  Pressione 'p' e Enter durante o download para pular o arquivo atual.")
    while True:
        if monitoring_event.is_set():
            # Verifica se há entrada disponível sem bloquear
            # select funciona bem em Unix (macOS/Linux) para arquivos.
            # Em Windows precisaria de msvcrt.
            try:
                r, _, _ = select.select([sys.stdin], [], [], 0.1)
                if r:
                    tecla = sys.stdin.readline()
                    if tecla.strip().lower() == 'p':
                        estado_global['skip_download'] = True
            except (OSError, ValueError):
                pass
        else:
            time.sleep(0.5)

def combinar_nome(nome_arquivo, termos):
    if not termos:
        return True
    termos = termos.lower().split()
    return all(t in nome_arquivo.lower() for t in termos)
