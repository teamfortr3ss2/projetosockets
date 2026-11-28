import socket
import threading

from common import NS_HOST, NS_PORT

tabela = {}
lock = threading.Lock()


def entrada_valida(ip, porta):
    try:
        socket.inet_aton(ip)
    except OSError:
        return False
    return porta.isdigit() and 1024 <= int(porta) <= 65535


def processa(linha):
    p = linha.strip().split()
    if not p:
        return "ERRO comando_vazio"
    if p[0] == "REGISTER":
        if len(p) != 4 or not entrada_valida(p[2], p[3]):
            return "ERRO entrada_invalida"
        with lock:
            tabela[p[1]] = (p[2], int(p[3]))
        print(f"[REGISTER] {p[1]} -> {p[2]}:{p[3]}", flush=True)
        return "OK"
    if p[0] == "LOOKUP":
        if len(p) != 2:
            return "ERRO entrada_invalida"
        with lock:
            r = tabela.get(p[1])
        if r is None:
            print(f"[LOOKUP] {p[1]} -> nao encontrado", flush=True)
            return "ERRO nao_encontrado"
        print(f"[LOOKUP] {p[1]} -> {r[0]}:{r[1]}", flush=True)
        return f"OK {r[0]} {r[1]}"
    return "ERRO comando_invalido"


def trata_cliente(conn, addr):
    try:
        with conn, conn.makefile("rw", encoding="utf-8", newline="\n") as f:
            for linha in f:
                f.write(processa(linha) + "\n")
                f.flush()
    except (ConnectionError, OSError):
        pass


def main():
    with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as s:
        s.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
        s.bind((NS_HOST, NS_PORT))
        s.listen()
        print(f"Servidor de nomes ouvindo em {NS_HOST}:{NS_PORT}", flush=True)
        while True:
            conn, addr = s.accept()
            threading.Thread(target=trata_cliente, args=(conn, addr), daemon=True).start()


if __name__ == "__main__":
    main()