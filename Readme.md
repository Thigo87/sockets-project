<div align="center">
<h3>UNIVERSIDADE FEDERAL DE PERNAMBUCO<br>
CENTRO DE INFORMÁTICA</h3>
 
<b>CIN154 – Redes de Computadores</b><br>
Projeto Cliente-Servidor (TCP/UDP)
 
<h1>Jogo da Velha em Rede<br>com Servidor de Nomes</h1>
 
<b>Grupo:</b> Igor Vasconcelos e Thiago Clemente<br>
<b>Professor:</b> Kelvin Lopes Dias
 
</div>

---
 
Jogo da velha para dois jogadores pela rede, feito em Python usando apenas as bibliotecas padrão `socket` e `threading`. O projeto combina **TCP** e **UDP** e conta com um **servidor de nomes** central, de modo que o cliente nunca precisa conhecer de antemão o endereço das salas.
 
## Sumário
 
1. [Visão geral](#1-visão-geral)
2. [Estrutura do projeto](#2-estrutura-do-projeto)
3. [Protocolo de mensagens](#3-protocolo-de-mensagens)
4. [Como executar e testar](#4-como-executar-e-testar)
5. [Prints do funcionamento](#5-prints-do-funcionamento)
6. [Decisões de projeto](#6-decisões-de-projeto)
7. [Implementação](#7-implementação)
8. [Autores](#8-autores)
---
 
## 1. Visão geral
 
O sistema tem três programas:
 
| Programa | Arquivos | Função |
|---|---|---|
| **Servidor de nomes** | `server/dns.py` | Serviço de diretório em UDP, porta fixa **10000**. Guarda a tabela `nome da sala → (IP, porta)` em `data/rooms.json` e atende quatro pedidos: criar, encontrar, listar e apagar sala. |
| **Servidor de jogo** | `server/servidor.py`, `server/sala.py` | Acompanha a tabela de salas e, para cada sala, abre na porta dela um socket TCP e um UDP. Cada sala aceita dois jogadores e controla a partida. |
| **Cliente** | `client/cliente.py` | Mostra um menu, consulta o servidor de nomes por UDP para criar ou encontrar uma sala e, com o IP e a porta recebidos, conecta-se direto à sala. |
 
Dentro da sala, os dois protocolos trabalham juntos:
 
- **TCP:** entrada na sala, tabuleiro e resultado.
- **UDP:** jogadas.
```
                      UDP 10000 (nome ; opção)
   ┌─────────┐ ───────────────────────────────▶ ┌──────────────────┐
   │ Cliente │ ◀─────────────────────────────── │ Servidor de nomes│
   └────┬────┘            ip:porta              └────────┬─────────┘
        │                                                │ grava
        │ TCP: ENTRAR, BEMVINDO, TABULEIRO, FIM          ▼
        │ UDP: JOGADA                           data/rooms.json
        ▼                                                ▲ lê (a cada 0,1 s)
   ┌──────────────────────────────────────────────────────┴───┐
   │ Servidor de jogo: uma sala por porta (TCP + UDP)         │
   └──────────────────────────────────────────────────────────┘
```
 
O arquivo `data/rooms.json` é o que liga o servidor de nomes ao servidor de jogo.
 
## 2. Estrutura do projeto
 
```
.
├── .gitignore
├── Makefile
├── Readme.md
├── core/
│   ├── protocolo.py          # envia_linha / recebe_linha (mensagens TCP)
│   ├── json_manipulation.py  # leitura e gravação de data/rooms.json
│   └── tic_tac_toe.py        # regras do jogo
├── server/
│   ├── dns.py                # servidor de nomes (UDP 10000)
│   ├── servidor.py           # servidor de jogo: acompanha as salas
│   └── sala.py               # uma sala de jogo
├── client/
│   └── cliente.py            # cliente com menu
├── data/
│   └── rooms.json            # tabela de salas
└── docs/                     # prints usados neste README
    ├── figura1.png
    ├── figura2.png
    └── figura3.png
```
 
## 3. Protocolo de mensagens
 
Todas as mensagens são texto, com os campos separados por ` ; `. No TCP, cada mensagem termina com quebra de linha (`\n`), para separar uma mensagem da outra dentro do fluxo de bytes.
 
| Mensagem | Protocolo | Sentido | Significado |
|---|---|---|---|
| `nome ; opção` | UDP 10000 | cliente → servidor de nomes | opção `1` criar, `2` encontrar, `3` listar, `4` apagar |
| `ip:porta` | UDP 10000 | servidor de nomes → cliente | endereço da sala (porta `0` = erro, com a mensagem antes dos dois pontos) |
| `ENTRAR ; sala` | TCP | cliente → sala | pede para entrar na sala |
| `BEMVINDO ; id ; símbolo` | TCP | sala → cliente | aceito como `X` ou `O`, com um id de 4 dígitos |
| `ERRO ; motivo` | TCP | sala → cliente | sala errada ou sala cheia |
| `TABULEIRO ; casas ; vez` | TCP | sala → os dois | estado do tabuleiro (9 caracteres) e de quem é a vez |
| `JOGADA ; id ; seq ; posição` | UDP | cliente → sala | jogada; `seq` é o número de sequência do jogador |
| `INVALIDA ; seq ; motivo` | TCP | sala → jogador | jogada recusada (fora da vez, posição ocupada...) |
| `FIM ; resultado` | TCP | sala → os dois | `X`, `O`, `EMPATE`, `DESISTENCIA` ou `SALA_FECHADA` |
 
## 4. Como executar e testar
 
**Requisitos:** Python 3 (testado com 3.13). Não há bibliotecas externas.
 
### Com o Makefile (recomendado)
 
Na pasta do projeto:
 
```bash
make iniciar <sistema>   # abre servidores e clientes
make parar <sistema>     # encerra servidores e clientes
make limpar <sistema>    # apaga __pycache__ e zera data/rooms.json
```
 
Troque `<sistema>` por `linux` ou `windows`. Exemplos:
 
```bash
make iniciar linux
make iniciar windows
```
 
O `make iniciar` abre uma janela para cada programa, na ordem certa: primeiro o servidor de nomes, depois o servidor de jogo e, um segundo depois, dois clientes (Jogador 1 e Jogador 2). As janelas continuam abertas quando o programa termina, para dar para ler algum erro.
 
> **Observações:**
> - No Linux, o `make iniciar` usa o `gnome-terminal`. Se você usa outro terminal, altere a variável `TERMINAL` no início do Makefile.
> - No Windows, o `make parar` encerra **todos** os processos `python.exe`, não só os do projeto.
 
### Manualmente
 
Em terminais separados, nesta ordem:
 
```bash
python -m server.dns
python -m server.servidor
python -m client.cliente   # um para cada jogador
```
 
### Roteiro de teste
 
1. No **Jogador 1**, escolha `1` (criar sala), digite um nome e responda `y` para entrar. Ele fica esperando o outro jogador.
2. No **Jogador 2**, escolha `3` para ver as salas e depois `2` (entrar) com o mesmo nome.
3. A partida começa sozinha; quem começa é sorteado. Na sua vez, digite uma posição de 1 a 9.
4. Para ver o tratamento de erro, escolha `2` com um nome de sala que não existe: aparece `This room doesn't exists!` e o menu volta.
5. No fim, a opção `4` apaga a sala e a opção `5` sai do cliente.
## 5. Prints do funcionamento
 
Para a captura, um script de demonstração subiu o servidor de nomes e o servidor de jogo e controlou dois clientes (`ALUNO-A` e `ALUNO-B`), que fizeram em sequência: listar salas, pedir uma sala inexistente, criar a sala `partida`, resolver o endereço dela, jogar uma partida completa e apagar a sala. A saída abaixo é o registro real do terminal; cada linha mostra qual processo escreveu.
 
**Figura 1** – servidores no ar, consulta, sala inexistente, criação e resolução da sala
 
![Figura 1](docs/figura1.png)
 
**Figura 2** – partida: jogadas chegando por UDP no servidor e tabuleiro atualizado nos dois clientes
 
![Figura 2](docs/figura2.png)
 
**Figura 3** – fim da partida (X venceu), remoção da sala e saída dos clientes
 
![Figura 3](docs/figura3.png)
 
## 6. Decisões de projeto
 
- **Servidor de nomes central.** Como cada sala ganha uma porta própria, o cliente não tem como saber antes onde a sala está. Um serviço de diretório numa porta fixa e conhecida (10000) resolve isso: o cliente só precisa conhecer esse endereço, e as salas podem ser criadas e apagadas a qualquer momento.
- **Separar TCP e UDP.** Cada protocolo é usado onde faz mais sentido. O que muda o estado do jogo e não pode se perder nem chegar fora de ordem (entrar na sala, tabuleiro, fim de jogo) vai por TCP. O que é curto, frequente e cabe numa pergunta e numa resposta (consultas ao servidor de nomes e jogadas) vai por UDP.
- **Compensar a falta de garantias do UDP.** No cliente, a consulta ao servidor de nomes tem timeout de 2 s; se não vier resposta, o cliente avisa e volta ao menu. Cada jogada leva um número de sequência, e o servidor ignora jogada com número repetido ou menor. A confirmação da jogada é o `TABULEIRO` ou o `INVALIDA` que chega pelo TCP.
- **Separar mensagens no TCP.** O TCP entrega um fluxo de bytes, então um `recv` pode trazer meia mensagem ou duas juntas. Por isso toda mensagem TCP termina em `\n`, e a função `recebe_linha` junta os pedaços num buffer até ter uma linha completa.
- **Threads.** O servidor de nomes atende cada pedido numa thread separada. Cada sala tem uma thread que aceita conexões, uma que escuta o UDP e uma por jogador; o cliente usa uma thread para receber pelo TCP e outra para ler o teclado e mandar as jogadas. Assim ninguém fica bloqueado esperando o outro. Um `Lock` por sala evita que duas threads escrevam ao mesmo tempo no mesmo socket.
## 7. Implementação
 
### `core/protocolo.py`
`envia_linha(sock, mensagem)` acrescenta `\n` e envia com `sendall`. `recebe_linha(sock, estado)` lê até 1024 bytes por vez, guarda num buffer e devolve uma linha completa; devolve texto vazio se a conexão caiu.
 
### `core/json_manipulation.py`
Lê e grava a tabela de salas em `data/rooms.json`: `add_data` acrescenta uma entrada, `read_data` lê tudo e `remove_data` apaga uma sala.
 
### `core/tic_tac_toe.py`
Regras do jogo: `playerMove` marca a posição se ela for um número livre; `win` verifica linhas, colunas e diagonais; `tie` detecta o empate; `start_piece` sorteia quem começa; `formatBoard` monta o tabuleiro em texto para o cliente. As funções `showBoard`, `game` e `main` são da versão local do jogo (um só terminal) e não são usadas na versão em rede.
 
### `server/dns.py` – servidor de nomes
Socket UDP na porta 10000. A função `connection()` recebe um pedido `nome ; opção`, lê o `rooms.json` e responde:
 
- **Opção 1 (criar):** sorteia uma porta livre entre 10002 e 65535, grava a sala e responde `localhost:porta`; se a sala já existe, responde um erro.
- **Opção 2 (encontrar):** responde o `ip:porta` da sala ou `This room doesn't exists!:0`.
- **Opção 3 (listar):** responde os nomes das salas separados por ` : `.
- **Opção 4 (apagar):** remove a sala do arquivo e confirma.
Os erros vêm com porta 0 (`texto:0`), que o cliente reconhece. O socket fica aberto o tempo todo: o laço principal só recebe os pedidos, e cada um é atendido por uma thread própria. Um `Lock` garante que só uma thread por vez lê e altera o `rooms.json`, para duas criações ao mesmo tempo não pegarem a mesma porta nem criarem a mesma sala duas vezes.
 
### `server/servidor.py` – servidor de jogo
A thread `update_rooms` lê o `rooms.json` a cada 0,1 s. Para cada sala nova chama `abre_sala`; para cada sala que sumiu do arquivo (apagada no servidor de nomes) chama `fecha_sala`.
 
### `server/sala.py` – uma sala de jogo
- **`abre_sala`:** abre na porta da sala um socket TCP (`listen`) e um UDP e inicia as threads `aceita_jogadores` e `escuta_udp`.
- **`aceita_jogadores`:** para cada conexão, exige `ENTRAR ; sala` com o nome certo, recusa se já houver dois jogadores, dá o símbolo (X ou O) e um id de 4 dígitos, responde `BEMVINDO` e, com dois jogadores, chama `comeca_jogo`.
- **`escuta_jogador`:** uma thread por jogador que só fica no `recv`; se o jogador cai no meio da partida, o outro recebe `FIM ; DESISTENCIA`.
- **`escuta_udp` e `processa_jogada`:** recebem `JOGADA ; id ; seq ; posição` e conferem o id, o número de sequência, a vez e a posição. Jogada válida gera `TABULEIRO` para os dois; inválida gera `INVALIDA` só para quem jogou; vitória ou empate geram `FIM`.
- **`comeca_jogo`, `termina_jogo` e `fecha_sala`:** sorteiam quem começa, encerram as conexões e deixam a sala pronta para outra partida, ou fecham tudo com `FIM ; SALA_FECHADA` quando a sala é apagada.
### `client/cliente.py` – cliente
- **Menu:** criar, entrar, listar, apagar ou sair; as opções 1 a 4 chamam `pergunta_dns`.
- **`pergunta_dns`:** cria um socket UDP, envia `nome ; opção` para `localhost:10000` e espera até 2 s; sem resposta, devolve `None` e o cliente avisa.
- **`tcp_client`:** tenta conectar até 3 vezes (a sala recém-criada leva um instante para abrir), envia `ENTRAR`, espera `BEMVINDO` e inicia duas threads.
- **`escuta_tcp`:** trata `TABULEIRO`, `INVALIDA` e `FIM`, mostra o tabuleiro e libera a vez do jogador.
- **`envia_jogadas`:** na vez do jogador, lê a posição do teclado e envia `JOGADA ; id ; seq ; posição` por UDP para o mesmo IP e porta da sala.
## 8. Autores
 
Projeto desenvolvido para a disciplina **CIN154 – Redes de Computadores**, do Centro de Informática da UFPE, sob orientação do professor **Kelvin Lopes Dias**.
 
| Integrante | Parte principal |
|---|---|
| Igor Vasconcelos | Parte TCP (entrada na sala, tabuleiro e resultado) |
| Thiago Clemente | Parte UDP (jogadas e tabuleiro) e servidor de nomes |
 
A integração das duas partes numa única versão e o Makefile foram feitos em conjunto ao final do projeto.
 