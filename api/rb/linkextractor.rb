require "sinatra"
require "open-uri"
require "uri"
require "nokogiri"
require "json"
require "redis"

set :protection, :except=>:path_traversal

redis = nil # Inicializa a variável como nula

# Só tenta conectar ao Redis se a variável de ambiente for fornecida
if ENV["REDIS_URL"]
  begin
    redis = Redis.new(url: ENV["REDIS_URL"])
    redis.ping # Testa a conexão para garantir que está funcionando
    puts "Conexão com o Redis estabelecida com sucesso."
  rescue => e
    puts "Falha ao conectar com o Redis: #{e.message}"
    redis = nil # Garante que a variável permaneça nula se a conexão falhar
  end
else
  puts "Variável REDIS_URL não definida. O cache será desativado."
end

Dir.mkdir("logs") unless Dir.exist?("logs")
cache_log = File.new("logs/extraction.log", "a")

get "/" do
  "Usage: http://<hostname>[:<prt>]/api/<url>"
end

get "/api/*" do
  url = [params['splat'].first, request.query_string].reject(&:empty?).join("?")
  
  # Só tenta usar o cache se a conexão Redis foi estabelecida
  if redis
    jsonlinks = redis.get(url)
    if jsonlinks.nil?
      cache_status = "MISS"
      links = extract_links(url)
      jsonlinks = JSON.pretty_generate(links)
      redis.set(url, jsonlinks)
    else
      cache_status = "HIT"
    end
    cache_log.puts "#{Time.now.to_i}\t#{cache_status}\t#{url}"
  else
    # Se o Redis não estiver configurado, vai direto para a extração
    links = extract_links(url)
    jsonlinks = JSON.pretty_generate(links)
  end

  status 200
  headers "content-type" => "application/json"
  body jsonlinks
end

def extract_links(url)
  links = []
  begin
    doc = Nokogiri::HTML(URI.open(url))
    doc.css("a").each do |link|
      text = link.text.strip.split.join(" ")
      begin
        links.push({
          text: text.empty? ? "[IMG]" : text,
          href: URI.join(url, link["href"])
        })
      rescue
      end
    end
  rescue => e
    puts "Erro ao extrair links de #{url}: #{e.message}"
  end
  links
end
