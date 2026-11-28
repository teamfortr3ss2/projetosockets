import socket

from common import UDP_HOST, UDP_PORT, UDP_NOME, calcula, registrar


def main():
    try:
        resp = registrar(UDP_NOME, UDP_HOST, UDP_PORT)
    except OSError as e:
        print(f"Servidor de nomes indisponível ({e}). Suba-o primeiro.")
        return 1
    if resp != "OK":
        print(f"Registro recusado: {resp}")
        return 1
    print(f"Registrado como '{UDP_NOME}' ({UDP_HOST}:{UDP_PORT})", flush=True)

    with socket.socket(socket.AF_INET, socket.SOCK_DGRAM) as s:
        s.bind((UDP_HOST, UDP_PORT))
        while True:
            dados, addr = s.recvfrom(1024)
            expr = dados.decode("utf-8", errors="replace").strip()
            resp = calcula(expr)
            print(f"[UDP] {addr} '{expr}' -> {resp}", flush=True)
            s.sendto(resp.encode("utf-8"), addr)


if __name__ == "__main__":
    raise SystemExit(main())