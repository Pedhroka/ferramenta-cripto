"""Geracao e leitura de certificados X.509 autoassinados (RSA-2048).

Funcionalidade 1 da atividade de assinatura digital de PDF:
gera o par de chaves, cria o certificado X.509 com os dados do titular
e o periodo de validade, e permite exporta-lo em PEM.
"""

import datetime

from cryptography import x509
from cryptography.hazmat.primitives import hashes, serialization
from cryptography.hazmat.primitives.asymmetric import rsa
from cryptography.x509.oid import NameOID

TAMANHO_CHAVE = 2048  # minimo exigido pela atividade


def gerar_certificado(nome_comum, organizacao, pais, dias_validade, senha=None):
    """Gera um par RSA-2048 e um certificado X.509 autoassinado.

    Retorna (chave_privada_pem, certificado_pem). A chave privada so e cifrada
    se uma senha for informada; a senha nunca deve ser gravada no repositorio.
    """
    if len(pais) != 2:
        raise ValueError("O pais deve ser o codigo de 2 letras (ex.: BR).")
    if dias_validade <= 0:
        raise ValueError("O periodo de validade deve ser positivo.")

    chave = rsa.generate_private_key(public_exponent=65537, key_size=TAMANHO_CHAVE)

    nome = x509.Name([
        x509.NameAttribute(NameOID.COUNTRY_NAME, pais),
        x509.NameAttribute(NameOID.ORGANIZATION_NAME, organizacao),
        x509.NameAttribute(NameOID.COMMON_NAME, nome_comum),
    ])
    agora = datetime.datetime.now(datetime.timezone.utc)

    certificado = (
        x509.CertificateBuilder()
        .subject_name(nome)
        .issuer_name(nome)  # autoassinado: emissor e titular sao o mesmo
        .public_key(chave.public_key())
        .serial_number(x509.random_serial_number())
        .not_valid_before(agora)
        .not_valid_after(agora + datetime.timedelta(days=dias_validade))
        .add_extension(x509.BasicConstraints(ca=False, path_length=None), critical=True)
        .add_extension(
            x509.KeyUsage(
                digital_signature=True,
                content_commitment=True,
                key_encipherment=False,
                data_encipherment=False,
                key_agreement=False,
                key_cert_sign=False,
                crl_sign=False,
                encipher_only=False,
                decipher_only=False,
            ),
            critical=True,
        )
        .sign(chave, hashes.SHA256())
    )

    if senha:
        criptografia = serialization.BestAvailableEncryption(senha.encode())
    else:
        criptografia = serialization.NoEncryption()

    chave_pem = chave.private_bytes(
        encoding=serialization.Encoding.PEM,
        format=serialization.PrivateFormat.PKCS8,
        encryption_algorithm=criptografia,
    )
    cert_pem = certificado.public_bytes(serialization.Encoding.PEM)
    return chave_pem, cert_pem


def descrever_certificado(cert_pem):
    """Extrai os dados do certificado para exibicao (funcionalidade 3)."""
    cert = x509.load_pem_x509_certificate(cert_pem)

    return {
        "titular": cert.subject.rfc4514_string(),
        "emissor": cert.issuer.rfc4514_string(),
        "numero_serie": hex(cert.serial_number),
        "valido_de": cert.not_valid_before_utc.isoformat(),
        "valido_ate": cert.not_valid_after_utc.isoformat(),
        "autoassinado": cert.subject == cert.issuer,
    }
