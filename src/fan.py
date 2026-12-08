from gpiozero import PWMLED, CompositeDevice
from pathlib import Path
import re

CPUINFO_PATH = Path("/proc/cpuinfo")

# https://raspberrypi.stackexchange.com/questions/5100/detect-that-a-python-program-is-running-on-the-pi
def isRaspberryPi():
    if not CPUINFO_PATH.exists():
        return False
    with open(CPUINFO_PATH) as f:
        cpuinfo = f.read()
    return re.search(r"^Model\s*:\s*Raspberry Pi", cpuinfo, flags=re.M) is not None

# Class for Raspberry Pi PWM fan control
class PWMMotor:
  def __init__(self,pin):
    self.isPi = isRaspberryPi()
    if self.isPi:
      self.pwm = PWMLED(pin, frequency=10000)

  def setSpeed(self,speed):
    if self.isPi:
      self.pwm.value = speed

  def start(self):
    if self.isPi:
      self.pwm.on()

  def stop(self):
    if self.isPi:
      self.pwm.off()