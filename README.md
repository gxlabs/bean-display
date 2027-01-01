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
The screen can't sign in to Bean, so it's paired: it shows a code, you scan it (or type its
six digits into the app), and Bean hands the screen a link with a secret in it. The screen
asks that link once a minute and redraws only when the answer has changed, so the e-paper
doesn't flash for nothing. Whoever has the link sees the bags you're brewing and their
recipes, nothing else. Unpair your displays in the app and the link ends: each one goes
back to showing a code.

## Setting it up
1. Install ESPHome (`pip install esphome`) and plug the display into your computer.
2. `esphome run bean-display.yaml` builds the firmware and flashes it over USB.
3. Scan the code on its screen with your phone's camera. That joins its "Bean display"
   hotspot, where a page asks for your Wi-Fi.
4. Back on your Wi-Fi, scan the second code it shows. Bean opens and pairs it. Or open
   Settings, Coffee station display in the app: a display on the same Wi-Fi is offered
   there with one tap, and its six digits can be typed in.

The display serves no page of its own.

The BOOT button turns to the next bag when more than one is open; held for a second, it
checks for changes now.

`python mockup/render.py` draws the screen's layout as a picture (it needs Pillow, and the
fonts ESPHome downloads on its first build), to try a layout without flashing.

## Home Assistant
If you have Home Assistant, it finds the display by itself once the display is on your Wi-Fi.
Open Settings, Devices & services, look for "Bean display" under Discovered, and press Add.
There is no key to type.

It gives you the room's temperature and humidity, the bag on the screen with its grind, dose,
yield and ratio, how many bags are open, both buttons and the Wi-Fi signal. The battery's
readings are there too but off until you turn them on, since without a battery fitted they
would say it's full. The case is warmed by its own electronics, so the temperature reads
higher than the room and the humidity lower.

Without Home Assistant there is nothing to do or turn off.

### Everything the board can sense
`bean-display-ha.yaml` is for people who build their own: the same display, plus how loud the
room is (measured on the device; no sound leaves it) and the chip's details. Put
`bean_display_api_key: "<openssl rand -base64 32>"` in a `secrets.yaml` beside it, then
`esphome run bean-display-ha.yaml`. Don't pass that build on: your key is in it.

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

## Pairing
A display with no link asks `POST https://bean-api.gxlabs.co/display/pair` for
`{"code", "token"}`, shows the code, and asks `GET /display/pair/<token>` every five seconds
until its answer's `url` isn't null: that's its link. A code lasts 15 minutes; a `404` means
ask for another.

## The prebuilt firmware

The website's display page (`bean.gxlabs.co/display`) installs a prebuilt image from the
browser over USB (ESP Web Tools; Chrome or Edge on a computer), then asks for Wi-Fi. The image
is `web/public/display-firmware/bean-display.factory.bin`. After changing `bean-display.yaml`:

    esphome compile bean-display.yaml
    cp .esphome/build/bean-display/build/firmware.factory.bin ../web/public/display-firmware/bean-display.factory.bin

and deploy the website.
