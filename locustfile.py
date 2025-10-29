from locust import HttpUser, task, constant

class LinkExtractorUser(HttpUser):
    # Lista de URLs que serão usadas para extrair os links
    urls_to_test = [
        "http://example.com",
        "https://www.google.com",
        "https://github.com",
        "https://www.docker.com",
        "https://www.iana.org",
        "https://www.wikipedia.org",
        "https://k6.io",
        "https://www.locust.io",
        "https://www.python.org",
        "https://www.ruby-lang.org"
    ]

    @task
    def extract_links_sequence(self):
        """
        Simula um usuário que faz 10 requisições em sequência,
        uma para cada URL da lista 'urls_to_test'.
        """
        print("Iniciando sequência de 10 extrações de link...")
        for url in self.urls_to_test:
            # passando a URL a ser extraída como um parâmetro de consulta.
            self.client.get(f"/?url={url}", name="/?url=[url]")
        print("Sequência finalizada.")
