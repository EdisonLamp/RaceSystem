from machine import Pin
from rp2 import PIO, StateMachine, asm_pio
import time

# --------------------------------
# Einstellungen
# --------------------------------

PINS = [12, 13, 14, 15]
PIO_FREQ = 150_000_000  # 150 MHz

# Vier Ergebnislisten
timestamps = [[], [], [], []]

# Dummy-Zeitfunktion (später durch RTC ersetzen)
def get_timestamp(offset_us):
    return time.ticks_add(start_time, offset_us)


# --------------------------------
# PIO-Programm
# --------------------------------

@asm_pio()
def edge_counter():

    wrap_target()

    # Auf LOW warten
    wait(0, pin, 0)

    # Zähler auf maximalen Wert setzen
    mov(x, invert(null))

    label("count")

    # Pin HIGH? Dann Ereignis erfassen
    jmp(pin, "hit")

    # Sonst Zähler weiterzählen
    jmp(x_dec, "count")

    label("hit")

    # Zählerstand speichern
    mov(isr, x)
    push()

    wrap()


# --------------------------------
# Vier State Machines starten
# --------------------------------

start_time = time.ticks_us()

sms = []

for i, pin in enumerate(PINS):

    sm = StateMachine(
        i,
        edge_counter,
        freq=PIO_FREQ,
        in_base=Pin(pin, Pin.IN, Pin.PULL_DOWN),
        jmp_pin=Pin(pin)
    )

    sm.active(1)
    sms.append(sm)


# --------------------------------
# Messwerte auslesen
# --------------------------------

print("Messung gestartet")

while True:

    for i, sm in enumerate(sms):

        if sm.rx_fifo():

            count = sm.get()

            # Ein Zählschritt entspricht ca. 1 µs
            elapsed_us = 0xFFFFFFFF - count

            # Timestamp erzeugen
            timestamp = get_timestamp(elapsed_us)

            timestamps[i].append(timestamp)
            print(timestamp)

    time.sleep_ms(1)