import os
import redis
import json
import requests
from bs4 import BeautifulSoup
from urllib.parse import urljoin

# Conecta ao Redis usando a variável de ambiente fornecida pelo Docker Compose
redis_url = os.getenv("REDIS_URL", "redis://localhost:6379")
cache = redis.from_url(redis_url)

def extract_links(url):
    """
    Extrai links de uma URL, usando um cache para acelerar as respostas.
    """
    try:
        # 1. Tenta obter o resultado do cache primeiro
        cached_links = cache.get(url)
        if cached_links:
            print(f"Cache HIT for {url}")
            return json.loads(cached_links) # Retorna os dados do cache

        # 2. Se não estiver no cache (CACHE MISS), extrai os links da web
        print(f"Cache MISS for {url}")
        response = requests.get(url, timeout=5)
        soup = BeautifulSoup(response.text, "html.parser")
        links = []
        for a_tag in soup.find_all("a", href=True):
            text = ' '.join(a_tag.get_text().split())
            href = urljoin(url, a_tag['href'])
            links.append({"text": text or "[IMG]", "href": href})

        # 3. Salva o resultado no cache antes de retornar
        # O 'ex=3600' define que a chave expira em 1 hora (3600 segundos)
        cache.set(url, json.dumps(links), ex=3600)

        return links
    except requests.RequestException as e:
        print(f"Could not fetch URL: {e}")
        return []
