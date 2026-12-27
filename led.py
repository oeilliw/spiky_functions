#!/usr/bin/env python3
"""Turn the Raspberry Pi Zero W's onboard ACT LED on or off.

    sudo python3 led.py on        switch on
    sudo python3 led.py off       switch off
    sudo python3 led.py toggle    flip it (also what happens with no option)
    sudo python3 led.py reset     give the LED back to the system
    python3 led.py status         show the current state

on, off and toggle first disable the LED's automatic trigger (power/SD card
activity). "reset" or a reboot brings it back.
"""

import argparse
import re
import sys
from pathlib import Path

# "ACT" on current Raspberry Pi OS, "led0" on older versions
LED_DIRS = [Path("/sys/class/leds/ACT"), Path("/sys/class/leds/led0")]
# Normal triggers, in order of preference
DEFAULT_TRIGGERS = ["actpwr", "mmc0"]


def find_led():
    for led in LED_DIRS:
        if led.is_dir():
            return led
    sys.exit("Onboard LED not found. Is this running on the Raspberry Pi?")


def triggers(led):
    """Return (active trigger, all available triggers)."""
    text = (led / "trigger").read_text()   # e.g. "none mmc0 [actpwr]"
    active = re.search(r"\[(.+?)\]", text)
    return (active.group(1) if active else "none",
            text.replace("[", "").replace("]", "").split())


def disable_trigger(led):
    if triggers(led)[0] != "none":
        (led / "trigger").write_text("none")


def is_on(led):
    return int((led / "brightness").read_text()) > 0


def reset(led):
    available = triggers(led)[1]
    for name in DEFAULT_TRIGGERS:
        if name in available:
            (led / "trigger").write_text(name)
            return
    sys.exit("No default trigger found. Reboot to restore the LED.")


def main():
    parser = argparse.ArgumentParser(description="Control the onboard LED.")
    parser.add_argument("action", nargs="?", default="status",
                        choices=["toggle", "on", "off", "reset", "status"])
    action = parser.parse_args().action
    led = find_led()

    try:
        if action == "reset":
            reset(led)
        elif action != "status":
            disable_trigger(led)
            on = not is_on(led) if action == "toggle" else action == "on"
            (led / "brightness").write_text("1" if on else "0")
    except PermissionError:
        sys.exit(f"Permission denied. Try: sudo python3 {sys.argv[0]} {action}")

    active = triggers(led)[0]
    if active == "none":
        print("LED is", "ON" if is_on(led) else "OFF")
    else:
        print(f"LED is controlled by the system (trigger: {active})")


if __name__ == "__main__":
    main()
