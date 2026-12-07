"""Assinatura e validacao digital de PDF (PAdES) com pyHanko.

Funcionalidade 2: assina o PDF com a chave privada e incorpora a assinatura
no proprio arquivo, sem alterar o conteudo original.
Funcionalidade 3 e 4: lista as assinaturas, verifica a integridade
criptografica, detecta alteracoes posteriores e separa "assinatura invalida"
de "certificado nao confiavel".
"""

import io
import os
import tempfile

from pyhanko.pdf_utils.incremental_writer import IncrementalPdfFileWriter
from pyhanko.pdf_utils.reader import PdfFileReader
from pyhanko.sign import signers
from pyhanko.sign.validation import validate_pdf_signature
from pyhanko_certvalidator.context import ValidationContext
from cryptography import x509
from cryptography.hazmat.primitives import serialization

from certificado_x509 import descrever_certificado


class ErroAssinatura(Exception):
    """Erro esperado ao assinar ou validar (senha errada, PDF invalido etc.)."""


def assinar_pdf(pdf_original, chave_pem, cert_pem, senha=None, motivo="Assinatura digital"):
    """Assina o PDF e devolve os bytes do novo arquivo, com a assinatura incorporada."""
    with tempfile.TemporaryDirectory() as tmp:
        caminho_chave = os.path.join(tmp, "chave.pem")
        caminho_cert = os.path.join(tmp, "cert.pem")
        with open(caminho_chave, "wb") as f:
            f.write(chave_pem)
        with open(caminho_cert, "wb") as f:
            f.write(cert_pem)

        try:
            assinante = signers.SimpleSigner.load(
                caminho_chave, caminho_cert,
                key_passphrase=senha.encode() if senha else None,
            )
        except Exception as e:
            raise ErroAssinatura(f"Nao foi possivel carregar a chave privada: {e}") from e
        if assinante is None:
            raise ErroAssinatura("Nao foi possivel carregar a chave privada (senha incorreta?).")

        try:
            escritor = IncrementalPdfFileWriter(io.BytesIO(pdf_original))
        except Exception as e:
            raise ErroAssinatura(f"O arquivo enviado nao e um PDF valido: {e}") from e

        metadados = signers.PdfSignatureMetadata(field_name="Assinatura1", reason=motivo)
        assinador = signers.PdfSigner(metadados, signer=assinante)
        saida = io.BytesIO()
        assinador.sign_pdf(escritor, output=saida)
        return saida.getvalue()


def validar_pdf(pdf_bytes):
    """Valida todas as assinaturas do PDF.

    Retorna uma lista (vazia se o PDF nao tiver assinaturas). Cada item traz:
    - integra: o conteudo assinado nao foi alterado (verificacao criptografica);
    - assinatura_valida: a assinatura criptografica esta correta;
    - certificado_confiavel: a cadeia chega a uma raiz confiada (aqui, nenhuma);
    - certificado: dados do certificado do assinante;
    - resumo: texto curto para exibicao.
    """
    try:
        leitor = PdfFileReader(io.BytesIO(pdf_bytes))
    except Exception as e:
        raise ErroAssinatura(f"O arquivo enviado nao e um PDF valido: {e}") from e

    resultados = []
    for assinatura in leitor.embedded_signatures:
        # Sem raizes confiadas: o certificado autoassinado nao e confiavel.
        contexto = ValidationContext(trust_roots=[])
        status = validate_pdf_signature(assinatura, signer_validation_context=contexto)

        cert = x509.load_der_x509_certificate(assinatura.signer_cert.dump())
        dados_cert = descrever_certificado(cert.public_bytes(serialization.Encoding.PEM))

        # pyHanko separa duas coisas:
        # - status.valid: a assinatura criptografica confere com a chave do certificado;
        # - status.intact: o conteudo assinado nao foi alterado depois da assinatura.
        # A assinatura so e valida para o documento se as duas forem verdadeiras.
        resultados.append({
            "campo": assinatura.field_name,
            "integra": bool(status.intact),
            "assinatura_valida": bool(status.intact and status.valid),
            "certificado_confiavel": bool(status.trusted),
            "certificado": dados_cert,
            "resumo": str(status.summary),
        })
    return resultados


