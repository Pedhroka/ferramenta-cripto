import os
import sys

import pytest
from cryptography.hazmat.primitives import serialization

ROOT = os.path.join(os.path.dirname(__file__), "..")
sys.path.insert(0, ROOT)

from assinatura_pdf import ErroAssinatura, assinar_pdf, validar_pdf  # noqa: E402
from certificado_x509 import descrever_certificado, gerar_certificado  # noqa: E402


def pdf_minimo(texto=b"Documento de teste"):
    """PDF valido com uma pagina e texto visivel (fonte Helvetica), montado byte a byte."""
    conteudo = b"BT /F1 24 Tf 72 700 Td (" + texto + b") Tj ET"
    objs = [
        b"<< /Type /Catalog /Pages 2 0 R >>",
        b"<< /Type /Pages /Kids [3 0 R] /Count 1 >>",
        b"<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] /Contents 4 0 R "
        b"/Resources << /Font << /F1 5 0 R >> >> >>",
        b"<< /Length %d >>\nstream\n" % len(conteudo) + conteudo + b"\nendstream",
        b"<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>",
    ]
    corpo = b"%PDF-1.4\n"
    offsets = []
    for i, obj in enumerate(objs, start=1):
        offsets.append(len(corpo))
        corpo += b"%d 0 obj\n" % i + obj + b"\nendobj\n"
    xref = len(corpo)
    corpo += b"xref\n0 %d\n" % (len(objs) + 1) + b"0000000000 65535 f \n"
    for off in offsets:
        corpo += b"%010d 00000 n \n" % off
    corpo += b"trailer\n<< /Size %d /Root 1 0 R >>\nstartxref\n%d\n%%%%EOF\n" % (len(objs) + 1, xref)
    return corpo


@pytest.fixture(scope="module")
def identidade():
    return gerar_certificado("Teste Assinatura", "UniRV", "BR", 30)


def test_certificado_rsa_2048_autoassinado(identidade):
    chave_pem, cert_pem = identidade
    chave = serialization.load_pem_private_key(chave_pem, password=None)
    assert chave.key_size == 2048
    dados = descrever_certificado(cert_pem)
    assert dados["autoassinado"] is True
    assert "Teste Assinatura" in dados["titular"]


def test_pdf_assinado_e_integro(identidade):
    chave_pem, cert_pem = identidade
    assinado = assinar_pdf(pdf_minimo(), chave_pem, cert_pem)
    resultados = validar_pdf(assinado)
    assert len(resultados) == 1
    r = resultados[0]
    assert r["integra"] is True
    assert r["assinatura_valida"] is True
    # Autoassinado: a validacao reconhece que o certificado nao tem cadeia confiavel.
    assert r["certificado_confiavel"] is False
    assert r["certificado"]["autoassinado"] is True


def test_alteracao_apos_assinatura_e_detectada(identidade):
    chave_pem, cert_pem = identidade
    assinado = bytearray(assinar_pdf(pdf_minimo(), chave_pem, cert_pem))
    posicao = assinado.find(b"Documento") + 2
    assinado[posicao] ^= 0x01  # altera um byte do conteudo assinado
    r = validar_pdf(bytes(assinado))[0]
    assert r["integra"] is False
    assert r["assinatura_valida"] is False


def test_pdf_sem_assinatura_retorna_lista_vazia():
    assert validar_pdf(pdf_minimo()) == []


def test_senha_errada_impede_assinatura():
    chave_protegida, cert_protegido = gerar_certificado("Com Senha", "UniRV", "BR", 30, senha="correta")
    with pytest.raises(ErroAssinatura):
        assinar_pdf(pdf_minimo(), chave_protegida, cert_protegido, senha="errada")


def test_arquivo_que_nao_e_pdf_falha(identidade):
    chave_pem, cert_pem = identidade
    with pytest.raises(ErroAssinatura):
        validar_pdf(b"isto nao e um pdf")
