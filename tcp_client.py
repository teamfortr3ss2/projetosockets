import socket
import sys
import time

from common import TCP_NOME, TIMEOUT, resolver


def main():
    try:
        alvo = resolver(TCP_NOME)
    except OSError as e:
        print(f"Não foi possível falar com o servidor de nomes: {e}")
        return 1
    if alvo is None:
        print(f"Serviço '{TCP_NOME}' não está registrado.")
        return 1
    print(f"Serviço '{TCP_NOME}' resolvido: {alvo[0]}:{alvo[1]}")

    try:
        t0 = time.perf_counter()
        sock = socket.create_connection(alvo, timeout=TIMEOUT)
        print(f"Conexão TCP estabelecida em {(time.perf_counter() - t0) * 1000:.3f} ms")
    except OSError as e:
        print(f"Falha ao conectar no serviço: {e}")
        return 1

    with sock, sock.makefile("rw", encoding="utf-8", newline="\n") as f:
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
                f.write(expr + "\n")
                f.flush()
                resp = f.readline().strip()
                t1 = time.perf_counter()
            except (OSError, socket.timeout) as e:
                print(f"Erro de comunicação: {e}")
                return 1
            if not resp:
                print("Servidor encerrou a conexão.")
                return 1
            print(f"Resultado: {resp} | Tempo da requisição: {(t1 - t0) * 1000:.3f} ms")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())