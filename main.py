import network
import socket
import time
from max31855 import MAX31855

# --- Config ---
WIFI_SSID = "Network_Name"
WIFI_PASS = "Network_Password"
READ_INTERVAL = 2  # seconds
API_KEY = "your_api_key"

# --- Setup sensor ---
sensor = MAX31855(sck=14, miso=12, cs=16)

# --- Connect WiFi ---
time.sleep(3)  # let hardware settle after boot
network.WLAN(network.AP_IF).active(False)  # disable AP to avoid interference
wlan = network.WLAN(network.STA_IF)
wlan.active(True)
wlan.disconnect()
time.sleep(1)  # let radio initialize

MAX_RETRIES = 3
for attempt in range(MAX_RETRIES):
    wlan.connect(WIFI_SSID, WIFI_PASS)
    print("Connecting to WiFi (attempt %d)..." % (attempt + 1), end="")
    timeout = 20
    while not wlan.isconnected() and timeout > 0:
        print(".", end="")
        time.sleep(0.5)
        timeout -= 1
    if wlan.isconnected():
        break
    print(" failed")
    wlan.disconnect()
    time.sleep(2)

if not wlan.isconnected():
    print("WiFi connection failed after %d attempts. Resetting..." % MAX_RETRIES)
    import machine
    machine.reset()

ip = wlan.ifconfig()[0]
print("\nConnected! IP:", ip)

# --- Web server ---
def build_page(temp_c, internal_c):
    temp_f = temp_c * 9.0 / 5.0 + 32.0
    return """\
HTTP/1.1 200 OK
Content-Type: text/html
Connection: close

<!DOCTYPE html>
<html>
<head>
  <title>Temperature Monitor</title>
  <meta http-equiv="refresh" content="5; url=/?key=%s">
  <style>
    body { font-family: sans-serif; text-align: center; margin-top: 50px; background: #1a1a2e; color: #e0e0e0; }
    h1 { color: #16c79a; }
    .temp { font-size: 3em; margin: 20px; color: #ffffff; }
    p { color: #888; }
  </style>
</head>
<body>
  <h1>MAX31855 Temperature</h1>
  <div class="temp">%.1f &deg;C / %.1f &deg;F</div>
  <p>Cold junction: %.1f &deg;C</p>
</body>
</html>
""" % (API_KEY, temp_c, temp_f, internal_c)


srv = socket.socket()
srv.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
srv.bind(("0.0.0.0", 80))
srv.listen(1)
UNAUTHORIZED = "HTTP/1.1 401 Unauthorized\r\n\r\n401 Unauthorized"

print("Web server running on http://%s/?key=%s" % (ip, API_KEY))

while True:
    conn, addr = srv.accept()
    conn.settimeout(5)
    try:
        request = conn.recv(1024).decode()
        # Check for API key in query string
        if "key=" + API_KEY not in request:
            conn.sendall(UNAUTHORIZED)
        else:
            temp = sensor.read()
            internal = sensor.read_internal()
            print("Temp: %.1f C  Internal: %.1f C" % (temp, internal))
            conn.sendall(build_page(temp, internal))
    except OSError:
        pass  # timeout or connection reset, just move on
    except Exception as e:
        print("Error:", e)
        try:
            conn.sendall("HTTP/1.1 500 Error\r\n\r\nSensor error: %s" % e)
        except:
            pass
    finally:
        conn.close()
