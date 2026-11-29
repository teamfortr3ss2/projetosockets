# Projeto Cliente-Servidor TCP/UDP — Calculadora com Servidor de Nomes

**Disciplina:** CIN 154 — Redes de Computadores (CIn/UFPE)  
**Professor:** Kelvin Lopes Dias  

**Equipe:**
- Isabella Mendes (`imsr`)
- Sergio Tavares (`stcml`)
- Guilherme Máximo (`gfm3`)

---

## Visão Geral

Aplicação distribuída de calculadora desenvolvida em Python utilizando sockets da biblioteca padrão (`socket` e `threading`). O sistema separa descoberta de serviços, transporte de rede e lógica de cálculo em três processos servidores independentes:

1. **Servidor de Nomes (`name_server.py`):** Diretório dinâmico via TCP (`127.0.0.1:5000`) que mapeia nomes lógicos para endereços (`IP:porta`).
2. **Calculadora TCP (`tcp_server.py`):** Registra-se como `calc_tcp` e atende expressões aritméticas via TCP (`127.0.0.1:6000`).
3. **Calculadora UDP (`udp_server.py`):** Registra-se via TCP como `calc_udp` e atende datagramas via UDP (`127.0.0.1:6001`).

### Fluxo de Comunicação

```text
               Servidor de Nomes (TCP 127.0.0.1:5000)
                  ▲ REGISTER               ▲ LOOKUP
                  │                        │
Calculadora TCP (TCP :6000)   Calculadora UDP (UDP :6001)   ◄── Clientes
```

1. **Registro:** Ao iniciar, cada servidor de calculadora envia `REGISTER` ao Servidor de Nomes anunciando seu nome lógico, IP e porta.
2. **Descoberta:** O cliente consulta o Servidor de Nomes (`LOOKUP`) para descobrir o IP e a porta do serviço (`calc_tcp` ou `calc_udp`).
3. **Execução Direta:** De posse do endereço, o cliente envia a conta diretamente para a calculadora escolhida.

---

## Requisitos

- **Python 3.8+**
- **Make** (opcional, para automação via `Makefile`)

---

## Como Executar

### Opção 1: Automação via Makefile (um único terminal)

Na raiz do repositório, utilize os comandos abaixo:

```bash
make servidores                  # Inicia name_server, tcp_server e udp_server em segundo plano
make cliente_tcp EXPR="2 + 3"    # Consulta calc_tcp e executa a operação via TCP
make cliente_udp EXPR="10 / 4"   # Consulta calc_udp e executa a operação via UDP
make inexistente                 # Demonstra o tratamento de serviço não registrado
make benchmark                   # Executa o comparativo de desempenho (TCP vs. UDP)
make parar                       # Encerra todos os servidores em execução
```

### Opção 2: Execução Manual (terminais separados)

Abra três terminais e inicie os servidores nesta ordem:

```bash
# Terminal 1 (deve ser sempre o primeiro)
python3 name_server.py

# Terminal 2
python3 tcp_server.py

# Terminal 3
python3 udp_server.py
```

Em um quarto terminal, execute os clientes ou o benchmark:

```bash
python3 tcp_client.py "2 + 3"    # Execução direta via argumento
python3 tcp_client.py            # Sem argumentos, inicia em modo interativo
python3 udp_client.py "10 / 4"   # Consulta via UDP (também aceita modo interativo)
python3 tcp_client.py "10 / 0"   # Teste de erro (divisão por zero)
python3 client_inexistente.py    # Teste de consulta a serviço inexistente
python3 benchmark.py 100         # Benchmark com 100 requisições por cenário
```

> **Nota:** Caso o `name_server.py` seja reiniciado, reinicie também o `tcp_server.py` e o `udp_server.py` para que refaçam o registro no diretório em memória.

---

## Estrutura do Repositório

| Arquivo | Descrição |
| :--- | :--- |
| `common.py` | Constantes de rede (`5000`, `6000`, `6001`), funções auxiliares (`registrar`, `resolver`) e a lógica central de cálculo (`calcula`). |
| `name_server.py` | Servidor de nomes TCP (`127.0.0.1:5000`) com controle de concorrência (`threading.Lock` e uma *thread* por conexão). |
| `tcp_server.py` | Servidor da calculadora TCP (`127.0.0.1:6000`), atendendo cada cliente em uma *thread* dedicada. |
| `udp_server.py` | Servidor da calculadora UDP (`127.0.0.1:6001`), atendendo datagramas em laço contínuo (`recvfrom`/`sendto`). |
| `tcp_client.py` | Cliente TCP com suporte a linha de comando e modo interativo. |
| `udp_client.py` | Cliente UDP com suporte a linha de comando e modo interativo. |
| `client_inexistente.py` | Cliente de teste que consulta um serviço não cadastrado (`servico_fantasma`). |
| `benchmark.py` | Script comparativo de latência entre TCP (nova conexão e reutilizada) e UDP. |
| `Makefile` | Atalhos para inicializar servidores, rodar cenários de teste e encerrar processos. |

---

## Protocolo e Depuração (Wireshark)

- **Mensagens:** Codificadas em **UTF-8**. Conexões TCP utilizam `\n` como delimitador de linha; datagramas UDP transportam cada expressão/resposta diretamente no pacote.
- **Comandos:** `REGISTER <nome> <ip> <porta>`, `LOOKUP <nome>` e `<num1> <+ | - | * | /> <num2>`.
- **Filtro Wireshark (loopback):** `tcp port 5000 or tcp port 6000 or udp port 6001`
