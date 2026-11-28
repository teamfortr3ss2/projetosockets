import sys

from common import resolver

NOME = sys.argv[1] if len(sys.argv) > 1 else "servico_fantasma"


def main():
    try:
        alvo = resolver(NOME)
    except OSError as e:
        print(f"Não foi possível falar com o servidor de nomes: {e}")
        return 1
    if alvo is None:
        print(f"Serviço '{NOME}' não encontrado no servidor de nomes. Verifique o nome e tente novamente.")
        return 0
    print(f"Serviço '{NOME}' encontrado em {alvo[0]}:{alvo[1]}")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())