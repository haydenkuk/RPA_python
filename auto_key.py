#!/usr/bin/env python
# -*- coding: utf-8 -*-

import sys
import time
import random
import serial.tools.list_ports

ports = serial.tools.list_ports.comports()

def send_keys(chars):
    leonardo_port = ''
    for port, desc, hwid in sorted(ports):

        # print(port, desc, hwid)

        if 'Arduino Leonardo'.upper() in desc.upper():
            leonardo_port = port
            # print(leonardo_port, 'is set')

    leonardo = serial.Serial(leonardo_port, 9600)
    
    # print('is leonardo ready?', leonardo.readable())
    if leonardo.readable():

        for char in chars:

            retry = 0

            while True:

                if retry < 3:
                    time.sleep(0.1)
                    char = str(char).encode('utf-8')
                    leonardo.write(char)
                    response = leonardo.readline().decode('utf-8').strip()
                    if response == 'OK':
                        break
                    else:
                        retry += 1

                else:
                    return "01"
    
    return "00"
    

if __name__ == '__main__':
    result = send_keys(sys.argv[1])
    print('<{}>'.format(result))
