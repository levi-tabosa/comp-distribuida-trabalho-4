<?php
$apiUrlBase = getenv('LINK_EXTRACTOR_API');

if (!$apiUrlBase) {
    http_response_code(500);
    die("Error: LINK_EXTRACTOR_API environment variable is not set.");
}

// Verifica se o parâmetro 'url' foi passado na requisição
if (isset($_GET['url'])) {
    $urlToExtract = $_GET['url'];

    // Constrói a URL final da API, garantindo que o caminho /api/ seja incluído.
    // A URL final será algo como: http://api-rb:4567/api/http://example.com
    $finalApiUrl = $apiUrlBase . '/api/' . $urlToExtract;

    // Faz a requisição para a API de extração de links
    // O file_get_contents é uma maneira simples de fazer uma requisição GET em PHP
    $response = @file_get_contents($finalApiUrl);

    if ($response === false) {
        http_response_code(502); // Bad Gateway
        echo "Error: Could not connect to the Link Extractor API.";
    } else {
        // Retorna a resposta da API (o JSON com os links) para o cliente (Locust/navegador)
        header('Content-Type: application/json');
        echo $response;
    }
    exit;
}
?>

<!-- Interface HTML para uso no navegador -->
<!DOCTYPE html>
<html>
<head>
    <title>Link Extractor</title>
</head>
<body>
    <h1>Link Extractor</h1>
    <form method="get" action="/">
        <input type="text" name="url" size="50" placeholder="http://example.com" />
        <input type="submit" value="Extract Links" />
    </form>
    <p>
        <?php
            if (isset($urlToExtract)) {
                echo "Something is wrong with the URL: " . htmlspecialchars($urlToExtract);
            }
        ?>
    </p>
</body>
</html>
