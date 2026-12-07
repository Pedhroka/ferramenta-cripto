"""Interface de linha de comando da assinatura digital de PDF.

Exemplos:
  python assinatura_cli.py gerar-certificado --nome "Pedro" --org "UniRV" --pais BR --dias 365
  python assinatura_cli.py assinar --pdf contrato.pdf --chave chaves/chave_privada.pem \
      --certificado chaves/certificado.crt --saida contrato_assinado.pdf
  python assinatura_cli.py validar --pdf contrato_assinado.pdf
"""

import argparse
import os
import sys

from assinatura_pdf import ErroAssinatura, assinar_pdf, validar_pdf
from certificado_x509 import gerar_certificado


def cmd_gerar_certificado(args):
    os.makedirs(args.saida, exist_ok=True)
    chave_pem, cert_pem = gerar_certificado(
        args.nome, args.org, args.pais, args.dias, senha=args.senha
    )
    caminho_chave = os.path.join(args.saida, "chave_privada.pem")
    caminho_cert = os.path.join(args.saida, "certificado.crt")
    with open(caminho_chave, "wb") as f:
        f.write(chave_pem)
    with open(caminho_cert, "wb") as f:
        f.write(cert_pem)
    print(f"Chave privada: {caminho_chave}  (nao publique este arquivo)")
    print(f"Certificado publico: {caminho_cert}")
    return 0


def cmd_assinar(args):
    with open(args.pdf, "rb") as f:
        pdf = f.read()
    with open(args.chave, "rb") as f:
        chave = f.read()
    with open(args.certificado, "rb") as f:
        cert = f.read()
    try:
        assinado = assinar_pdf(pdf, chave, cert, senha=args.senha, motivo=args.motivo)
    except ErroAssinatura as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    with open(args.saida, "wb") as f:
        f.write(assinado)
    print(f"PDF assinado gravado em: {args.saida}")
    return 0


def cmd_validar(args):
    with open(args.pdf, "rb") as f:
        pdf = f.read()
    try:
        resultados = validar_pdf(pdf)
    except ErroAssinatura as e:
        print(f"Erro: {e}", file=sys.stderr)
        return 1
    if not resultados:
        print("Nenhuma assinatura digital encontrada neste PDF.")
        return 0
    for i, r in enumerate(resultados, start=1):
        c = r["certificado"]
        print(f"Assinatura {i} (campo {r['campo']})")
        print(f"  Titular: {c['titular']}")
        print(f"  Emissor: {c['emissor']}")
        print(f"  Validade: {c['valido_de']} a {c['valido_ate']}")
        print(f"  Autoassinado: {'sim' if c['autoassinado'] else 'nao'}")
        print(f"  Integridade (conteudo nao alterado): {'sim' if r['integra'] else 'NAO'}")
        print(f"  Assinatura valida para este documento: {'sim' if r['assinatura_valida'] else 'NAO'}")
        print(f"  Certificado confiavel: {'sim' if r['certificado_confiavel'] else 'nao'}")
    return 0


def montar_parser():
    parser = argparse.ArgumentParser(description="Assinatura digital de PDF com X.509 e PAdES.")
    sub = parser.add_subparsers(dest="comando", required=True)

    g = sub.add_parser("gerar-certificado", help="gera chave RSA-2048 e certificado X.509 autoassinado")
    g.add_argument("--nome", required=True, help="nome comum do titular")
    g.add_argument("--org", required=True, help="organizacao")
    g.add_argument("--pais", required=True, help="codigo de 2 letras, ex.: BR")
    g.add_argument("--dias", type=int, default=365, help="validade em dias")
    g.add_argument("--senha", default=None, help="protege a chave privada (evite digitar aqui)")
    g.add_argument("--saida", default="chaves", help="pasta de saida")
    g.set_defaults(func=cmd_gerar_certificado)

    a = sub.add_parser("assinar", help="assina um PDF com a chave privada")
    a.add_argument("--pdf", required=True)
    a.add_argument("--chave", required=True, help="chave privada PEM")
    a.add_argument("--certificado", required=True, help="certificado PEM/CRT")
    a.add_argument("--senha", default=None, help="senha da chave privada, se houver")
    a.add_argument("--motivo", default="Assinatura digital")
    a.add_argument("--saida", required=True)
    a.set_defaults(func=cmd_assinar)

    v = sub.add_parser("validar", help="verifica as assinaturas de um PDF")
    v.add_argument("--pdf", required=True)
    v.set_defaults(func=cmd_validar)

    return parser


if __name__ == "__main__":
    args = montar_parser().parse_args()
    sys.exit(args.func(args))
