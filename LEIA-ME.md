# Galeria via GitHub — roteiro explicado

Objetivo: consumir as miniaturas de `imagens-redimensionadas` numa página
`/galeria`, sem depender do Docker do PC de casa. Quem monta a imagem
passa a ser o GitHub Actions.

## O que tem nesta pasta

- `app.py` — o mesmo site de upload da v1, mais a rota `/galeria`.
  A galeria lista os arquivos de `imagens-redimensionadas` e, como o
  contêiner é privado, gera um link SAS de leitura válido por
  10 minutos para cada imagem. Link expira, imagem continua privada.
  A chave do Blob continua fora do código: vem da variável de ambiente
  `AZURE_STORAGE_CONNECTION_STRING` que já está no Container App.
- `requirements.txt` — as bibliotecas (flask, azure-storage-blob). Igual à v1.
- `Dockerfile` — a receita da imagem. Igual à v1.
- `.github/workflows/build-push.yml` — o robô do GitHub: a cada push na
  `main`, ele monta a imagem e empurra para o registro
  `adiltonacr1445` com a etiqueta `upload-imagens:v2`.

## Passo a passo (um de cada vez, conferindo)

1. **Conta no GitHub** — se ainda não tiver, criar é gratuito.
   Repositório novo, privado, nome sugerido: `upload-imagens`.
2. **Segredos no GitHub** — no repositório: Settings → Secrets and
   variables → Actions → New repository secret. Criar dois:
   - `ACR_USERNAME` — usuário admin do registro `adiltonacr1445`
     (portal → registro → Chaves de acesso).
   - `ACR_PASSWORD` — a senha admin do mesmo lugar.
   Colar direto no GitHub, nunca no chat. É a mesma lógica da cadeia
   de conexão: segredo mora no cofre da plataforma, não no código.
3. **Subir os arquivos pelo navegador** — no repositório vazio,
   "uploading an existing file": arrastar `app.py`, `requirements.txt`
   e `Dockerfile`. O arquivo do robô precisa ficar no caminho
   `.github/workflows/build-push.yml`; pelo site dá para criar com
   Add file → Create new file e digitar esse caminho inteiro no nome.
   Não precisa instalar git nem Docker no PC da empresa.
4. **Conferir o robô** — aba Actions do repositório: a execução
   "Montar e publicar a imagem do site" tem que ficar verde.
   Verde = imagem `upload-imagens:v2` na loja.
5. **Apontar o Container App pra v2** — portal → Container App
   `upload-imagens` → Revisões → criar nova revisão trocando só a
   etiqueta da imagem de `v1` para `v2`. A v1 continua lá: se algo
   der errado, volta pra revisão anterior (rollback).
6. **Testar** — abrir o site em `/galeria`: as 5 miniaturas têm que
   aparecer. Depois subir uma imagem nova, esperar a Function
   redimensionar e atualizar a galeria.

## O que fica pra depois (de propósito)

- Automatizar também o passo 5 (o GitHub atualizar o Container App
  sozinho) pede uma identidade do GitHub na Azure (OIDC). É a fase
  profissional seguinte; hoje o clique no portal ensina onde a
  revisão mora.
- Trocar o login admin do registro por identidade gerenciada e a
  variável comum por segredo referenciado, como já estava no plano.
- Apagar o registro extra `cad3695d1ec0acr`.
