import serial
import time
from serial.tools import list_ports

ser_con = None
to_send = ""


def get_available_ports() -> list[str]:
    return [port.device for port in list_ports.comports()]


# Main functions

# COM-Port anpassen
def select_Com_Port(port_name: str | None = None) -> bool:
    global ser_con
    if not port_name:
        return False

    if ser_con is not None:
        ser_con.close()
        ser_con = None

    try:
        ser_con = serial.Serial(port_name, 115200, timeout=0.05)
        return True
    except (serial.SerialException, OSError):
        ser_con = None
        return False


def write():
    global ser_con, to_send
    try:
        if to_send != "":
            message = to_send.rstrip("\r\n") + "\n"
            ser_con.write(message.encode("utf-8"))
            print(to_send)
            to_send = ""
    except Exception as e:
        print(" --- Error: Keine Com Verbindung --- ")
        print(e)


def get_buffer():
    global ser_con
    try:
        if ser_con is None or ser_con.in_waiting == 0:
            return ""
        return ser_con.readline().decode().strip()
    except Exception as e:
        print(" --- Error: Keine Com Verbindung --- ")
        print(e)
    






