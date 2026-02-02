# DJ Scripts 🎧

Este repositório contém dois scripts em Python desenvolvidos para automatizar o processo de curadoria e download de músicas para DJs. O fluxo de trabalho permite extrair nomes de faixas a partir de links do Spotify e baixá-las em alta qualidade via YouTube.

## 📂 Conteúdo

1.  **`spotify_link_scraper.py`**:
    *   Lê uma lista de links do Spotify (arquivo `links_spotify.txt`).
    *   Extrai os metadados (Artista e Nome da Música) diretamente da página.
    *   Salva os nomes formatados em um arquivo de texto (padrão: `musicas.txt`).

2.  **`script-dj.py`**:
    *   Lê uma lista de nomes de músicas ou links do YouTube (padrão: `musicas.txt`).
    *   Busca e baixa o áudio na melhor qualidade possível (MP3 320kbps).
    *   **Filtros Inteligentes**: Ignora sets longos (>15 min) e remove termos indesejados do nome do arquivo (como "Official Video", "Lyrics", etc.).
    *   Utiliza o `yt-dlp` para downloads e `ffmpeg` para conversão.

## 🚀 Como Usar

### Pré-requisitos

*   **Python 3.x** instalado.
*   **FFmpeg** instalado (necessário para conversão de áudio).
    *   **Mac**: `brew install ffmpeg`
    *   **Windows**: Baixar e adicionar ao PATH do sistema.
    *   **Linux**: `sudo apt install ffmpeg`

### Instalação

Clone este repositório e instale as dependências:

```bash
git clone https://github.com/seu-usuario/dj-scripts.git
cd dj-scripts
pip install -r requirements.txt
```

### Passo a Passo

1.  **Extrair Nomes do Spotify** (Opcional):
    *   Crie um arquivo `links_spotify.txt` com seus links.
    *   Execute:
        ```bash
        python spotify_link_scraper.py
        ```
    *   Isso gera o arquivo `musicas.txt`. Você pode usar argumentos para personalizar:
        ```bash
        python spotify_link_scraper.py -i minha_playlist.txt -o lista_dessa_semana.txt
        ```

2.  **Baixar as Músicas**:
    *   Garanta que você tem um arquivo `musicas.txt` (gerado pelo passo anterior ou criado manualmente) com nomes ou links do YouTube.
    *   Execute:
        ```bash
        python script-dj.py
        ```
    *   As músicas vão para a pasta `downloads_dj`.
    *   Você também pode personalizar via comando:
        ```bash
        python script-dj.py -i lista_dessa_semana.txt -o ./meus_downloads --max-duration 10
        ```

## ⚙️ Argumentos e Opções

Ambos os scripts suportam `--help` para ver todas as opções:

```bash
python script-dj.py --help
# usage: script-dj.py [-h] [-i INPUT] [-o OUTPUT] [--max-duration MAX_DURATION]
```
## ⚠️ Aviso Legal

Este projeto foi desenvolvido para uso pessoal e educacional. Certifique-se de respeitar os direitos autorais dos artistas e as políticas de uso das plataformas envolvidas.
