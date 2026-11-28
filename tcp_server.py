import socket
import threading

from common import TCP_HOST, TCP_PORT, TCP_NOME, calcula, registrar


def trata_cliente(conn, addr):
    try:
        with conn, conn.makefile("rw", encoding="utf-8", newline="\n") as f:
            for linha in f:
                resp = calcula(linha.strip())
                print(f"[TCP] {addr} '{linha.strip()}' -> {resp}", flush=True)
                f.write(resp + "\n")
                f.flush()
    except (ConnectionError, OSError):
        pass


def main():
    try:
        resp = registrar(TCP_NOME, TCP_HOST, TCP_PORT)
    except OSError as e:
        print(f"Servidor de nomes indisponível ({e}). Suba-o primeiro.")
        return 1
    if resp != "OK":
        print(f"Registro recusado: {resp}")
        return 1
    print(f"Registrado como '{TCP_NOME}' ({TCP_HOST}:{TCP_PORT})", flush=True)

    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((TCP_HOST, TCP_PORT))
        s.listen()
        while True:
            conn, addr = s.accept()
            threading.Thread(target=trata_cliente, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    raise SystemExit(main())