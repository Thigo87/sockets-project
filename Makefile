PYTHON=python
TERMINAL=gnome-terminal

.PHONY: dns servidor cliente iniciar parar limpar

dns:
	$(PYTHON) -m server.dns

servidor:
	$(PYTHON) -m server.servidor

cliente:
	$(PYTHON) -m client.cliente

#abre uma janela pra cada: dns, servidor e dois jogadores
#a janela fica aberta depois que o programa termina, pra dar pra ler algum erro
iniciar:
	$(TERMINAL) --title=DNS --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m server.dns; exec bash"
	$(TERMINAL) --title=Servidor --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m server.servidor; exec bash"
	sleep 1
	$(TERMINAL) --title="Jogador 1" --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m client.cliente; exec bash"
	$(TERMINAL) --title="Jogador 2" --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m client.cliente; exec bash"

#encerra o dns, o servidor e os clientes (os colchetes evitam o pkill matar ele mesmo)
parar:
	-pkill -f "m [s]erver.dns"
	-pkill -f "m [s]erver.servidor"
	-pkill -f "m [c]lient.cliente"

limpar:
	find . -name __pycache__ -type d -exec rm -rf {} +
	printf "{}" > data/rooms.json
