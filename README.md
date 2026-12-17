# Hot water shower estimator for Home Assistant

A display-only sensor that estimates how many showers remain in a solar/electric water tank. It grew out of my own Home Assistant setup: the tank had no direct temperature reading in the dashboard, but weather, electric heating time, and a manual shower counter offered a useful estimate. It never controls the water heater.

## What it estimates

The model adds morning carryover, a discounted solar contribution, and electric heating, then subtracts showers used. It caps the result at a configurable maximum. The solar contribution ramps from 10:00 to 16:00 in Home Assistant local time. Average cloud cover reduces the solar score; peak UV below 5 and recorded rain reduce it further. When no cloud sample is available, it uses 50% cloud cover as a neutral starting assumption.

This is an estimate of shower equivalents, not measured tank temperature or a safety device. Calibrate for your tank, water use, local climate, and shower length. Never use this estimate to control mains equipment, infer water safety, or prevent scalding. The package does not require a smart switch, notification integration or external weather API.

## Install

1. Enable [Home Assistant packages](https://www.home-assistant.io/docs/configuration/packages/). If you already use packages, keep your existing configuration. A typical setup points `homeassistant.packages` at `!include_dir_named packages`.
2. Copy [the package](packages/boiler_shower_estimator.yaml) into that directory. Run Home Assistant’s configuration check before restarting. Do not overwrite a package or helpers with the same IDs.
3. Find **Boiler estimated showers remaining** under Settings → Devices & services → Entities. Add it to a dashboard with a built-in entity card and set the new “Boiler estimator” helpers in the dashboard or Helpers.
4. Set an initial capacity and calibration before relying on any numbers. For instance, an **illustrative test**, not a default for your tank: carryover 1, sunny-day contribution 5, electric heater contribution 4 per hour, cap 8.
5. In this first version, update the inputs manually. Enter today’s average cloud cover and mark the cloud sample available, peak UV, rain if observed, and total heating minutes (including any portion of the current run you want counted). Update the manual shower counter. Reset the daily inputs and cloud/rain flags when you start a new day. Existing automations you own can populate these helpers, but none is included here.

## Tests

Run `python3 -m unittest discover -s tests` with PyYAML and Jinja2 installed. Tests render the sensor templates against synthetic states. They do not restart Home Assistant or switch a real heater on or off.
