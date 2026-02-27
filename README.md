# Wemos Temp Monitor

A MicroPython web server running on a Wemos D1 Mini that reads a MAX31855 thermocouple amplifier and serves live temperature data over WiFi.

## Hardware

| Component | Details |
|---|---|
| Microcontroller | Wemos D1 Mini (ESP8266) |
| Thermocouple amplifier | MAX31855 |
| Thermocouple | K-type |

### Wiring (SPI)

| MAX31855 Pin | Wemos Pin |
|---|---|
| SCK | D5 (GPIO14) |
| MISO (DO) | D6 (GPIO12) |
| CS | D0 (GPIO16) |
| VCC | 3.3V |
| GND | GND |

## Setup

### 1. Flash MicroPython

Download the ESP8266 MicroPython firmware from [micropython.org](https://micropython.org/download/ESP8266_GENERIC/) and flash it:

```bash
esptool.py --port /dev/your-serial-port erase_flash
esptool.py --port /dev/your-serial-port write_flash -fm dio 0x00000 ESP8266_GENERIC-*.bin
```

### 2. Configure credentials

Edit `main.py` and fill in your values:

```python
WIFI_SSID = "your_network_name"
WIFI_PASS = "your_network_password"
API_KEY   = "your_secret_key"
```

The API key can be any string — it's used to restrict access to the web UI.

### 3. Upload files

Using `mpremote`:

```bash
mpremote connect /dev/your-serial-port cp boot.py :boot.py + cp main.py :main.py + cp max31855.py :max31855.py + reset
```

## Usage

After booting, the device prints its IP and full URL to the serial console:

```
Connected! IP: 192.168.1.100
Web server running on http://192.168.1.100/?key=your_secret_key
```

Open that URL in a browser. The page displays the thermocouple temperature in °C and °F, plus the cold junction (chip internal) temperature, and auto-refreshes every 5 seconds.

Any request without the correct `?key=` parameter returns a `401 Unauthorized` response.

## Files

| File | Description |
|---|---|
| `main.py` | Main application — WiFi, web server, sensor reads |
| `max31855.py` | Bit-banged SPI driver for the MAX31855 |
| `boot.py` | MicroPython boot script (runs before main.py) |
