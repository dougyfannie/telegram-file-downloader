import json
import os

CONFIG_FILE = 'config.json'

from modulos.utils.input_utils import safe_input

def carregar_config():
    if os.path.exists(CONFIG_FILE):
        with open(CONFIG_FILE, 'r') as f:
            return json.load(f)
    return {}

def salvar_config(config):
    with open(CONFIG_FILE, 'w') as f:
        json.dump(config, f, indent=4)

def entrada_config(config, campo, texto, obrigatorio=False, padrao=None):
    while True:
        valor_atual = config.get(campo, padrao) or 'não definido'
        valor = safe_input(texto, default=str(valor_atual) if valor_atual != 'não definido' else None)
        
        if valor:
            config[campo] = valor
            return valor
        elif config.get(campo):
            return config[campo]
        elif padrao is not None:
            config[campo] = padrao
            return padrao
        elif not obrigatorio:
            return ''
        else:
            print("❗ Campo obrigatório. Tente novamente.")
