import os
from datetime import datetime, timedelta, timezone
from html import escape
from urllib.parse import quote

from azure.storage.blob import BlobSasPermissions, BlobServiceClient, generate_blob_sas
from flask import Flask, request

app = Flask(__name__)

# A chave continua fora do código: ela vem da variável de ambiente
# que já está configurada no Container App.
CONNECTION_STRING = os.environ["AZURE_STORAGE_CONNECTION_STRING"]
blob_service = BlobServiceClient.from_connection_string(CONNECTION_STRING)


def _connection_parts():
    """Quebra a cadeia de conexão em pedaços (nome da conta, chave etc.)."""
    parts = {}
    for item in CONNECTION_STRING.split(";"):
        if "=" in item:
            key, value = item.split("=", 1)
            parts[key] = value
    return parts


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        imagem = request.files["imagem"]
        container = blob_service.get_container_client("imagens-originais")
        container.upload_blob(imagem.filename, imagem.stream, overwrite=True)
        return f"<p>Imagem {escape(imagem.filename)} enviada!</p><p><a href='/galeria'>Ver a galeria</a></p>"

    return """
    <h1>Enviar imagem</h1>
    <form method="post" enctype="multipart/form-data">
      <input type="file" name="imagem" accept="image/*">
      <button type="submit">Enviar</button>
    </form>
    <p><a href="/galeria">Ver a galeria</a></p>
    """


@app.route("/galeria")
def galeria():
    # O contêiner é privado, então o navegador não abre o arquivo direto.
    # Para cada miniatura, geramos um link SAS de leitura válido por
    # 10 minutos. O link expira; a imagem continua privada.
    parts = _connection_parts()
    container = blob_service.get_container_client("imagens-redimensionadas")

    cards = []
    for blob in container.list_blobs():
        sas = generate_blob_sas(
            account_name=parts["AccountName"],
            container_name="imagens-redimensionadas",
            blob_name=blob.name,
            account_key=parts["AccountKey"],
            permission=BlobSasPermissions(read=True),
            expiry=datetime.now(timezone.utc) + timedelta(minutes=10),
        )
        url = (
            f"https://{parts['AccountName']}.blob.core.windows.net/"
            f"imagens-redimensionadas/{quote(blob.name)}?{sas}"
        )
        cards.append(
            f"<figure><img src='{url}' alt='{escape(blob.name)}' style='max-width:400px'>"
            f"<figcaption>{escape(blob.name)}</figcaption></figure>"
        )

    if not cards:
        return "<h1>Galeria</h1><p>Nenhuma miniatura ainda.</p><p><a href='/'>Enviar imagem</a></p>"

    return "<h1>Galeria</h1>" + "".join(cards) + "<p><a href='/'>Enviar outra imagem</a></p>"


if __name__ == "__main__":
    app.run(host="0.0.0.0", port=80)
