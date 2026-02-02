import os
import yt_dlp
import re
import glob
import shutil
import sys
import argparse

# --- CONFIGURAÇÃO PADRÃO ---
DEFAULT_MAX_DURATION = 15  # Minutos

BAD_PATTERNS = [
    r"[\(\[]\s*Official\s*Video\s*[\)\]]",
    r"[\(\[]\s*Music\s*Video\s*[\)\]]",
    r"[\(\[]\s*Video\s*Clip\s*[\)\]]",
    r"[\(\[]\s*Lyrics\s*[\)\]]",
    r"[\(\[]\s*Letra\s*[\)\]]",
    r"[\(\[]\s*4K\s*[\)\]]",
    r"[\(\[]\s*HD\s*[\)\]]",
    r"[\(\[]\s*HQ\s*[\)\]]",
    r"[\(\[]\s*Visualizer\s*[\)\]]",
    r"[\(\[]\s*Áudio\s*Oficial\s*[\)\]]",
]

def check_system_dependencies():
    if not shutil.which("ffmpeg"):
        print("❌ CRÍTICO: FFmpeg não encontrado.")
        print("Instale o FFmpeg para habilitar a conversão de áudio.")
        print("Mac: brew install ffmpeg | Linux: apt install ffmpeg | Win: Baixar exe")
        sys.exit(1)

def sanitize_title(title):
    """
    Limpa o título removendo caracteres inválidos e termos indesejados (Official Video, etc).
    """
    clean_title = title
    for pattern in BAD_PATTERNS:
        clean_title = re.sub(pattern, '', clean_title, flags=re.IGNORECASE)
    clean_title = re.sub(r'[\\/*?:"<>|]', '', clean_title)
    clean_title = re.sub(r'\s+', ' ', clean_title).strip()
    return clean_title

def download_tracks(input_file, download_folder, max_duration):
    check_system_dependencies()

    if not os.path.exists(input_file):
        print(f"Erro: O arquivo '{input_file}' não existe.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        # Lê linhas e remove vazias
        entries = [line.strip() for line in f if line.strip()]

    if not os.path.exists(download_folder):
        os.makedirs(download_folder)

    # Configuração do yt_dlp
    ydl_opts = {
        'format': 'bestaudio/best',
        'postprocessors': [
            {'key': 'FFmpegExtractAudio', 'preferredcodec': 'mp3', 'preferredquality': '320'},
            {'key': 'EmbedThumbnail'},
            {'key': 'FFmpegMetadata'},
        ],
        'writethumbnail': True,
        'quiet': True,
        'no_warnings': True,
        # Filtro para ignorar Sets/Podcasts muito longos
        'match_filter': yt_dlp.utils.match_filter_func(f"duration < {max_duration*60}"),
        'outtmpl': f'{download_folder}/%(id)s.%(ext)s', 
    }

    print(f"🎧 Iniciando Downloads - {len(entries)} itens na lista...\n")

    with yt_dlp.YoutubeDL(ydl_opts) as ydl:
        for i, entry in enumerate(entries, 1):
            
            # Detecta se é Link ou Busca
            is_url = "youtube.com" in entry or "youtu.be" in entry
            prefix = "🔗 LINK" if is_url else "🔎 BUSCA"
            
            print(f"[{i}/{len(entries)}] {prefix}: '{entry}'")

            try:
                # Ajusta a estratégia de busca
                if is_url:
                    ydl.params['default_search'] = 'auto'
                else:
                    ydl.params['default_search'] = 'ytsearch1' # Busca o 1º resultado
                
                # 1. Extrair Info e Download
                try:
                    info = ydl.extract_info(entry, download=True)
                except yt_dlp.utils.DownloadError:
                    print(f"   ⚠️  Pulei: Possível erro ou vídeo muito longo (> {max_duration} min).")
                    continue

                # Normaliza dados (Search retorna lista, Direct link retorna dict)
                if 'entries' in info:
                    if not info['entries']:
                        print("   ⚠️  Nada encontrado.")
                        continue
                    video_data = info['entries'][0]
                else:
                    video_data = info

                video_id = video_data['id']
                original_title = video_data.get('title', 'Desconhecido')
                duration = video_data.get('duration', 0)
                
                print(f"   🎥 Baixado: {original_title} ({int(duration)}s)")
                
                # 2. Sanitizar Nome do Arquivo
                clean_name = sanitize_title(original_title)
                
                # 3. Localizar e Renomear o arquivo gerado
                # O yt-dlp pode gerar .mp3, .m4a, etc dependendo do postprocessor
                search_pattern = os.path.join(download_folder, f"{video_id}.*")
                found_files = glob.glob(search_pattern)
                
                audio_file = None
                for f in found_files:
                    if f.endswith(('.mp3', '.m4a', '.webm')):
                        audio_file = f
                        break
                
                if audio_file:
                    extension = audio_file.split('.')[-1]
                    final_path = os.path.join(download_folder, f"{clean_name}.{extension}")
                    
                    if os.path.exists(final_path):
                         os.remove(final_path)

                    os.rename(audio_file, final_path)
                    print(f"   💾 Salvo: {clean_name}.{extension}")
                else:
                    print(f"   ⚠️  Erro ao localizar arquivo processado.")

            except Exception as e:
                print(f"   ❌ Erro genérico: {e}")

    print(f"\n--- Processo Finalizado ---")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Baixa músicas do YouTube em MP3 (Alta Qualidade).")
    parser.add_argument("-i", "--input", default="musicas.txt", help="Arquivo lista com nomes ou links (padrão: musicas.txt)")
    parser.add_argument("-o", "--output", default="downloads_dj", help="Pasta de destino (padrão: downloads_dj)")
    parser.add_argument("--max-duration", type=int, default=DEFAULT_MAX_DURATION, help="Duração máxima em minutos para evitar sets (padrão: 15)")
    
    args = parser.parse_args()
    
    print(f"--- DJ Content Downloader ---")
    print(f"Lista:   {args.input}")
    print(f"Destino: {args.output}")
    print(f"Max Min: {args.max_duration}\n")
    
    download_tracks(args.input, args.output, args.max_duration)