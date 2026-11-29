from socket import *
import threading
from random import randint
from core.json_manipulation import *

dnsPort = 10000
rooms_lock = threading.Lock() #only one thread reads and changes rooms.json at a time

def connection(dnsSocket, msg, returnAddr):
    print(f"Connected to: {returnAddr[0]}:{returnAddr[1]}")
    msg = msg.decode()
    room_name, option = msg.split(" ; ")

    return_msg = ""

    with rooms_lock:
        rooms = read_data("rooms.json")
        used_ports = []

        for room in rooms:
            used_ports.append(int(rooms[room][1]))

        if option == "1":
            if room_name not in rooms:
                port = randint(10002, 65535)
                while port in used_ports:
                    port = randint(10002, 65535)
                add_data({room_name : ["localhost", str(port)]}, "rooms.json")
                return_msg = f"localhost:{port}"
            else:
                return_msg = "This room already exists!:0"

        elif option == "2":
            if room_name not in rooms:
                return_msg = "This room doesn't exists!:0"
            else:
                return_msg = f"{rooms[room_name][0]}:{rooms[room_name][1]}"

        elif option == "3":
            available_rooms = ""

            for r in rooms:
                available_rooms += f"{r} : "

            return_msg = available_rooms[:(len(available_rooms) - 3)]

        elif option == "4":
            if room_name not in rooms:
                return_msg = "This room doesn't exists!:0"
            else:
                remove_data(room_name, "rooms.json")
                return_msg = f"Room {room_name} deleted successfully!:0"

    print(f"Message sent => {return_msg}")
    dnsSocket.sendto(return_msg.encode(), returnAddr)

dnsSocket = socket(AF_INET, SOCK_DGRAM)
dnsSocket.bind(("", dnsPort))
print("Nameserver ready!")

#the socket stays open and each request is answered by its own thread
while True:
    msg, returnAddr = dnsSocket.recvfrom(2048)
    t = threading.Thread(target=connection, args=(dnsSocket, msg, returnAddr), daemon=True)
    t.start()
