# /*****************************************************************************
# * | File        :	  epdconfig.py
# * | Author      :   Waveshare team
# * | Function    :   Hardware underlying interface
# * | Info        :
# *----------------
# * | This version:   V1.0
# * | Date        :   2020-12-21
# * | Info        :   
# ******************************************************************************
# Permission is hereby granted, free of charge, to any person obtaining a copy
# of this software and associated documnetation files (the "Software"), to deal
# in the Software without restriction, including without limitation the rights
# to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
# copies of the Software, and to permit persons to  whom the Software is
# furished to do so, subject to the following conditions:
#
# The above copyright notice and this permission notice shall be included in
# all copies or substantial portions of the Software.
#
# THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
# IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
# FITNESS OR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
# AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
# LIABILITY WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
# OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN
# THE SOFTWARE.
#

import time
import logging
import lgpio

# e-Paper
EPD_RST_PIN     = 226
EPD_DC_PIN      = 262
EPD_CS_PIN      = -1
EPD_BUSY_PIN    = 228

# TP
TRST    = 261
INT     = 227

address = 0x14

GPIO_Handle = None
SPI_Handle = None
IIC_Handle = None


def digital_write(pin, value):
    if pin < 0:
        return
    lgpio.gpio_write(GPIO_Handle, pin, int(bool(value)))

def digital_read(pin):
    if pin < 0:
        return 0
    return lgpio.gpio_read(GPIO_Handle, pin)

def delay_ms(delaytime):
    time.sleep(delaytime / 1000.0)

def spi_writebyte(data):
    lgpio.spi_write(SPI_Handle, data)

def spi_writebyte2(data):
    lgpio.spi_write(SPI_Handle, data)

def i2c_writebyte(reg, value):
    lgpio.i2c_write_device(IIC_Handle, [(reg >> 8) & 0xff, reg & 0xff, value & 0xff])

def i2c_write(reg):
    lgpio.i2c_write_device(IIC_Handle, [(reg >> 8) & 0xff, reg & 0xff])

def i2c_readbyte(reg, len):
    i2c_write(reg)
    count, data = lgpio.i2c_read_device(IIC_Handle, len)
    if count < 0:
        raise OSError("i2c_read_device failed: %d" % count)
    return list(data)

def module_init():
    global GPIO_Handle, SPI_Handle, IIC_Handle

    try:
        if GPIO_Handle is None:
            GPIO_Handle = lgpio.gpiochip_open(0)
            if GPIO_Handle < 0:
                logging.error("gpiochip0 open failed: %d", GPIO_Handle)
                return -1

            lgpio.gpio_claim_output(GPIO_Handle, EPD_RST_PIN, 0)
            lgpio.gpio_claim_output(GPIO_Handle, EPD_DC_PIN, 0)
            lgpio.gpio_claim_output(GPIO_Handle, TRST, 0)
            lgpio.gpio_claim_input(GPIO_Handle, EPD_BUSY_PIN)
            lgpio.gpio_claim_input(GPIO_Handle, INT)

        if SPI_Handle is None:
            SPI_Handle = lgpio.spi_open(1, 0, 10000000, 0)
            if SPI_Handle < 0:
                logging.error("SPI open failed: %d", SPI_Handle)
                module_exit()
                return -1

        if IIC_Handle is None:
            IIC_Handle = lgpio.i2c_open(2, address, 0)
            if IIC_Handle < 0:
                logging.error("I2C open failed: %d", IIC_Handle)
                module_exit()
                return -1
    except lgpio.error as e:
        logging.error("lgpio init failed: %s", e)
        module_exit()
        return -1

    return 0

def module_exit():
    global GPIO_Handle, SPI_Handle, IIC_Handle

    logging.debug("spi end")
    if SPI_Handle is not None:
        lgpio.spi_close(SPI_Handle)
        SPI_Handle = None
    if IIC_Handle is not None:
        lgpio.i2c_close(IIC_Handle)
        IIC_Handle = None
        
    logging.debug("close 5V, Module enters 0 power consumption ...")
    if GPIO_Handle is not None:
        digital_write(EPD_RST_PIN, 0)
        digital_write(EPD_DC_PIN, 0)
        digital_write(TRST, 0)
        lgpio.gpiochip_close(GPIO_Handle)
        GPIO_Handle = None


### END OF FILE ###
