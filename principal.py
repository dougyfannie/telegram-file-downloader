from modulos import __version__
from modulos.telegram.baixador_telegram import BaixadorTelegram

if __name__ == '__main__':
    app = BaixadorTelegram()
    app.executar()
