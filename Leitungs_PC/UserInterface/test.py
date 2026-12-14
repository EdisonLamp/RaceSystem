import uart_interface as uart
import time


uart.select_Com_Port("COM8")
time.sleep(1)
uart.to_send = "test"
uart.write()

while True:
    data = uart.get_buffer()
    if data:
        print(data)
    time.sleep(0.1)