import time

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


main_race = Race()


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


def init_race(race):
    pass
def race_start(race):
    pass
def set_race_data(race):
    pass
def race_stop(race):
    pass

while True:
    #lesen des uart buffers
    #<race_start> <race_stop> <init_race> <set_race_data>duration=300</set_race_data>
    buffer = "<init_race>"

    if buffer != "":
        tasks = buffer.split("><")
        for task in tasks:
            if "init_race" in task:
                init_race(main_race)
            if "race_start" in task:
                race_start(main_race)
            if "set_race_data" in task:
                set_race_data(main_race)
            if "race_stop" in task:
                race_stop(main_race)

    


print(gen_check_sum(main_race))
save_timeStamp(main_race.Bahnen[1],main_race)
print(gen_check_sum(main_race))
send_Race_Data(main_race)