import socket
import sys
import time

from common import TIMEOUT, UDP_NOME, resolver


def main():
    try:
        alvo = resolver(UDP_NOME)
    except OSError as e:
        print(f"Não foi possível falar com o servidor de nomes: {e}")
        return 1
    if alvo is None:
        print(f"Serviço '{UDP_NOME}' não está registrado.")
        return 1
    print(f"Serviço '{UDP_NOME}' resolvido: {alvo[0]}:{alvo[1]}")

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as sock:
        sock.settimeout(TIMEOUT)
        contas = [" ".join(sys.argv[1:])] if len(sys.argv) > 1 else None
        while True:
            if contas is not None:
                if not contas:
                    break
                expr = contas.pop(0)
            else:
                expr = input("Conta (ex.: 2 + 3, 'sair' para encerrar): ").strip()
                if expr.lower() == "sair":
                    break
            try:
                t0 = time.perf_counter()
                sock.sendto(expr.encode("utf-8"), alvo)
                dados, _ = sock.recvfrom(1024)
                t1 = time.perf_counter()
            except socket.timeout:
                print("Sem resposta do servidor (timeout). Pacote UDP pode ter sido perdido.")
                return 1
            except OSError as e:
                print(f"Erro de comunicação: {e}")
                return 1
            print(f"Resultado: {dados.decode().strip()} | Tempo da requisição: {(t1 - t0) * 1000:.3f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())