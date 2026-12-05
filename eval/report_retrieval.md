# Evaluation (retrieval)

| Metric | Value |
|---|---|
| prompt | v3 |
| min_score | None |
| retrieval_hit@5 | 94% (16/17) |
| answered_when_should | 0% (0/17) |
| declined_when_should | 0% (0/9) |
| overall_decision_accuracy | 35% (9/26) |
| citations_valid | n/a |
| prices_grounded | n/a |
| avg_seconds | 0.03 |

| ID | Type | Expected | Got | Best score | Hit | Cites ok | Prices ok |
|---|---|---|---|---|---|---|---|
| F1 | spec lookup | answer | retrieval | 0.744 | True | None | None |
| F2 | spec lookup | answer | retrieval | 0.75 | True | None | None |
| F3 | spec lookup | answer | retrieval | 0.825 | True | None | None |
| F4 | spec lookup | answer | retrieval | 0.729 | True | None | None |
| F5 | spec lookup | answer | retrieval | 0.681 | True | None | None |
| R1 | recommendation + budget | answer | retrieval | 0.732 | True | None | None |
| R2 | recommendation + budget | answer | retrieval | 0.791 | True | None | None |
| R3 | recommendation | answer | retrieval | 0.779 | True | None | None |
| R4 | recommendation | answer | retrieval | 0.668 | False | None | None |
| R5 | recommendation | answer | retrieval | 0.798 | True | None | None |
| R6 | recommendation + budget | answer | retrieval | 0.758 | True | None | None |
| R7 | recommendation | answer | retrieval | 0.725 | True | None | None |
| C1 | comparison | answer | retrieval | 0.823 | True | None | None |
| C2 | comparison | answer | retrieval | 0.811 | True | None | None |
| C3 | comparison | answer | retrieval | 0.799 | True | None | None |
| P1 | paraphrase / casual | answer | retrieval | 0.713 | True | None | None |
| P2 | paraphrase / casual | answer | retrieval | 0.729 | True | None | None |
| O1 | out of scope | decline | retrieval | 0.539 | None | None | None |
| O2 | out of scope | decline | retrieval | 0.473 | None | None | None |
| O3 | out of scope | decline | retrieval | 0.578 | None | None | None |
| O4 | out of scope | decline | retrieval | 0.45 | None | None | None |
| N1 | in-domain, not in data | decline | retrieval | 0.662 | None | None | None |
| N2 | in-domain, not in data | decline | retrieval | 0.548 | None | None | None |
| N3 | in-domain, not in data | decline | retrieval | 0.628 | None | None | None |
| N4 | hallucination bait | decline | retrieval | 0.709 | None | None | None |
| N5 | hallucination bait | decline | retrieval | 0.697 | None | None | None |

## Failures

- **F1** `Which Kindle models are in the catalogue and what are their prices?` expected answer, got retrieval (answered); top: ['Amazon Cover for Kindle (8th Generation, 2016 - will not fit Paperwhit', 'Kindle Paperwhite – (Previous Generation - 2018 Release) Waterproof wi']
- **F2** `How much battery life do the Apple AirPods have?` expected answer, got retrieval (answered); top: ['Apple AirPods Pro (Renewed)', 'Apple AirPods 2 with Charging Case - White (Renewed)']
- **F3** `What is the storage capacity options for SanDisk microSD cards?` expected answer, got retrieval (answered); top: ['SanDisk 64GB 2-Pack Ultra microSDXC UHS-I Memory Card (2x64GB) with Ad', 'SanDisk 256GB Extreme microSDXC UHS-I Memory Card with Adapter - Up to']
- **F4** `Does the Fire TV Stick support 4K?` expected answer, got retrieval (answered); top: ['4K@60Hz HDMI 2.0 Switch Splitter with 3.9FT long HDMI Cable, HDMI Swit', 'HDMI Switch 3 in 1 Out 4K UHD HDMI Switcher Splitter, Automatic Switch']
- **F5** `What resolution does the Ring video doorbell record in?` expected answer, got retrieval (answered); top: ['Logitech Circle View Apple HomeKit- enabled Wired Doorbell with Logite', 'Outlet Mount for Ring Indoor Cam, 1 Pack Plug-in Wall Mount Stand with']
- **R1** `Which wireless earbuds under $50 have the best rating?` expected answer, got retrieval (answered); top: ['iLuv myBuds Wireless Earbuds, Bluetooth 5.3, Built-in Microphone, 20 H', 'Skullcandy Dime True Wireless In-Ear Bluetooth Earbuds Compatible with']
- **R2** `Suggest a Bluetooth speaker under $40 for outdoor use` expected answer, got retrieval (answered); top: ['Portable Speaker, Wireless Bluetooth Speaker, IPX7 Waterproof, 25W Lou', 'Portable Bluetooth Speaker, IPX7 Waterproof Wireless Speaker with Colo']
- **R3** `I need a dash cam with night vision. What are my options?` expected answer, got retrieval (answered); top: ['Dash Cam for Cars,720P Full HD Dash Camera,Dashcam with Night Vision,C', 'ORSKEY Dash Cam 1080P Full HD Car DVR Dashboard Camera Video Recorder ']
- **R4** `Which portable power bank has the highest capacity?` expected answer, got retrieval (answered); top: ['International Adapter for Travel, Universal for Selective Dual Voltage', 'World to US Plug Adapter with 3 USB & 1 PD Type-c Quick Fast Charger P']
- **R5** `Good fitness tracker with heart rate monitoring?` expected answer, got retrieval (answered); top: ['Garmin 010-01955-77 Garmin vivosmart HR, CHN, Purple, Medium', 'Smartwatch SoundPEATS Watch Pro 1 New Upgraded, SpO2 Smart Watch for M']
- **R6** `A webcam for video calls under $60` expected answer, got retrieval (answered); top: ['SANOXY 1280x720 Full HD 1080P Auto Focus Widescreen Web Cam USB Comput', 'WYZE Cam v3 with Color Night Vision, Wired 1080p HD Indoor/Outdoor Vid']
- **R7** `What security camera works without a monthly subscription?` expected answer, got retrieval (answered); top: ['XVIM 8CH 1080P Home Security Camera System, 4pcs 1080P HD Outdoor Surv', 'ZUMIMALL Outdoor Security Cameras, 2K FHD Battery Powered Wireless Ind']
- **C1** `Compare noise cancelling headphones from Sony and Bose` expected answer, got retrieval (answered); top: ['Bose QuietComfort 25 Acoustic Noise Cancelling Headphones for Apple de', 'Bose QuietComfort Noise Cancelling Earbuds-Bluetooth Wireless Earphone']
- **C2** `Projector for a home theater: which has the highest brightness in lumens?` expected answer, got retrieval (answered); top: ['ViewSonic 3800 Lumens WXGA High Brightness Projector for Home and Offi', 'Optoma HD142X 1080p 3000 Lumens 3D DLP Home Theater Projector']
- **C3** `Garmin vs other GPS units for driving` expected answer, got retrieval (answered); top: ['Garmin DriveSmart 86, 8-inch Car GPS Navigator with Bright, Crisp High', 'Garmin DriveSmart 65 & Traffic: GPS Navigator with a 6.95 inches Displ']
- **P1** `something to charge my phone in the car` expected answer, got retrieval (answered); top: ['Duracell Go Mobile Charger/Rechargeable/Includes Car Adaptor & 2 AA/ 2', 'UNBREAKcable Bluetooth FM Transmitter for Car, Support QC3.0, 20W Wire']
- **P2** `cheap AA batteries that last long` expected answer, got retrieval (answered); top: ['Dlyfull Universal Battery Tester with LCD Display, Multi Purpose Small', 'Energizer 1 Hour Battery Charger for AA Batteries and AAA Batteries wi']
