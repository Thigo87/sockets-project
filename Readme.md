# Projeto da disciplina Redes de Computadores
---

Jogo da velha em rede usando sockets UDP e TCP.

---
## Grupo:
- Thiago Clemente
- Igor Vasconcelos

---
## Como rodar

Na pasta do projeto, cada um em um terminal:

```
python -m server.dns
python -m server.servidor
python -m client.cliente
```

O cliente roda uma vez pra cada jogador.

## Como funciona

- O dns (UDP, porta 10000) cria, lista e apaga as salas, e guarda tudo no data/rooms.json
- O servidor le o rooms.json e abre uma porta pra cada sala, com TCP e UDP
- A entrada na sala, o tabuleiro e o fim do jogo vao por TCP
- As jogadas vao por UDP: JOGADA ; id ; seq ; posicao
