# Bean coffee-station display

A small e-paper screen for the coffee station: the bag that's open and where to set the
grinder for it, laid out like the app's Now brewing widget (bean and roaster, then Grind,
Dose, Yield and Ratio).

## What you need
- A **Waveshare ESP32-S3-ePaper-1.54** (the V2 board, in its case): an ESP32-S3 with a 1.54"
  black-and-white e-paper screen, 200×200. About $20. Nothing to solder or wire.
- A USB-C cable and any USB power supply. It stays plugged in.
- The Bean app, with at least one cup logged (that's what puts a bag in Now brewing).

![The screen, drawn by mockup/render.py](mockup/device.png)

## How it works
The screen can't sign in to Bean, so the app makes it a link with a secret in it (Settings,
Coffee station display). The screen asks that link once a minute and redraws only when the
answer has changed, so the e-paper doesn't flash for nothing. Whoever has the link sees the
bags you're brewing and their recipes, nothing else; make a new one in the app and the old
one stops working.

## Setting it up
1. Install ESPHome (`pip install esphome`) and plug the display into your computer.
2. `esphome run bean-display.yaml` builds the firmware and flashes it over USB.
3. Join the display to Wi-Fi: connect to its "Bean display" hotspot from your phone and
   pick your network.
4. In the Bean app, open Settings, Coffee station display, and tap Create link, then Copy link.
5. Open http://bean-display.local and paste the link into "Display link".

The BOOT button turns to the next bag when more than one is open; held for a second, it
checks for changes now.

`python mockup/render.py` draws the screen's layout as a picture (it needs Pillow, and the
fonts ESPHome downloads on its first build), to try a layout without flashing.

## The link's answer
`GET https://bean-api.gxlabs.co/display/<key>`, no sign-in:

```json
{"version": "ab12cd34",
 "bags": [{"bean": "Monarch", "roaster": "Onyx", "method": "Espresso",
           "gear": "Niche Zero · Linea Micra",
           "stats": [{"label": "Grind", "value": "15"}, {"label": "Dose", "value": "19.5 g"},
                     {"label": "Yield", "value": "30 g"}, {"label": "Ratio", "value": "1:1.5"}]}]}
```

Any screen that can fetch JSON can show it; `bean-display.yaml` is one way.

## The prebuilt firmware

The website's display page (`bean.gxlabs.co/display`) installs a prebuilt image from the
browser over USB (ESP Web Tools; Chrome or Edge on a computer), then asks for Wi-Fi. The image
is `web/public/display-firmware/bean-display.factory.bin`. After changing `bean-display.yaml`:

    esphome compile bean-display.yaml
    cp .esphome/build/bean-display/build/firmware.factory.bin ../web/public/display-firmware/bean-display.factory.bin

and deploy the website.
