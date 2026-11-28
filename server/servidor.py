import threading
from time import sleep, localtime
from core.json_manipulation import *
from server.sala import abre_sala, fecha_sala

rooms = {}
active_ports = {}

def get_timestamp():
    t = localtime()
    return f"[{t.tm_hour}:{t.tm_min}:{t.tm_sec} - {t.tm_mday}/{t.tm_mon}/{t.tm_year}]"

def update_rooms(file):
    global rooms
    while True:
        try:
            current_rooms = read_data(file)
            if isinstance(current_rooms, dict):
                rooms = current_rooms
                current_ports = []

                for room_name, info in rooms.items():
                    port = int(info[1])
                    current_ports.append(port)
                    if port not in active_ports:
                        try:
                            active_ports[port] = abre_sala(room_name, port)

                        except OSError as e:
                            print(f"It was not possible to open port {port} ({room_name}): {e}")
                            active_ports[port] = None

                #closing the rooms that were deleted on the dns
                for port in list(active_ports):
                    if port not in current_ports:
                        room = active_ports.pop(port)
                        if room:
                            fecha_sala(room)

        except Exception as e:
            print(f"{get_timestamp()} An error occurred while reading JSON: {e}")

        sleep(0.1)

print(f"{get_timestamp()} Game server ready!")
t2 = threading.Thread(target=update_rooms, args=("rooms.json",), daemon=True)
t2.start()

while True:
    sleep(1)
