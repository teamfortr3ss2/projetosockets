import math
import socket

# ---------- Endereços fixos ----------
NS_HOST, NS_PORT = "127.0.0.1", 5000
TCP_HOST, TCP_PORT, TCP_NOME = "127.0.0.1", 6000, "calc_tcp"
UDP_HOST, UDP_PORT, UDP_NOME = "127.0.0.1", 6001, "calc_udp"
TIMEOUT = 3


# ---------- Comunicação com o servidor de nomes ----------
def _pergunta(msg):
    with socket.create_connection((NS_HOST, NS_PORT), timeout=TIMEOUT) as s:
        s.sendall((msg + "\n").encode("utf-8"))
        return s.makefile("r", encoding="utf-8").readline().strip()


def registrar(nome, ip, porta):
    return _pergunta(f"REGISTER {nome} {ip} {porta}")


def resolver(nome):
    partes = _pergunta(f"LOOKUP {nome}").split()
    if len(partes) == 3 and partes[0] == "OK":
        return partes[1], int(partes[2])
    return None


# ---------- Lógica da calculadora ----------
OPERACOES = {
    "+": lambda a, b: a + b,
    "-": lambda a, b: a - b,
    "*": lambda a, b: a * b,
    "/": lambda a, b: a / b,
}


def calcula(expressao):
    partes = expressao.split()
    if len(partes) != 3:
        return "ERRO formato_invalido (use: <num> <+|-|*|/> <num>)"
    try:
        a, b = float(partes[0]), float(partes[2])
    except ValueError:
        return "ERRO operandos_invalidos"
    op = partes[1]
    if op not in OPERACOES:
        return "ERRO operador_invalido"
    if op == "/" and b == 0:
        return "ERRO divisao_por_zero"
    r = OPERACOES[op](a, b)
    if not math.isfinite(r):
        return "ERRO resultado_fora_do_limite"
    return str(int(r)) if r == int(r) and abs(r) < 1e15 else str(r)