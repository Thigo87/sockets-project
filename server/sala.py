from socket import *
import threading
from random import randint
from core.protocolo import n,recebe_linha,envia_linha
from core.tic_tac_toe import playerMove,win,tie,start_piece

#cada sala e um dict com o estado do jogo e os dois sockets (tcp e udp na mesma porta)
#sala["jogadores"][id]={"simbolo":"X","socket":conn,"seq":0,"buffer":""}

def tabuleiro_vazio():
    return [["1","2","3"],["4","5","6"],["7","8","9"]]

def tabuleiro_texto(board):
    texto=""
    for linha in board:
        for casa in linha:
            texto+=casa
    return texto

def novo_id(sala):
    id_jogador=str(randint(1000,9999))
    while id_jogador in sala["jogadores"]:
        id_jogador=str(randint(1000,9999))
    return id_jogador

def enviar_um(sala,jogador,mensagem):
    #manda uma mensagem tcp para um jogador so (ex: INVALIDA)
    with sala["trava"]:
        try:
            envia_linha(jogador["socket"],mensagem)
        except OSError:
            pass

def enviar_todos(sala,mensagem):
    #manda a mesma mensagem tcp para todos os jogadores da sala (ex: TABULEIRO, FIM)
    for jogador in list(sala["jogadores"].values()):
        enviar_um(sala,jogador,mensagem)

def mensagem_tabuleiro(sala):
    return f"TABULEIRO ; {tabuleiro_texto(sala['tabuleiro'])} ; {sala['vez']}"

def recusa(conn,motivo):
    try:
        envia_linha(conn,f"ERRO ; {motivo}")
    except OSError:
        pass
    conn.close()

def comeca_jogo(sala):
    if start_piece()==0:
        sala["vez"]="O"
    else:
        sala["vez"]="X"
    sala["em_jogo"]=True
    print(f"Sala {sala['nome']} cheia, comecando o jogo. {sala['vez']} comeca")
    enviar_todos(sala,mensagem_tabuleiro(sala))

def termina_jogo(sala):
    #fecha as conexoes e deixa a sala pronta pra outra partida
    sala["em_jogo"]=False
    jogadores=list(sala["jogadores"].values())
    sala["jogadores"]={}
    sala["tabuleiro"]=tabuleiro_vazio()
    sala["vez"]=""
    for jogador in jogadores:
        try:
            jogador["socket"].shutdown(SHUT_RDWR)
        except OSError:
            pass
        jogador["socket"].close()

def escuta_jogador(sala,id_jogador,jogador):
    #o jogador nao manda nada pelo tcp depois do ENTRAR,
    #essa thread so fica no recv pra saber quando ele cai
    while recebe_linha(jogador["socket"],jogador)!="":
        pass

    if sala["jogadores"].get(id_jogador) is not jogador:
        return #o jogo ja tinha acabado

    print(f"{id_jogador} saiu da sala {sala['nome']}")
    if sala["em_jogo"]:
        for outro_id,outro in sala["jogadores"].items():
            if outro_id!=id_jogador:
                enviar_um(sala,outro,"FIM ; DESISTENCIA")
        termina_jogo(sala)
    else:
        del sala["jogadores"][id_jogador]
        jogador["socket"].close()

def aceita_jogadores(sala):
    while sala["aberta"]:
        try:
            conn,endereco=sala["sock_tcp"].accept()
        except OSError:
            break
        print(f"Conexao de {endereco[0]}:{endereco[1]}")

        jogador={"simbolo":"","socket":conn,"seq":0,"buffer":""}
        campos=recebe_linha(conn,jogador).split(" ; ")

        if campos[0]!="ENTRAR" or len(campos)<2 or campos[1]!=sala["nome"]:
            recusa(conn,"sala errada")
            continue

        if len(sala["jogadores"])>=2:
            recusa(conn,"sala cheia")
            continue

        jogador["simbolo"]="X"
        for outro in sala["jogadores"].values():
            if outro["simbolo"]=="X":
                jogador["simbolo"]="O"

        id_jogador=novo_id(sala)
        sala["jogadores"][id_jogador]=jogador
        enviar_um(sala,jogador,f"BEMVINDO ; {id_jogador} ; {jogador['simbolo']}")
        print(f"{id_jogador} entrou na {sala['nome']} como {jogador['simbolo']}")

        t=threading.Thread(target=escuta_jogador,args=(sala,id_jogador,jogador),daemon=True)
        t.start()

        if len(sala["jogadores"])==2:
            comeca_jogo(sala)

def processa_jogada(sala,id_jogador,seq,posicao):
    jogador=sala["jogadores"].get(id_jogador)
    if jogador is None:
        return #id que nao e dessa sala

    if not seq.isdigit() or int(seq)<=jogador["seq"]:
        return #jogada repetida
    jogador["seq"]=int(seq)

    if not sala["em_jogo"]:
        enviar_um(sala,jogador,f"INVALIDA ; {seq} ; o jogo ainda nao comecou")
        return
    if jogador["simbolo"]!=sala["vez"]:
        enviar_um(sala,jogador,f"INVALIDA ; {seq} ; nao e sua vez")
        return
    if not playerMove(sala["tabuleiro"],posicao,jogador["simbolo"]):
        enviar_um(sala,jogador,f"INVALIDA ; {seq} ; posicao invalida ou ocupada")
        return

    vencedor=win(sala["tabuleiro"])
    if vencedor[1]:
        sala["vez"]="-"
        enviar_todos(sala,mensagem_tabuleiro(sala))
        enviar_todos(sala,f"FIM ; {vencedor[0]}")
        print(f"{vencedor[0]} venceu na sala {sala['nome']}")
        termina_jogo(sala)
        return

    if tie(sala["tabuleiro"]):
        sala["vez"]="-"
        enviar_todos(sala,mensagem_tabuleiro(sala))
        enviar_todos(sala,"FIM ; EMPATE")
        print(f"Deu velha na sala {sala['nome']}")
        termina_jogo(sala)
        return

    if sala["vez"]=="X":
        sala["vez"]="O"
    else:
        sala["vez"]="X"
    enviar_todos(sala,mensagem_tabuleiro(sala))

def escuta_udp(sala):
    while sala["aberta"]:
        try:
            dado,endereco=sala["sock_udp"].recvfrom(n)
        except OSError:
            break
        if not dado:
            continue

        msg=dado.decode().strip()
        print(f"UDP de {endereco[0]}:{endereco[1]} => {msg}")
        campos=msg.split(" ; ")
        if campos[0]=="JOGADA" and len(campos)==4:
            processa_jogada(sala,campos[1],campos[2],campos[3])

def abre_sala(nome,porta):
    sala={"nome":nome,"porta":porta,"tabuleiro":tabuleiro_vazio(),"vez":"","jogadores":{},
          "em_jogo":False,"aberta":True,"trava":threading.Lock()}

    sala["sock_tcp"]=socket(AF_INET,SOCK_STREAM)
    sala["sock_tcp"].setsockopt(SOL_SOCKET,SO_REUSEADDR,1)
    sala["sock_tcp"].bind(("",porta))
    sala["sock_tcp"].listen(2)

    sala["sock_udp"]=socket(AF_INET,SOCK_DGRAM)
    sala["sock_udp"].bind(("",porta))

    t_tcp=threading.Thread(target=aceita_jogadores,args=(sala,),daemon=True)
    t_udp=threading.Thread(target=escuta_udp,args=(sala,),daemon=True)
    t_tcp.start()
    t_udp.start()
    print(f"Sala {nome} esperando jogadores na porta {porta}")
    return sala

def fecha_sala(sala):
    #a sala foi apagada no dns
    sala["aberta"]=False
    enviar_todos(sala,"FIM ; SALA_FECHADA")
    termina_jogo(sala)
    for s in (sala["sock_tcp"],sala["sock_udp"]):
        try:
            s.shutdown(SHUT_RDWR)
        except OSError:
            pass
        s.close()
    print(f"Sala {sala['nome']} fechada")
