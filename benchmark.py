import csv
import socket
import statistics
import sys
import time

from common import TCP_NOME, TIMEOUT, UDP_NOME, resolver

N = int(sys.argv[1]) if len(sys.argv) > 1 else 100
EXPR = "12 * 7"


def tcp_nova_conexao(alvo):
    t0 = time.perf_counter()
    with socket.create_connection(alvo, timeout=TIMEOUT) as s:
        s.sendall((EXPR + "\n").encode())
        s.makefile("r").readline()
    return (time.perf_counter() - t0) * 1000


def tcp_reutilizada(alvo, n):
    tempos = []
    with socket.create_connection(alvo, timeout=TIMEOUT) as s, s.makefile("rw", newline="\n") as f:
        for _ in range(n):
            t0 = time.perf_counter()
            f.write(EXPR + "\n"); f.flush()
            f.readline()
            tempos.append((time.perf_counter() - t0) * 1000)
    return tempos


def udp(alvo, n):
    tempos = []
    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.settimeout(TIMEOUT)
        for _ in range(n):
            t0 = time.perf_counter()
            s.sendto(EXPR.encode(), alvo)
            s.recvfrom(1024)
            tempos.append((time.perf_counter() - t0) * 1000)
    return tempos


def main():
    try:
        alvo_tcp, alvo_udp = resolver(TCP_NOME), resolver(UDP_NOME)
    except OSError as e:
        print(f"Servidor de nomes indisponível: {e}")
        return 1
    if not alvo_tcp or not alvo_udp:
        print("Serviços TCP/UDP não registrados. Suba os servidores primeiro.")
        return 1

    resultados = {
        "TCP (nova conexao por requisicao)": [tcp_nova_conexao(alvo_tcp) for _ in range(N)],
        "TCP (conexao reutilizada)": tcp_reutilizada(alvo_tcp, N),
        "UDP": udp(alvo_udp, N),
    }

    print(f"{N} requisições de '{EXPR}' por cenário (tempos em ms)")
    print(f"{'Cenário':38} {'média':>8} {'mediana':>8} {'mín':>8} {'máx':>8}")
    with open("resultados.csv", "w", newline="") as arq:
        w = csv.writer(arq)
        w.writerow(["cenario", "media_ms", "mediana_ms", "min_ms", "max_ms"])
        for nome, t in resultados.items():
            linha = [statistics.mean(t), statistics.median(t), min(t), max(t)]
            print(f"{nome:38} " + " ".join(f"{v:8.3f}" for v in linha))
            w.writerow([nome] + [f"{v:.4f}" for v in linha])
    print("Salvo em resultados.csv")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())