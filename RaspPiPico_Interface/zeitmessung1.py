import time

class Bahn():
    def __init__(self):
        self.id = 0
        self.player = ""
        self.time_stamps = []

    def save_timeStamp(self, race):
        # get current time from time_mudle
        current_stamp = time.strftime("%d,%m,%Y,%H,%M,%S")
        self.time_stamps.append(current_stamp) # updtae the bahn class
        print(f"<tm_stmp>{self.id},{self.time_stamps}</tm_stmp><chck_sm>{race.gen_check_sum()}</chck_sm>")


class Race():
    def __init__(self):
        self.duration = 300
        self.running = False

        self.Bahnen = {}
        for i in range(1,5):
            bahn = Bahn()
            bahn.id = i
            self.Bahnen[i] = bahn


    def start(self):
        self.running = True
        for bahn in self.Bahnen.values():
            bahn.save_timeStamp(self)


    def stop(self):
        self.running = False
        for bahn in self.Bahnen.values():
            bahn.save_timeStamp(self)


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


main_race = Race()


while False:
    #lesen des uart buffers
    #<race_start> <race_stop> <init_race> <set_race_data>duration=300</set_race_data> <get_race_data>
    buffer = "<init_race>"

    if buffer != "":
        tasks = buffer.split("><")
        for task in tasks:
            if "init_race" in task:
                main_race.__init__()
            if "race_start" in task:
                main_race.start()
            if "set_race_data" in task:
                set_race_data(main_race)
            if "race_stop" in task:
                race_stop(main_race)
            if "get_race_data" in task:
                main_race.send_Data()


main_race.__init__()
main_race.start()
main_race.send_Data()


# print(gen_check_sum(main_race))
# save_timeStamp(main_race.Bahnen[1],main_race)
# print(gen_check_sum(main_race))
# send_Race_Data(main_race)