n=1024

def recebe_linha(sock,estado):
    #junta os pedaços do recv ate ter uma mensagem inteira (termina com \n)
    while "\n" not in estado["buffer"]:
        try:
            dado=sock.recv(n)
        except OSError:
            return ""
        if not dado:
            return ""
        estado["buffer"]+=dado.decode()
    linha,_,estado["buffer"]=estado["buffer"].partition("\n")
    return linha

def envia_linha(sock,mensagem):
    sock.sendall(f"{mensagem}\n".encode())
