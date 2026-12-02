# Sensor node hardware & wiring (Raspberry Pi 4)

> The code in `sensor_node/` targets common **analog** probe kits read through an **ADS1115** 16-bit ADC.
> It has not been run on real hardware yet - bench-test first.

## Bill of materials (per node)
| Part | Notes |
|---|---|
| Raspberry Pi 4 (2 GB is enough) + microSD | Raspberry Pi OS Lite |
| ADS1115 ADC breakout | Pi has no analog inputs |
| Analog pH probe + interface board | Needs pH 4.00 and 7.00 buffer solutions |
| Analog turbidity sensor | Default curve is for hobby-kit sensors; verify against standards if available |
| Analog dissolved-oxygen probe + board | Air-saturated-water calibration (see `calibrate.py`) |
| Weatherproof enclosure (IP65+), cable glands | Probes on cable, Pi inside the box |
| Solar panel + charge controller + 12 V battery + 5 V buck converter | Size for ~10 min wake cycle; Pi 4 draws roughly 3-6 W |
| Optional: 4G/LoRa modem | If there is no Wi-Fi at the canal; unsent readings are buffered to `unsent.jsonl` |

## Wiring
```
Pi 3V3  -> ADS1115 VDD          Probe boards (5 V logic) -> signal -> ADS1115
Pi GND  -> ADS1115 GND            pH board       -> A0
Pi SDA(GPIO2) -> ADS1115 SDA      Turbidity      -> A1
Pi SCL(GPIO3) -> ADS1115 SCL      DO board       -> A2
```
Probe boards usually run at 5 V and output up to ~3-5 V; the ADS1115 must not see more than its VDD + 0.3 V.
Powered at 3.3 V, use a voltage divider (or power the ADS1115 at 5 V and level-shift I2C). Check your boards' datasheets.

## Setup on the Pi
```bash
sudo raspi-config nonint do_i2c 0
pip install adafruit-circuitpython-ads1x15 requests kafka-python
git clone / copy this project, then from its folder:
python -m sensor_node.calibrate                 # writes sensor_node/calibration.json
NODE_ID=canal-km-04 SERVER=http://<server>:8000 python -m sensor_node.pi_node --dry-run
```
Run as a service (`/etc/systemd/system/canal-node.service`):
```
[Unit]
Description=Canal sensor node
After=network-online.target
[Service]
WorkingDirectory=/home/pi/smart_canal
Environment=NODE_ID=canal-km-04 SERVER=http://<server>:8000
ExecStart=/usr/bin/python3 -m sensor_node.pi_node
Restart=always
[Install]
WantedBy=multi-user.target
```

## Known limitations to mention in your report
- DO readings depend on water temperature; add a DS18B20 and apply temperature compensation for better accuracy.
- Probes foul over time (biofilm is exactly what a canal produces): plan periodic cleaning and re-calibration.
