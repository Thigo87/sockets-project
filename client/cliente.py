from socket import *
import threading
import time
from core.protocolo import n,recebe_linha,envia_linha
from core.tic_tac_toe import formatBoard

dns_ip="localhost"
dns_porta=10000

menu="Enter an option:\n[1] - Create a room\n[2] - Enter in a room\n[3] - View available rooms\n[4] - Delete a room\n[5] - Exit\nEnter an option: "

def mostra_tabuleiro(texto):
    board=[list(texto[0:3]),list(texto[3:6]),list(texto[6:9])]
    print(formatBoard(board))

def escuta_tcp(sock,estado):
    while not estado["fim"]:
        linha=recebe_linha(sock,estado)
        if linha=="":
            if not estado["fim"]:
                print("Conexao com o servidor perdida")
                estado["fim"]=True
            break

        campos=linha.split(" ; ")
        tipo=campos[0]

        if tipo=="TABULEIRO":
            estado["tabuleiro"]=campos[1]
            estado["vez"]=campos[2]
            print()
            mostra_tabuleiro(estado["tabuleiro"])
            if estado["vez"]==estado["simbolo"]:
                print("Sua vez!")
                estado["minha_vez"]=True
            elif estado["vez"]!="-":
                print(f"Vez do {estado['vez']}")
            estado["chegou_resposta"]=True

        elif tipo=="INVALIDA":
            print(f"Jogada invalida: {campos[2]}")
            estado["minha_vez"]=True
            estado["chegou_resposta"]=True

        elif tipo=="FIM":
            resultado=campos[1]
            if resultado=="EMPATE":
                print("Deu velha!")
            elif resultado=="DESISTENCIA":
                print("O outro jogador saiu. Voce venceu!")
            elif resultado=="SALA_FECHADA":
                print("A sala foi apagada")
            elif resultado==estado["simbolo"]:
                print("Voce venceu!")
            else:
                print("Voce perdeu!")
            if estado["digitando"]:
                print("(aperte enter pra voltar pro menu)")
            estado["fim"]=True

    sock.close()

def envia_jogadas(sock_udp,endereco,estado):
    while not estado["fim"]:
        #espera a t1 avisar que e a minha vez
        while not estado["minha_vez"] and not estado["fim"]:
            time.sleep(0.1)
        if estado["fim"]:
            break
        estado["minha_vez"]=False

        estado["digitando"]=True
        posicao=input("Digite a posicao (1-9): ")
        estado["digitando"]=False
        if estado["fim"]:
            break

        estado["seq"]+=1
        estado["chegou_resposta"]=False
        sock_udp.sendto(f"JOGADA ; {estado['id']} ; {estado['seq']} ; {posicao}".encode(),endereco)

        #o TABULEIRO ou o INVALIDA chegam pelo tcp
        while not estado["chegou_resposta"] and not estado["fim"]:
            time.sleep(0.1)

    sock_udp.close()

def tcp_client(ip,porta,sala):
    estado={"id":"","simbolo":"","tabuleiro":"123456789","vez":"","seq":0,
            "minha_vez":False,"chegou_resposta":False,"fim":False,"digitando":False,"buffer":""}

    #sala recem criada demora um pouco pro servidor abrir
    se=None
    for i in range(3):
        try:
            se=socket(AF_INET,SOCK_STREAM)
            se.connect((ip,porta))
            break
        except OSError:
            se.close()
            se=None
            time.sleep(0.5)
    if se is None:
        print("Nao foi possivel conectar na sala")
        return

    envia_linha(se,f"ENTRAR ; {sala}")
    campos=recebe_linha(se,estado).split(" ; ")
    if campos[0]=="BEMVINDO":
        estado["id"]=campos[1]
        estado["simbolo"]=campos[2]
        print(f"Voce e o {estado['simbolo']}. Esperando o outro jogador...")
    else:
        if len(campos)>1:
            print(campos[1])
        else:
            print("Erro ao entrar na sala")
        se.close()
        return

    sock_udp=socket(AF_INET,SOCK_DGRAM)
    t1=threading.Thread(target=escuta_tcp,args=(se,estado))
    t2=threading.Thread(target=envia_jogadas,args=(sock_udp,(ip,porta),estado))
    t1.start()
    t2.start()
    t1.join()
    t2.join()

def pergunta_dns(room_name,option):
    clientSocket=socket(AF_INET,SOCK_DGRAM)
    clientSocket.settimeout(2)
    try:
        clientSocket.sendto(f"{room_name} ; {option}".encode(),(dns_ip,dns_porta))
        response,serverAddress=clientSocket.recvfrom(n)
        return response.decode()
    except (timeout,ConnectionResetError):
        return None
    finally:
        clientSocket.close()

while True:
    option=input(menu)
    while option not in ("1","2","3","4","5"):
        print("Enter a valid option!")
        option=input(menu)

    if option=="5":
        print("Bye!")
        break

    room_name=""
    if option=="1":
        room_name=input("Enter the name of the room you want to create: ")
    elif option=="2":
        room_name=input("Enter the name of the room you want to join: ")
    elif option=="4":
        room_name=input("Enter the name of the room you want to delete: ")

    response=pergunta_dns(room_name,option)
    if response is None:
        print("The nameserver didn't answer\n")
        continue

    if option=="3":
        print("\n====AVAILABLE ROOMS====")
        for r in response.split(" : "):
            if r!="":
                print(f"- {r}")

    elif option=="4":
        print(response.split(":")[0])

    else:
        ipAddr=response.split(":")
        if ipAddr[1]=="0": #erro do dns
            print(ipAddr[0])
        elif option=="1":
            print(f"Room {room_name} created at {ipAddr[0]}:{ipAddr[1]}")
            if input("Enter the room now? [y/n] ")=="y":
                tcp_client(ipAddr[0],int(ipAddr[1]),room_name)
        else:
            tcp_client(ipAddr[0],int(ipAddr[1]),room_name)
    print("")
