import requests
from bs4 import BeautifulSoup
import time
import os
import random
import argparse

HEADERS = {
    'User-Agent': 'Mozilla/5.0 (compatible; Googlebot/2.1; +http://www.google.com/bot.html)',
    'Referer': 'https://www.google.com/'
}

def get_track_metadata(url):
    """
    Extrai metadados (Artista - Música) de um link público do Spotify.
    """
    try:
        # Pausa aleatória para evitar bloqueio
        time.sleep(random.uniform(0.2, 0.5))
        
        # Remove parâmetros de tracking da URL
        clean_url = url.split('?')[0]
        
        response = requests.get(clean_url, headers=HEADERS, timeout=10)
        
        if response.status_code != 200:
            return None

        soup = BeautifulSoup(response.content, 'html.parser')
        
        # 1. Pega o Nome da Música (og:title)
        og_title = soup.find("meta", property="og:title")
        song_name = og_title["content"].strip() if og_title else "Desconhecido"
        
        # 2. Pega a Descrição para achar o Artista e Ano
        og_desc = soup.find("meta", property="og:description")
        description = og_desc["content"] if og_desc else ""
        
        # Formato comum da descrição:
        # "Listen to Universo on Spotify. Astrix, Rising Dust · Song · 2016"
        
        # Passo A: Limpar prefixo
        if "on Spotify. " in description:
            description = description.split("on Spotify. ")[1]
            
        # Passo B: Separar pelo ponto mediano (·)
        parts = description.split(" · ")
        
        # O Artista costuma ser o primeiro elemento
        artist_name = parts[0].strip()
        
        return f"{artist_name} - {song_name}"

    except Exception as e:
        print(f"❌ Erro ao processar {url}: {e}")
        return None

def process_links(input_file, output_file):
    """
    Lê links do arquivo de entrada e salva os nomes extraídos no arquivo de saída.
    """
    if not os.path.exists(input_file):
        print(f"Erro: O arquivo '{input_file}' não foi encontrado.")
        print("Crie um arquivo de texto com um link do Spotify por linha.")
        return

    with open(input_file, 'r', encoding='utf-8') as f:
        # Filtra apenas linhas que parecem links do Spotify
        links = [line.strip() for line in f if "open.spotify.com/track" in line]

    if not links:
        print(f"⚠️  Nenhum link do Spotify encontrado em '{input_file}'.")
        return

    print(f"🕵️‍♂️ Processando {len(links)} links do Spotify...\n")
    
    extracted = []

    for i, link in enumerate(links, 1):
        print(f"[{i}/{len(links)}] Lendo...", end='\r')
        
        full_name = get_track_metadata(link)
        
        if full_name:
            print(f"[{i}/{len(links)}] ✅ {full_name}" + " "*20)
            extracted.append(full_name)
        else:
            print(f"[{i}/{len(links)}] ❌ Falha ao extrair metadados" + " "*10)

    if extracted:
        with open(output_file, 'w', encoding='utf-8') as f:
            for track in extracted:
                f.write(track + "\n")
        print(f"\n📄 Sucesso! {len(extracted)} faixas salvas em '{output_file}'.")
    else:
        print("\n⚠️  Nenhuma faixa foi extraída com sucesso.")

if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Extrai nomes de músicas de links do Spotify.")
    parser.add_argument("-i", "--input", default="links_spotify.txt", help="Arquivo de texto com os links (padrão: links_spotify.txt)")
    parser.add_argument("-o", "--output", default="musicas.txt", help="Arquivo de saída para os nomes (padrão: musicas.txt)")
    
    args = parser.parse_args()
    
    print(f"--- Spotify Link Scraper ---")
    print(f"Entrada: {args.input}")
    print(f"Saída:   {args.output}\n")
    
    process_links(args.input, args.output)