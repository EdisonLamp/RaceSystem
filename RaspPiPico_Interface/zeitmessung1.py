import time
from machine import Pin, I2C
from rp2 import PIO, StateMachine, asm_pio
import sys
import select

# --------------------------------
# Einstellungen
# --------------------------------

i2c = I2C(0, sda=Pin(20), scl=Pin(21), freq=400000) # realrime module
PINS = [12, 13, 14, 15] #GPIOs
PIO_FREQ = 150_000_000  # 150 MHz

RACE_DURATION = 300

# Hilfs Funktionen

def vars(obj):
    return {
        attr: getattr(obj, attr)
        for attr in dir(obj)
        if not attr.startswith("__")
        and not callable(getattr(obj, attr))
    }


def extract_list(string):
    start = string.find("[")
    end = string.find("]", start)

    if start == -1 or end == -1:
        return None

    return [int(x.strip()) for x in string[start+1:end].split(",")]


def bcd_to_dec(value):
    return (value >> 4) * 10 + (value & 0x0F)


def dec_to_bcd(value):
    return ((value // 10) << 4) | (value % 10)


def get_time():
    data = i2c.readfrom_mem(0x68, 0x00, 7)

    second = bcd_to_dec(data[0] & 0x7F)
    minute = bcd_to_dec(data[1])
    hour = bcd_to_dec(data[2] & 0x3F)

    day = bcd_to_dec(data[4])
    month = bcd_to_dec(data[5] & 0x1F)
    year = 2000 + bcd_to_dec(data[6])

    return day, hour, minute, second


def set_time(year, month, day, weekday, hour, minute, second):

    data = bytes([
        dec_to_bcd(second),
        dec_to_bcd(minute),
        dec_to_bcd(hour),
        dec_to_bcd(weekday),
        dec_to_bcd(day),
        dec_to_bcd(month),
        dec_to_bcd(year - 2000)
    ])

    i2c.writeto_mem(0x68, 0x00, data)
    
    
def get_timestamp(offset_us):
    day, hour, minute, second = get_time()
    
    timestamp = time.ticks_add(start_time, offset_us)
    offset = time.ticks_diff(timestamp, start_time)

    millisecond = offset // 1000
    microsecond = offset % 1000

    return [day, hour, minute, second, millisecond, microsecond]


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


start_time = time.ticks_us()

# --------------------------------
# Haupt Classen
# --------------------------------

class Bahn():
    def __init__(self):
        self.id = 0
        self.player = ""
        self.time_stamps = []
        self.machine_id =  None


class Race():
    def __init__(self):
        self.duration = RACE_DURATION
        self.running = False
        self.stat_time = 0
        
        for i in range(4):
            machines[i].active(0)

        self.Bahnen = {}
        for i in range(1,5):
            bahn = Bahn()
            bahn.id = i
            bahn.machine_id = i - 1
            self.Bahnen[i] = bahn


    def start(self):
        self.running = True
        self.stat_time = time.ticks_us()
        for i in range(4):
            machines[i].active(1)
        print("<race_started>")
            
            
    def stop(self):
        self.running = False
        for i in range(4):
            machines[i].active(0)
        print("<race_stoped>")


    def send_Data(self):
        all_vars = str(vars(self)).split(", 'Bahnen")[0] + "}"

        for bahn in self.Bahnen.values():
            all_vars += str(vars(bahn))

        print(f"<rc_data>{all_vars}</rc_data>")


    def gen_check_sum(self, out_len=8):
        all_vars = ""
        for bahn in self.Bahnen.values():
            all_vars += str(vars(bahn))
        result = 0
        mask = (1 << out_len) - 1

        for byte in all_vars.encode("utf-8"):
            result = ((result * 31) ^ byte) & mask
        return result



def set_race_data(race,data):
    global RACE_DURATION
    #bereinigung
    data = data.replace("<set_race_data>","")
    data = data.replace("</set_race_data>","")
    data_list = data.split(",")
    print(data_list)
    for item in data_list:
        if "duration" in item:
            race.duration = int(item.split("=")[1])# set duration for curent race
            RACE_DURATION = int(item.split("=")[1])

# --------------------------------
# Haupt Ablauf
# --------------------------------

#init_state_machines
machines =  {}
for i in range(4):
    machines[i] = StateMachine(i, edge_counter, freq=PIO_FREQ, in_base=Pin(PINS[i], Pin.IN, Pin.PULL_DOWN), jmp_pin=Pin(PINS[i]))

#inint_main_race
main_race = Race()

#uart
poll = select.poll()
poll.register(sys.stdin, select.POLLIN)


while True:
    if main_race.running == True: # lesen der state machines zeitmessung
        for bahn in main_race.Bahnen.values():
            machine = machines[bahn.machine_id]
            if machine.rx_fifo():

                count = machine.get()

                # Tatsächliche Anzahl der Zählschritte
                ticks = 0xFFFFFFFF - count

                # Umrechnung in Mikrosekunden
                elapsed_us = ticks * 1_000_000 // PIO_FREQ

                # Timestamp erzeugen
                timestamp = get_timestamp(elapsed_us)

                bahn.time_stamps.append(timestamp)
                print(f"<tm_stmp>{bahn.id},{bahn.time_stamps}</tm_stmp><chck_sm>{main_race.gen_check_sum()}</chck_sm>")
        
        # ueberpruefen der laufzeit
        if time.ticks_us() - main_race.stat_time >= main_race.duration * 1000000:
            print(time.ticks_us() - main_race.stat_time)
            main_race.stop()
            main_race.send_Data()
    
    
    #<race_start> <race_stop> <init_race> <set_race_data>duration=300,</set_race_data> <get_race_data>
    if poll.poll(0):
        buffer = sys.stdin.readline() #lesen des uart buffers
        print("Empfangen:", buffer)
    
        tasks = buffer.split("><")
        for task in tasks:
            if "race_init" in task:
                main_race.__init__()
                print("<race_inited>")
            if "race_start" in task:
                main_race.start()
            if "set_race_data" in task:
                set_race_data(main_race,task)
                main_race.send_Data()
            if "race_stop" in task:
                main_race.stop()
            if "get_race_data" in task:
                main_race.send_Data()
            if "set_time_module_to" in task:
                set_time(*extract_list(task))
    