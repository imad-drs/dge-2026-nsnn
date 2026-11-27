# Sensors quick reference

| Quantity | Common principles | Notes |
|---|---|---|
| Temperature | Thermocouple (K, J), RTD (Pt100), thermistor, IR | Pt100 for accuracy, TC for high temp |
| Pressure | Piezoresistive MEMS, capacitive, strain gauge | 4–20 mA transmitters in industry |
| Flow (liquid) | Electromagnetic, ultrasonic, Coriolis, turbine, vortex | Ultrasonic clamp-on = no pipe cutting |
| Flow (gas/steam) | Vortex, thermal mass, differential pressure | Steam metering key for efficiency |
| Level | Ultrasonic, radar, hydrostatic, float | |
| Conductivity / salinity | Conductive or inductive cells | Desalination, water quality |
| pH, ORP | Glass electrode, ISFET | Needs calibration, drifts |
| Dissolved oxygen | Optical (luminescence), galvanic | Wastewater, aquaculture |
| Turbidity / SDI | Optical scattering, filter test | RO pre-treatment |
| Gases | NDIR (CO2, CH4), electrochemical (CO, NO2, H2S), MOS (VOC, H2), catalytic bead (flammables), PID (VOC) | Cross-sensitivity, calibration |
| Particulate matter | Optical (laser scattering) | Low-cost PM2.5 sensors widely used |
| Vibration | MEMS accelerometer, piezo | Predictive maintenance |
| Electrical power | CT clamps, Hall sensors, smart meters | Sub-metering |
| Irradiance | Pyranometer, reference cell | PV performance |
| Humidity | Capacitive | |
| Strain / corrosion | Strain gauge, fibre Bragg grating, corrosion coupons/ER probes | Structural health |

## IoT stack (typical prototype)
Sensor → signal conditioning (amp, filter, isolation) → MCU (ESP32/STM32) → protocol (Modbus RTU/TCP in plants, LoRaWAN for long range, Wi-Fi, NB-IoT, MQTT to cloud) → database (InfluxDB) → dashboard (Grafana, Node-RED) → alerts / ML.

## Innovation angles
- **Soft sensors**: estimate expensive quantities (e.g. fouling, emissions) from cheap ones with a model.
- **MEMS and nano sensors**: low cost, low power, dense networks.
- **Digital twin**: live model fed by sensors, used to optimise operations.
- **Self-powered sensors**: energy harvesting (thermal, vibration, solar).
