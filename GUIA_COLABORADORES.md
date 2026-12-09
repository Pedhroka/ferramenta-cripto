# Guia para colaboradores

Este guia explica o projeto, como colocá-lo para funcionar no seu computador e o que cada integrante precisa fazer até a entrega.

O projeto tem duas partes:

1. **Cifragem híbrida de arquivos** (já existia): interface web com Flask, que cifra um arquivo com AES-256 e protege a chave AES com RSA-2048.
2. **Assinatura digital de PDF** (novo): gera um certificado X.509 autoassinado, assina um PDF com a chave privada, valida a assinatura e detecta alterações depois de assinado.

---

## 1. Conceitos que aparecem na apresentação

- **Chave pública e chave privada (RSA-2048):** o par de chaves. A chave privada assina e decifra, e fica só com o dono. A chave pública verifica assinaturas e cifra, e pode ser compartilhada.
- **Função hash (SHA-256):** gera uma "impressão digital" de um conteúdo. Qualquer mudança no conteúdo muda o hash.
- **Certificado X.509:** documento que associa uma chave pública a um titular (nome, organização, país e validade). Neste projeto ele é **autoassinado**: emissor e titular são a mesma entidade, sem autoridade certificadora. Por isso o validador informa que o certificado **não é confiável**.
- **Assinatura PAdES:** padrão de assinatura de PDF. A assinatura fica dentro do próprio arquivo, e ferramentas como o Adobe Acrobat conseguem verificá-la.

---

## 2. Preparar o ambiente (Windows)

Pré-requisitos:
- Python 3.10 ou superior.
- Git.
- OpenSSL. Com o Git for Windows, ele costuma estar em `C:\Program Files\Git\ucrt64\bin\openssl.exe`. Se estiver em outro lugar, defina a variável `OPENSSL_BIN` com o caminho completo do executável.

Passos:

```
git clone https://github.com/Pedhroka/ferramenta-cripto.git
cd ferramenta-cripto
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
```

**No PowerShell** (o comando `.venv\Scripts\activate` é do Prompt de Comando):

```
.\.venv\Scripts\Activate.ps1
```

Se o PowerShell bloquear o script, rode uma vez (não precisa de administrador):

```
Set-ExecutionPolicy -Scope CurrentUser -ExecutionPolicy RemoteSigned
```

Se `python --version` mostrar `Python was not found`, o Python não está instalado de verdade: o comando `python` está apontando para o atalho da Microsoft Store. Instale o Python pelo site python.org, marque **Add python.exe to PATH** na primeira tela, feche e reabra o PowerShell. Se o erro continuar, desative os aliases do `python.exe` em Configurações > Aplicativos > Aliases de execução de aplicativo.

Para usar outro caminho do OpenSSL:

```
set OPENSSL_BIN=C:\caminho\para\openssl.exe
```

---

## 3. Rodar os testes

```
python -m pytest -v
```

Devem aparecer 11 testes passando: 5 da cifragem e 6 da assinatura. Se algum falhar, não faça commit; avise o grupo com a mensagem completa do erro.

---

## 4. Gerar um certificado e assinar um PDF

Gerar um par de chaves e um certificado (a chave privada vai para `chaves/`, que não é publicada):

```
python assinatura_cli.py gerar-certificado --nome "Seu Nome" --org "UniRV" --pais BR --dias 365
```

Isso cria:
- `chaves/chave_privada.pem`: **não compartilhe**.
- `chaves/certificado.crt`: certificado público.

Assinar um PDF de teste:

```
python assinatura_cli.py assinar --pdf exemplos/documento_teste.pdf --chave chaves/chave_privada.pem --certificado chaves/certificado.crt --saida meu_assinado.pdf
```

Se a chave tiver senha, acrescente `--senha SUA_SENHA`. Evite digitar senhas reais em comandos que ficam no histórico do terminal.

Validar uma assinatura:

```
python assinatura_cli.py validar --pdf meu_assinado.pdf
```

A saída mostra titular, emissor, validade, se o documento está íntegro, se a assinatura é válida para ele e se o certificado é confiável. Com certificado autoassinado, a última linha deve sempre mostrar **não**.

Testar a detecção de alteração: abra o PDF assinado num editor de texto binário, altere um caractere do conteúdo e salve como outro arquivo. Depois valide esse arquivo. A integridade deve aparecer como **NAO**.

Os exemplos já prontos estão em `exemplos/`:
- `documento_teste.pdf`: original, sem assinatura.
- `documento_assinado.pdf`: assinado com o certificado de exemplo.
- `documento_alterado.pdf`: versão alterada do assinado.
- `certificado_exemplo.crt`: certificado público de exemplo.

---

## 5. Rodar a cifragem pela interface web

Gerar um par de chaves RSA fora da pasta do projeto, para a cifragem (diferente do certificado da assinatura):

```
openssl genpkey -algorithm RSA -pkeyopt rsa_keygen_bits:2048 -out privada.pem
openssl rsa -in privada.pem -pubout -out publica.pem
```

Depois:

```
python app.py
```

Abra `http://127.0.0.1:5000` no navegador. Na tela de cifragem, envie um arquivo de teste e `publica.pem`; na tela de decifragem, envie o pacote `.zip` e `privada.pem`. O sistema informa se o SHA-256 do arquivo restaurado confere com o original.

**Não use arquivos reais ou dados pessoais**, e não suba `.pem` nem `.zip` para o repositório (o `.gitignore` já bloqueia isso).

---

## 6. Tarefas por integrante

Cada pessoa explica uma parte, mas **todos** precisam rodar o fluxo completo e saber responder perguntas sobre o projeto inteiro.

### Pessoa A: certificado X.509 e chaves
- Arquivo principal: `certificado_x509.py`.
- Explicar: o par RSA-2048, o que é um certificado X.509, o que significa "autoassinado", a validade e o `KeyUsage` (assinatura digital).
- Demonstrar: `gerar-certificado` e a leitura dos campos do `.crt`, por exemplo com `openssl x509 -in exemplos/certificado_exemplo.crt -text -noout`.
- Perguntas que pode receber: por que a chave privada não sai do computador; o que acontece se a senha da chave estiver errada.

### Pessoa B: assinatura e validação de PDF
- Arquivo principal: `assinatura_pdf.py`.
- Explicar: como a assinatura entra no PDF (campo `Assinatura1`, padrão PAdES); a diferença entre "assinatura válida" e "conteúdo íntegro"; por que o certificado aparece como não confiável.
- **Tarefa urgente:** abrir `exemplos/documento_assinado.pdf` no Adobe Acrobat Reader, verificar a assinatura e tirar prints. Essa verificação ainda não foi feita.
- Perguntas que pode receber: o papel do hash na assinatura; por que alterar um byte invalida a assinatura.

### Pessoa C: cifragem híbrida, testes e CLI
- Arquivos principais: `crypto_utils.py`, `app.py`, `templates/`, `assinatura_cli.py`, `tests/`.
- Explicar: o envelope híbrido (AES-256-CBC para o conteúdo, RSA-OAEP para a chave AES); por que RSA sozinho não serve para arquivos grandes; o que os testes cobrem.
- Tarefa: completar o `README.md` com os nomes de todos os integrantes (item obrigatório da entrega).
- Demonstrar: `python -m pytest -v` e o fluxo de cifrar e decifrar pela interface web.

---

## 7. Como colaborar no código (passo a passo)

A regra é simples: **ninguém mexe direto na `master`**. Cada pessoa trabalha numa branch própria e pede a junção (Pull Request) no GitHub. O líder revisa e aprova.

### Uma vez só: configurar o Git
```
git config --global user.name "Seu Nome"
git config --global user.email "seu-email@exemplo.com"
```

### Toda vez que for mexer no projeto

**Passo 1 – Atualizar a sua cópia**
```
git checkout master
git pull
```

**Passo 2 – Criar uma branch para a sua tarefa**
```
git checkout -b minha-tarefa
```
Use um nome curto e sem espaços, por exemplo `readme-pessoa-c` ou `teste-acrobat`.

**Passo 3 – Fazer a alteração e testar**
Edite os arquivos normalmente e rode os testes:
```
python -m pytest -v
```

**Passo 4 – Conferir o que mudou**
```
git status
git diff
```
`git status` mostra os arquivos alterados. Se aparecer algum `.pem`, `chaves/` ou senha, **pare e não faça commit**.

**Passo 5 – Salvar a alteração (commit)**
Adicione só os arquivos que você mudou:
```
git add README.md
git commit -m "Explique a mudança em uma linha"
```

**Passo 6 – Enviar a branch para o GitHub**
```
git push -u origin minha-tarefa
```
Na primeira vez, o `-u` basta. Depois, use só `git push`.

**Passo 7 – Abrir o Pull Request**
1. Abra `https://github.com/Pedhroka/ferramenta-cripto`.
2. O GitHub mostra um aviso amarelo com a sua branch. Clique em **Compare & pull request**.
3. Escreva um título curto e uma descrição do que mudou. Clique em **Create pull request**.
4. Avise o grupo. O líder revisa e clica em **Merge**.

### Regras para evitar problemas
- Sempre faça `git pull` antes de começar uma tarefa nova.
- Uma branch por tarefa. Não reaproveite uma branch antiga para outro assunto.
- Não use `git push --force`.
- Não altere arquivos de outra pessoa sem combinar antes.
- Se o `git pull` ou o `git push` der erro, pare e mande a mensagem completa para o grupo. Não tente resolver apagando arquivos.

### Se algo der errado
- **Quero desfazer alterações que ainda não commitei:** `git checkout -- nome-do-arquivo` (apaga a alteração daquele arquivo; confirme antes).
- **Quero voltar para a master limpa:** `git checkout master` e depois `git pull`.

---

## 8. Antes da entrega

- [ ] Todos os 11 testes passam.
- [ ] `exemplos/documento_assinado.pdf` foi aberto no Adobe Acrobat, com print.
- [ ] O README tem os nomes de todos os integrantes.
- [ ] Nenhuma chave privada (`.pem`) ou senha está no repositório.
- [ ] Cada integrante consegue explicar a sua parte e rodar o fluxo completo.

---

## 9. Limitações conhecidas

- A assinatura só funciona pela linha de comando. A interface web cobre apenas a cifragem.
- O certificado é autoassinado, então a validação sempre informa que ele não é confiável. Isso é o esperado para a atividade.
- Não há carimbo de tempo (timestamp) nem cadeia de certificados de uma autoridade certificadora.
- A compatibilidade com o Adobe Acrobat ainda precisa ser confirmada.
