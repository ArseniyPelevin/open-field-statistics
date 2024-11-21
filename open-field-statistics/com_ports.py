import serial
import serial.tools.list_ports
import time
import inspect

class Com_ports:
    def __init__(self, window):
        print(__class__.__name__, inspect.currentframe().f_code.co_name)
        pass

    def find_com_ports():
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        ports = serial.tools.list_ports.comports()
        usb_ports = []
        for port in ports:
            if 'USB' in port.description:
                usb_ports.append(port.name)
        return usb_ports

    def read_com(com_port):
        com_port = 'COM14'
        print(__class__.__name__, inspect.currentframe().f_code.co_name)

        def min_max_bit(byte, odd):
            '''
            Find the highest and the lowest true bit (i.e. broken beam) in the given byte.

            odd = 1 or 0, if the input byte reflects odd or even beams in one frame side.
            '''

            min_bit = (byte & -byte).bit_length()*2 - odd if byte else 0
            max_bit = byte.bit_length()*2 - odd if byte else 0

            return {'min': min_bit, 'max': max_bit}


        with serial.Serial(com_port, 9600) as ser:

            request = b'\xf7\x04\x00\x28\x00\x04\x65\x57'

            # try:
            # for i in range(1):
            while True:
                ser.write(request)
                time.sleep(0.1)  # Delay between requests
                data = ser.read(13)  # Read exactly 13 bytes

                x_even = min_max_bit(data[7], odd=0)
                x_odd = min_max_bit(data[8], odd=1)
                y_even = min_max_bit(data[9], odd=0)
                y_odd = min_max_bit(data[10], odd=1)

                x1 = min(x_even['min'], x_odd['min']) \
                    if 0 not in (x_even['min'], x_odd['min']) \
                    else int(x_even['min'] or x_odd['min'])
                x2 = max(x_even['max'], x_odd['max'])

                y1 = min(y_even['min'], y_odd['min']) \
                    if 0 not in (y_even['min'], y_odd['min']) \
                    else int(y_even['min'] or y_odd['min'])
                y2 = max(y_even['max'], y_odd['max'])

                z = bool((data[3] or data[4]) and (data[5] or data[6]))

                return x1, x2, y1, y2, z
