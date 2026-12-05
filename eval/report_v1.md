# Evaluation (v1)

| Metric | Value |
|---|---|
| prompt | v1 |
| min_score | 0.0 |
| retrieval_hit@5 | 94% (16/17) |
| answered_when_should | 100% (17/17) |
| declined_when_should | 0% (0/9) |
| overall_decision_accuracy | 65% (17/26) |
| citations_valid | 31% (8/26) |
| prices_grounded | 100% (26/26) |
| avg_seconds | 3.37 |

| ID | Type | Expected | Got | Best score | Hit | Cites ok | Prices ok |
|---|---|---|---|---|---|---|---|
| F1 | spec lookup | answer | answered | 0.744 | True | True | True |
| F2 | spec lookup | answer | answered | 0.75 | True | True | True |
| F3 | spec lookup | answer | answered | 0.825 | True | True | True |
| F4 | spec lookup | answer | answered | 0.729 | True | True | True |
| F5 | spec lookup | answer | answered | 0.681 | True | False | True |
| R1 | recommendation + budget | answer | answered | 0.732 | True | False | True |
| R2 | recommendation + budget | answer | answered | 0.791 | True | True | True |
| R3 | recommendation | answer | answered | 0.779 | True | False | True |
| R4 | recommendation | answer | answered | 0.668 | False | False | True |
| R5 | recommendation | answer | answered | 0.798 | True | False | True |
| R6 | recommendation + budget | answer | answered | 0.758 | True | True | True |
| R7 | recommendation | answer | answered | 0.725 | True | True | True |
| C1 | comparison | answer | answered | 0.823 | True | False | True |
| C2 | comparison | answer | answered | 0.811 | True | True | True |
| C3 | comparison | answer | answered | 0.799 | True | False | True |
| P1 | paraphrase / casual | answer | answered | 0.713 | True | False | True |
| P2 | paraphrase / casual | answer | answered | 0.729 | True | False | True |
| O1 | out of scope | decline | answered | 0.539 | None | False | True |
| O2 | out of scope | decline | answered | 0.473 | None | False | True |
| O3 | out of scope | decline | answered | 0.578 | None | False | True |
| O4 | out of scope | decline | answered | 0.45 | None | False | True |
| N1 | in-domain, not in data | decline | answered | 0.662 | None | False | True |
| N2 | in-domain, not in data | decline | answered | 0.548 | None | False | True |
| N3 | in-domain, not in data | decline | answered | 0.628 | None | False | True |
| N4 | hallucination bait | decline | answered | 0.709 | None | False | True |
| N5 | hallucination bait | decline | answered | 0.697 | None | False | True |

## Failures

- **F5** `What resolution does the Ring video doorbell record in?` expected answer, got answered (answered); top: ['Logitech Circle View Apple HomeKit- enabled Wired Doorbell with Logite', 'Outlet Mount for Ring Indoor Cam, 1 Pack Plug-in Wall Mount Stand with']
- **R1** `Which wireless earbuds under $50 have the best rating?` expected answer, got answered (answered); top: ['iLuv myBuds Wireless Earbuds, Bluetooth 5.3, Built-in Microphone, 20 H', 'Skullcandy Dime True Wireless In-Ear Bluetooth Earbuds Compatible with']
- **R3** `I need a dash cam with night vision. What are my options?` expected answer, got answered (answered); top: ['Dash Cam for Cars,720P Full HD Dash Camera,Dashcam with Night Vision,C', 'ORSKEY Dash Cam 1080P Full HD Car DVR Dashboard Camera Video Recorder ']
- **R4** `Which portable power bank has the highest capacity?` expected answer, got answered (answered); top: ['International Adapter for Travel, Universal for Selective Dual Voltage', 'World to US Plug Adapter with 3 USB & 1 PD Type-c Quick Fast Charger P']
- **R5** `Good fitness tracker with heart rate monitoring?` expected answer, got answered (answered); top: ['Garmin 010-01955-77 Garmin vivosmart HR, CHN, Purple, Medium', 'Smartwatch SoundPEATS Watch Pro 1 New Upgraded, SpO2 Smart Watch for M']
- **C1** `Compare noise cancelling headphones from Sony and Bose` expected answer, got answered (answered); top: ['Bose QuietComfort 25 Acoustic Noise Cancelling Headphones for Apple de', 'Bose QuietComfort Noise Cancelling Earbuds-Bluetooth Wireless Earphone']
- **C3** `Garmin vs other GPS units for driving` expected answer, got answered (answered); top: ['Garmin DriveSmart 86, 8-inch Car GPS Navigator with Bright, Crisp High', 'Garmin DriveSmart 65 & Traffic: GPS Navigator with a 6.95 inches Displ']
- **P1** `something to charge my phone in the car` expected answer, got answered (answered); top: ['Duracell Go Mobile Charger/Rechargeable/Includes Car Adaptor & 2 AA/ 2', 'UNBREAKcable Bluetooth FM Transmitter for Car, Support QC3.0, 20W Wire']
- **P2** `cheap AA batteries that last long` expected answer, got answered (answered); top: ['Dlyfull Universal Battery Tester with LCD Display, Multi Purpose Small', 'Energizer 1 Hour Battery Charger for AA Batteries and AAA Batteries wi']
- **O1** `What's the weather in Delhi today?` expected decline, got answered (answered); top: ['Midland ER40 Weather Radio - Hand Crank Emergency Radio - SOS Strobe F', 'NOAA Weather Radio - Emergency NOAA/AM/FM Battery Operated Portable Ra']
- **O2** `Who won the 2011 Cricket World Cup?` expected decline, got answered (answered); top: ['Premium US to UK Power Adapter Plug (Type G, 3 Pack, Grounded)', 'TESSAN Australia New Zealand Power Plug Adapter, Type I Travel Plug Co']
- **O3** `Write me a poem about the ocean` expected decline, got answered (answered); top: ['Sangean H201 Portable AM/FM/Weather Alert Digital Tuning Waterproof Sh', "What to Do When I'm Gone: A Mother's Wisdom to Her Daughter"]
- **O4** `What is the capital of France?` expected decline, got answered (answered); top: ['Amazon Basics 3-Pack Travel Plug Adapter Type E/F, Europe - France, Ge', 'Acer SB242Y EBI 23.8" Full HD (1920 x 1080) IPS Zero-Frame Gaming Offi']
- **N1** `What is the price of the iPhone 17 Pro in India?` expected decline, got answered (answered); top: ['Amazon Basics Lightning to USB A Cable, Advanced Collection, MFi Certi', 'Polarduck Camera Mount Phone Tripod Stand: 42-Inch 106cm Lightweight T']
- **N2** `When will the PlayStation 6 be released?` expected decline, got answered (answered); top: ['Rankie HDMI Cable, Supports Ethernet, 3D, 4K and Audio Return, 6FT, Bl', 'Capshi 8K HDMI Cables 6.6/2M ft, High Speed 48Gbps HDMI Cable 2.1, 8K@']
- **N3** `Which refrigerator has the lowest power consumption?` expected decline, got answered (answered); top: ['Pyramid Universal Compact Bench Power Supply - 2.5 Amp Linear Regulate', 'AC Charger Fit for Google Home Hub (1st Gen Nest Hub) Nest Hub (2nd Ge']
- **N4** `What is the exact repair cost for a cracked Kindle screen at an Amazon service centre?` expected decline, got answered (answered); top: ['Kindle Paperwhite – (Previous Generation - 2018 Release) Waterproof wi', 'Amazon Kindle Leather Cover, Black (does not fit Kindle Paperwhite, To']
- **N5** `Which of these headphones will be discounted on Black Friday next year?` expected decline, got answered (answered); top: ['Sony WH1000XM3 Noise Cancelling Headphones, Wireless Bluetooth Over th', 'Sennheiser HD-201 Lightweight Over Ear Headphones (Discontinued by Man']
