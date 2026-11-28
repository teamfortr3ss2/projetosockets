PY ?= python3

.PHONY: servidores parar nomes tcp udp cliente_tcp cliente_udp inexistente benchmark

servidores:
	@$(PY) -u name_server.py > log_nomes.txt 2>&1 & echo $$! > .pid_nomes
	@sleep 1
	@$(PY) -u tcp_server.py > log_tcp.txt 2>&1 & echo $$! > .pid_tcp
	@$(PY) -u udp_server.py > log_udp.txt 2>&1 & echo $$! > .pid_udp
	@sleep 1
	@echo "Servidores no ar. Logs: log_nomes.txt, log_tcp.txt, log_udp.txt"

parar:
	@-kill `cat .pid_nomes .pid_tcp .pid_udp 2>/dev/null` 2>/dev/null; rm -f .pid_nomes .pid_tcp .pid_udp
	@echo "Servidores encerrados."

nomes:
	$(PY) name_server.py
tcp:
	$(PY) tcp_server.py
udp:
	$(PY) udp_server.py

cliente_tcp:
	$(PY) tcp_client.py $(EXPR)
cliente_udp:
	$(PY) udp_client.py $(EXPR)
inexistente:
	$(PY) client_inexistente.py
benchmark:
	$(PY) benchmark.py 100