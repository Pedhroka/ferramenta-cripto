# Ferramenta de criptografia hibrida

Aplicacao Flask que cifra e decifra documentos com OpenSSL: AES-256-CBC para o conteudo e RSA-2048 para proteger a chave AES.

Uso educacional, rodando somente em localhost com arquivos de teste.

## Integrantes
- Davy Aparecido Ferreira Marcelino
- Carlos Henrique Marcelino Ferreira
- Pedro Antonio Barros de Sousa

Trabalho pratico de Seguranca de Software (UniRV, 2026).

## Requisitos
- Python 3.10 ou superior
- OpenSSL (no Git for Windows, em `C:\Program Files\Git\ucrt64\bin\openssl.exe`). Se estiver em outro lugar, defina a variavel `OPENSSL_BIN` com o caminho completo.

## Instalacao
```
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

## Testes
```
python -m pytest -v
```

## Executar
```
python app.py
```
Abra http://127.0.0.1:5000 no navegador.

## Chaves
As chaves nao ficam no repositorio. Gere-as fora da pasta do projeto:
```
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out privada.pem
openssl rsa -in privada.pem -pubout -out publica.pem
```
Use `publica.pem` para cifrar e `privada.pem` para decifrar.

## Assinatura digital de PDF (X.509 + PAdES)

Funcionalidades: geração de chave RSA-2048 e certificado X.509 autoassinado, assinatura digital incorporada em PDF (padrão PAdES, via pyHanko), validação da assinatura e detecção de alterações depois de assinado.

Uso pela linha de comando:
```
python assinatura_cli.py gerar-certificado --nome "Seu Nome" --org "Sua Organizacao" --pais BR --dias 365
python assinatura_cli.py assinar --pdf documento.pdf --chave chaves/chave_privada.pem --certificado chaves/certificado.crt --saida documento_assinado.pdf
python assinatura_cli.py validar --pdf documento_assinado.pdf
```

A chave privada gerada em `chaves/` nao deve ser publicada; o `.gitignore` ja cobre arquivos `.pem`. O certificado publico (`chaves/certificado.crt`) pode ser compartilhado. A pasta `exemplos/` traz um certificado publico gerado pela aplicacao e PDFs de teste (original, assinado e alterado).

A validacao separa tres resultados:
- **Integridade:** o conteudo assinado nao foi alterado.
- **Assinatura valida para o documento:** a assinatura confere com a chave do certificado e a integridade esta preservada.
- **Certificado confiavel:** a cadeia chega a uma raiz confiavel. Com certificado autoassinado, este resultado e sempre "nao".

Limitacoes conhecidas:
- A assinatura so esta disponivel pela linha de comando. A interface web cobre apenas a cifragem de arquivos.
- A compatibilidade com o Adobe Acrobat Reader precisa ser verificada abrindo `exemplos/documento_assinado.pdf` no proprio programa.
- Nao ha carimbo de tempo (timestamp) nem uma cadeia de certificados de uma autoridade certificadora.
