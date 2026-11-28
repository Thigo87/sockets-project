PYTHON=python

.PHONY: dns servidor cliente limpar

dns:
	$(PYTHON) -m server.dns

servidor:
	$(PYTHON) -m server.servidor

cliente:
	$(PYTHON) -m client.cliente

limpar:
	find . -name __pycache__ -type d -exec rm -rf {} +
	printf "{}" > data/rooms.json
