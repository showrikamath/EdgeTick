# Single LED Current Sensor: ADC Capture

## Purpose

This README explains the current single-channel Raspberry Pi program used while testing one LED monitoring input. It follows the reading from the EdgeTick box to a row in a CSV file and explains how to access the Pi and run the program.

The program currently records **raw MCP3208 ADC counts from channel 0**. It does not yet convert those counts to volts, remove the signal bias, calculate RMS, or calculate amperes.

## System operation: from EdgeTick to a saved reading

Think of EdgeTick as a small computer installed beside the monitored equipment. It contains a Raspberry Pi and the interface electronics used by the monitoring setup. For this one-LED experiment, the current sensor signal is conditioned for the ADC, and one MCP3208 input channel is used. The code below reads channel 0.

The Raspberry Pi must be powered on and connected to the same **local network** as the computer used to access it. The local network may be Wi-Fi, Ethernet, or a combination of the two. Internet access is not necessarily required when both devices are on the same local network.

To use the Pi’s desktop remotely, open RealVNC Viewer on the other computer and enter the Raspberry Pi’s IP address. The Pi must be reachable on the network, and VNC Server must already be enabled and configured on the Pi. After connecting, the remote desktop lets the operator open a terminal or editor and run the program on the Pi. The code runs on the Pi; VNC provides the remote screen and controls.

The current sensor measures the AC current indirectly and provides a signal to the signal-conditioning circuit. That circuit presents a voltage signal to the MCP3208. The ADC samples that voltage and represents it as a 12-bit number, from 0 to 4095. The Raspberry Pi requests the reading over SPI. The Python program writes each returned number to a CSV file.

The program does not control the LED or change its 230 V supply. The clamp sensor is intended to measure current without cutting the conductor. Keep the sensor and signal-conditioning wiring within the approved hardware setup; do not handle exposed mains wiring while the system is energized.

## Hardware and software used

### Hardware in this one-channel path

- **EdgeTick**: the monitoring box containing the Raspberry Pi and interface electronics.
- **Current sensor**: the split-core AC clamp sensor used for the LED conductor.
- **Signal-conditioning circuit**: prepares the sensor signal for the ADC input. The exact circuit details depend on the EdgeTick hardware.
- **MCP3208**: an 8-channel, 12-bit ADC. This test uses channel 0 only.
- **SPI connection**: carries the channel request from the Raspberry Pi and the ADC result back to it.
- **Network connection**: lets another computer reach the Pi for remote desktop access.

### Software and tools

- **Python 3**: programming language used for the capture script.
- `spidev`: Python library used to communicate with the MCP3208 through SPI.
- `time`: provides the pause between loop iterations.
- `datetime`: creates a timestamped CSV filename when the program starts.
- **CSV file**: plain-text output that can be opened in a spreadsheet or plotted with analysis software.
- **RealVNC Viewer**: remote desktop client used to view and operate the Raspberry Pi desktop over the local network.
- **Terminal or Python editor on the Pi**: used to start and stop the script.

`math` is imported in the supplied script but is not used. The commented-out `board`, `busio`, and `adafruit_sht31d` imports are inactive and have no effect.

## Flowchart



The flowchart uses standard symbols: rounded terminators for start and stop, rectangles for processing, a parallelogram for file output, and a diamond for the stop decision.


![Simulator screenshot](images/flowchart.png)






## Mermaid Diagram

The diagram shows the system path and the repeated software actions.


![Simulator screenshot](images/mermaid.png)




## What the Python program does

### 1. Imports libraries

```python
import time
import spidev
#import board
#import busio
#import adafruit_sht31d
import math
import datetime
```

`time`, `spidev`, and `datetime` are used. `math` is currently unused. Lines beginning with `#` are comments, so those imports do not run.

### 2. Sets up SPI communication

```python
spi = spidev.SpiDev()
spi.open(0, 0)
spi.max_speed_hz = 1350000
```

The Pi opens SPI bus 0 and chip-select 0 (usually CE0) and sets the SPI clock to 1.35 MHz. This is the speed of the SPI communication clock, **not** the number of ADC samples taken each second.

### 3. Requests and extracts one ADC reading

```python
def read_adc(channel):
    adc = spi.xfer2([6 | (channel >> 2), (channel & 3) << 6, 0])
    data = ((adc[1] & 15) << 8) + adc[2]
    return data
```

The function builds the three-byte MCP3208 command for the requested channel. `spi.xfer2()` sends that command and receives three bytes at the same time. The bit operations in the next line select the 12 result bits from the received bytes and combine them into one integer. The returned value is a raw ADC count in the range 0–4095. The function is intended for MCP3208 channels 0–7; this program calls it with channel 0.

### 4. Names and opens the output file

```python
current_time = datetime.datetime.now().strftime("%Y-%m-%d_%H-%M-%S")
filename = f"{current_time}_sensor_test.csv"
file = open(filename, "w")
file.write("vadc\n")
```

The filename includes the program start time, for example `2026-12-22_14-30-00_sensor_test.csv`. Opening with `"w"` creates a new file or replaces a file with the same name. The first line is the column header `vadc`.

### 5. Reads channel 0 and writes one row

```python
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
```

Only `read_adc(0)` is active. The channel 1 and 2 examples and the timestamp examples are commented out. Each call writes one number and a newline, so the CSV has one raw count per row and no per-row timestamp. `flush()` pushes Python’s buffered file data onward after every row; it can add overhead to the loop.

### 6. Repeats until interrupted

```python
try:
    while True:
        sensor_read()
        time.sleep(0.001)  # On_Sec is in milliseconds
except KeyboardInterrupt:
    pass
```

The program repeatedly reads and saves a sample, then requests a 0.001 second (1 millisecond) pause. The pause alone corresponds to a theoretical upper limit of 1,000 iterations per second. Actual rate is lower because ADC communication, Python execution, file writing, and operating-system scheduling also take time. In the earlier run, about 58,000 rows in roughly 60 seconds corresponded to about 967 samples per second on average.

`On_Sec = 1000` appears earlier in the supplied script but is not used. Pressing Ctrl+C raises `KeyboardInterrupt`, which this code catches to stop the loop. The supplied code does not explicitly close the file or SPI connection in a `finally` block.

## Full supplied code

Save the following as `single_led_adc.py` on the Raspberry Pi. This is the supplied code with spacing and line breaks normalized for Python; its behavior is otherwise the same.

## How to run it

### Before starting

1. Confirm the Raspberry Pi in EdgeTick is powered on and connected to the local network.
2. Confirm the Pi has SPI enabled and the `spidev` Python package available. The MCP3208 must be connected to the SPI bus and chip-select selected by `spi.open(0, 0)`.
3. Confirm the current sensor and signal-conditioning hardware are connected to the intended ADC input using the approved system wiring.
4. On the operator computer, open RealVNC Viewer and connect to the Pi using its IP address. VNC Server must be enabled on the Pi, and network access must allow the connection.

### Start capture

Open a terminal on the Pi desktop and go to the folder containing the script. Run:

```bash
python3 single_led_adc.py
```

The program creates the CSV file in its current working directory. Leave it running for the desired capture duration.

### Stop capture and find the file

Press **Ctrl+C** in the terminal to stop. The CSV filename contains the start time and ends in `_sensor_test.csv`. Open or copy that file for review. It contains a `vadc` header followed by raw ADC counts.

## Reading the output correctly

Example:

```csv
vadc
1957
1629
1410
```

These are ADC counts. The script does not turn `1957` into 1.784 A or any other current value. It does not apply the sensor’s 5 A per 1 V ratio, convert the code to voltage, subtract a 2 V bias, or calculate an RMS value. Those calculations belong to later processing and require the correct ADC reference voltage, measured bias level, and a group of samples.

The output is useful for checking whether values are being captured and for later plotting or analysis. Because rows have no timestamps, the exact time spacing of each individual sample is not recorded in the CSV.

## Current scope and next code stages

This single-channel capture stage is limited to:

- Reading MCP3208 channel 0 over SPI.
- Recording the raw 12-bit ADC count in a CSV file.
- Repeating until Ctrl+C is pressed.

Later stages may add per-sample timestamps, voltage conversion, bias removal, RMS calculation, current conversion, diagnostics, and data transfer to a dashboard. They are not present in the supplied code.
