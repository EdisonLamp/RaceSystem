import time

def send_Race_Data(race):
    all_vars = str(vars(race)).split(", 'Bahnen")[0] + "}"

    for bahn in race.Bahnen.values():
        all_vars += str(vars(bahn))

    print(f"<rc_data>{all_vars}</rc_data>")


def save_timeStamp(bahn,race):
    # get current time from time_mudle
    current_stamp = time.strftime("%d,%m,%Y,%H,%M,%S")
    bahn.time_stamps.append(current_stamp) # updtae the bahn class
    print(f"<tm_stmp>{bahn.id},{bahn.time_stamps}</tm_stmp><chck_sm>{gen_check_sum(race)}</chck_sm>") # comunicate stamp to pc


def gen_check_sum(race, out_len=8):
    all_vars = ""
    for bahn in race.Bahnen.values():
        all_vars += str(vars(bahn))
    result = 0
    mask = (1 << out_len) - 1

    for byte in all_vars.encode("utf-8"):
        result = ((result * 31) ^ byte) & mask
    return result


class Bahn():
    def __init__(self):
        self.id = 0
        self.player = ""
        self.time_stamps = []


class Race():
    def __init__(self):
        self.duration = 300
        self.running = False

        self.Bahnen = {}
        for i in range(1,5):
            bahn = Bahn()
            bahn.id = i
            self.Bahnen[i] = bahn



while True:
    #lesen des uart buffers
    #<race_start> <init_race> <set_race_data>duration=300</set_race_data>
    buffer = "<init_race>"

    if buffer != "":
        tasks = buffer.split("><")
        for task in tasks:
            if "init_race" in task:
                pass
            if "race_start" in task:
                pass
            if "set_race_data" in task:
                pass

    

main_race = Race()
print(gen_check_sum(main_race))
save_timeStamp(main_race.Bahnen[1],main_race)
print(gen_check_sum(main_race))
send_Race_Data(main_race)