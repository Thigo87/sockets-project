PYTHON=python
TERMINAL=gnome-terminal

# detecta o sistema pelo argumento: make iniciar linux | make iniciar windows
SO=
ifneq ($(filter windows,$(MAKECMDGOALS)),)
SO=windows
SHELL=cmd.exe
endif
ifneq ($(filter linux,$(MAKECMDGOALS)),)
SO=linux
endif

.PHONY: dns servidor cliente iniciar parar limpar linux windows

# linux e windows só servem como argumento, não fazem nada sozinhos
linux windows: ;

dns:
	$(PYTHON) -m server.dns

servidor:
	$(PYTHON) -m server.servidor

cliente:
	$(PYTHON) -m client.cliente

ifeq ($(SO),linux)

# abre uma janela pra cada: dns, servidor e dois jogadores
# a janela fica aberta depois que o programa termina, pra dar pra ler algum erro
iniciar:
	$(TERMINAL) --title=DNS --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m server.dns; exec bash"
	$(TERMINAL) --title=Servidor --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m server.servidor; exec bash"
	sleep 1
	$(TERMINAL) --title="Jogador 1" --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m client.cliente; exec bash"
	$(TERMINAL) --title="Jogador 2" --working-directory=$(CURDIR) -- bash -c "$(PYTHON) -m client.cliente; exec bash"

# os colchetes evitam o pkill matar ele mesmo
parar:
	-pkill -f "m [s]erver.dns"
	-pkill -f "m [s]erver.servidor"
	-pkill -f "m [c]lient.cliente"

limpar:
	find . -name __pycache__ -type d -exec rm -rf {} +
	printf "{}" > data/rooms.json

endif

ifeq ($(SO),windows)

# o start abre cada programa numa janela nova e devolve o controle ao make
# o /k mantém a janela aberta depois que o programa termina
# sem aspas de propósito: o make do Windows remove as aspas e o start se confunde
iniciar:
	cmd /c start cmd /k $(PYTHON) -m server.dns
	cmd /c start cmd /k $(PYTHON) -m server.servidor
	ping -n 2 127.0.0.1 > nul
	cmd /c start cmd /k $(PYTHON) -m client.cliente
	cmd /c start cmd /k $(PYTHON) -m client.cliente

# cuidado: mata qualquer python rodando, não só os do projeto
parar:
	-taskkill /F /IM python.exe

limpar:
	-for /d /r . %d in (__pycache__) do @if exist "%d" rd /s /q "%d"
	echo {}> data\rooms.json

endif

ifeq ($(SO),)

iniciar parar limpar:
	@echo Informe o sistema: make $@ linux ou make $@ windows

endif