from machine import Pin, I2C
import time

i2c = I2C(0, sda=Pin(20), scl=Pin(21), freq=400000)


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

    return year, month, day, hour, minute, second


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

#set_time(2026, 10, 30, 5, 21, 11, 50)
print(get_time())
