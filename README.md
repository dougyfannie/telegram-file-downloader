# Telegram File Downloader Pro

## Descrição
Ferramenta para baixar arquivos de grupos/canais do Telegram com busca avançada e aplicação de OCR.

## Funcionalidades
- Busca com operadores booleanos (AND, OR).
- Lista salva de grupos e canais para buscar em várias fontes de uma vez.
- Download com barra de progresso.
- OCR automático (se configurado).
- Extração de texto de PDFs.

## Como baixar

Baixe o código da versão estável mais recente na página de Releases:

- **[Releases → v1.3.0](https://github.com/dougyfannie/telegram-file-downloader/releases/latest)** — arquivo `Source code (zip)` (atalho direto: [`v1.3.0.zip`](https://github.com/dougyfannie/telegram-file-downloader/archive/refs/tags/v1.3.0.zip))

### Qual opção de download escolher?

- **Releases (recomendado sem Git):** baixa o ZIP da versão estável (`v1.3.0`), congelada e conferida com o guia de uso. Basta descompactar e seguir a etapa de instalação abaixo.
- **Botão `Code` → `Download ZIP`:** baixa uma cópia compactada de **todo o repositório** no estado atual do branch `main` (pode incluir atualizações posteriores à última Release). Também não exige Git instalado.
- **Clonar com Git (`git clone`):** recomendado para quem já usa Git e quer manter a pasta atualizada facilmente:
  ```bash
  git clone --branch v1.3.0 --depth 1 https://github.com/dougyfannie/telegram-file-downloader.git
  ```
  (Remova `--branch v1.3.0` para acompanhar o branch `main`.)

> **Nota sobre `dist/` e `pacote/`:** diferente de repositórios de documentação que oferecem pacotes pré-montados em `dist/` (ZIP pronto) ou `pacote/` (arquivos finais soltos), este repositório distribui diretamente o código-fonte em Python — por isso não possui pastas `dist/` nem `pacote/`.

## Instalação

### Pré-requisitos
- Python 3.8+
- Ferramentas de sistema (para OCR):
  - **macOS**: `brew install ocrmypdf poppler tesseract`
  - **Linux**: `sudo apt install ocrmypdf poppler-utils tesseract-ocr`

### Instalar dependências Python
```bash
pip install -r requirements.txt
```

## Uso
Execute o arquivo principal:
```bash
python3 principal.py
```
Siga as instruções na tela para autenticar e configurar.

### Grupos e canais padrão

No campo **Grupos ou canais separados por vírgula**, misture IDs, títulos exatos e usernames (com ou sem `@`). Por exemplo:

```text
1234567890, -1002345678901, Biblioteca de Estudos, @acervo_publico, "Grupo de Pesquisa, turma 2"
```

Use o ID exibido pelo Telegram (**ID exibido** na tabela) ou o ID completo, com o sinal negativo quando aplicável. Títulos são procurados nas suas conversas. Se um título ou ID for ambíguo, use o ID completo ou o `@username`. Use aspas duplas em títulos que contenham vírgulas.

A lista fica salva no `config.json`. Pressione **Enter** para reutilizá-la na próxima execução ou digite outra lista para substituí-la. Se o `config.json` já tiver um grupo configurado, ele aparece como padrão na primeira execução da nova versão.

Cada busca usa os arquivos de todas as fontes acessíveis da lista. Se duas referências apontarem para o mesmo grupo ou canal, ele é consultado uma vez. Ao informar várias referências, os downloads, PDFs com OCR e textos ficam em subpastas com o ID completo de cada fonte, de modo que arquivos de fontes diferentes possam ter o mesmo nome.

O levantamento é salvo em `file_cache/`, em um arquivo por grupo ou canal. Para atualizar uma fonte, remova o JSON correspondente antes de iniciar o app novamente.
