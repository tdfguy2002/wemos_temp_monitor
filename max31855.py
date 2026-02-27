import machine
import struct
import time


class MAX31855:
    def __init__(self, sck, miso, cs):
        self.cs = machine.Pin(cs, machine.Pin.OUT)
        self.cs.value(1)
        self.spi = machine.SPI(
            1,
            baudrate=1000000,
            polarity=0,
            phase=0,
        )
        self._buf = bytearray(4)

    def _read_raw(self):
        self.cs.value(0)
        time.sleep_us(10)
        self.spi.readinto(self._buf)
        self.cs.value(1)
        return struct.unpack(">i", self._buf)[0]

    def read(self):
        raw = self._read_raw()

        # Check fault bit
        if raw & 0x10000:
            fault = raw & 0x07
            if fault & 0x01:
                raise RuntimeError("Open circuit - no thermocouple connected")
            if fault & 0x02:
                raise RuntimeError("Short to GND")
            if fault & 0x04:
                raise RuntimeError("Short to VCC")
            raise RuntimeError("Unknown fault")

        # Thermocouple temperature (bits 31-18), signed 14-bit
        tc_raw = raw >> 18
        if tc_raw & 0x2000:
            tc_raw -= 0x4000
        temp_c = tc_raw * 0.25

        return temp_c

    def read_internal(self):
        raw = self._read_raw()

        # Internal (cold junction) temperature (bits 15-4), signed 12-bit
        internal_raw = (raw >> 4) & 0x0FFF
        if internal_raw & 0x800:
            internal_raw -= 0x1000
        temp_c = internal_raw * 0.0625

        return temp_c
