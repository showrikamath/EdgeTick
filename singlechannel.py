import time
import spidev
#import board
#import busio
#import adafruit_sht31d
import math
import datetime


On_Sec = 1000


# Initialize SPI for MCP3208
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000

def read_adc(channel):
    adc = spi.xfer2([6 | (channel >> 2), (channel & 3) << 6, 0])
    data = ((adc[1] & 15) << 8) + adc[2]  # Adjusted for 12-bit resolution
    return data

current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
filename = f"{current_time}_sensor_test.csv"
file = open(filename, "w")
file.write("vadc\n")

def sensor_read():

    #vadc= read_adc(0)  # change adc channel here
    vadc_ch0 = read_adc(0)
    #vadc_ch1 = read_adc(1)
    #vadc_ch2 = read_adc(2)

    #timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    #data = f"{vadc}\n"
    #timestamp = datetime.datetime.now().strftime("%Y-%m-%d %H:%M:%S")
    data = f"{vadc_ch0}\n"
    #print(data.strip())
    file.write(data)
    file.flush()

try:
    while True:
        sensor_read()
        time.sleep(0.001)  # On_Sec is in milliseconds
except KeyboardInterrupt:
    pass
