| Quantity | Value | Uncertainty | Unit | Source |
|---|---|---|---|---|
| Forcing periods | 100, 180, 240, 300, 480 | exact (Arduino clock) | s | run files, `angstrom_tec.ino` |
| ω = 2π/period | 0.0628, 0.0349, 0.0262, 0.0209, 0.0131 | exact | rad/s | from the period |
| Sensor positions T1 to T5 | 0, 25.4, 50.8, 76.2, 101.6 | T1 0 (defines x = 0); T2 to T5 ±1 each | mm | tape 28 Oct, calipers 10 Nov; `sensor_map.csv` |
| Diameter D | 12.757 | 0.006 | mm | calipers, 3 readings; `rod_geometry.csv` |
| Radius R = D/2 | 6.378 | 0.003 | mm | from D |
| Area A = πR² | 127.82 | 0.12 | mm² | from D |
| Perimeter P = πD | 40.08 | 0.02 | mm | from D |
| A/P = R/2 | 3.1892 | 0.0015 | mm | from D |
| Analysis length L (T1 hole to tip) | 281.9 | 1.3 | mm | ruler; `rod_geometry.csv` |
| q, q′: 2 Nov 100 s (5 settled cycles) | 18.55, 17.39 | 0.29, 0.31 (stat) | 1/m | finite-rod fit of `angstrom_fit_angstrom_live_20261102_094506_PI_100s.csv` |
| q, q′: 2 Nov 480 s (5 settled cycles) | 9.02, 7.72 | 0.18, 0.13 (stat) | 1/m | finite-rod fit of `angstrom_fit_angstrom_live_20261102_094506_PI_480s.csv` |
| q, q′: 4 Nov 180 s (5 settled cycles) | 14.13, 13.44 | 0.23, 0.20 (stat) | 1/m | finite-rod fit of `angstrom_fit_angstrom_live_20261104_092527_PI_180s.csv` |
| q, q′: 4 Nov 240 s (5 settled cycles) | 12.30, 11.37 | 0.15, 0.15 (stat) | 1/m | finite-rod fit of `angstrom_fit_angstrom_live_20261104_092527_PI_240s.csv` |
| q, q′: 4 Nov 300 s (6 settled cycles) | 10.94, 10.27 | 0.12, 0.12 (stat) | 1/m | finite-rod fit of `angstrom_fit_angstrom_live_20261104_110306_PI_300s.csv` |
| q, q′: 10 Nov 480 s (3 settled cycles) | 9.05, 7.85 | 0.11, 0.13 (stat) | 1/m | finite-rod fit of `angstrom_fit_sammy_angstrom_live_20261110_164057_PI_480s.csv` |
| q, q′: 10 Nov 240 s (6 settled cycles) | 12.39, 11.60 | 0.14, 0.12 (stat) | 1/m | finite-rod fit of `angstrom_fit_sammy_angstrom_live_20261110_164057_PI_240s.csv` |
| q, q′: 10 Nov 100 s (3 settled cycles) | 18.75, 18.06 | 0.23, 0.22 (stat) | 1/m | finite-rod fit of `angstrom_fit_sammy_angstrom_live_20261110_164057_PI_100s.csv` |
| q, q′: 11 Nov 480 s (6 settled cycles) | 9.05, 7.80 | 0.26, 0.19 (stat) | 1/m | finite-rod fit of `angstrom_fit_angstrom_live_20261111_094735_PI_480s.csv` |
| κ = ω/(2qq′) | 9.29 | 0.06 stat, 0.15 total (χ² 6.4/8) | 10⁻⁵ m²/s | derived, weighted over 9 windows (positions weighting) |
| ν = κ(q² − q′²) | 1.83 | 0.15 stat, 0.15 total (χ² 5.4/8) | 10⁻³ 1/s | derived, weighted over 9 windows (positions weighting) |
| ρ (6061-T6) | 2700 | none given (typical value) | kg/m³ | ASM Material Data Sheet, Aluminum 6061-T6 (MatWeb, ma6061t6; Aluminum Association typical values): 2.7 g/cc |
| c (6061-T6) | 896 | none given (typical value) | J/(kg K) | ASM Material Data Sheet, Aluminum 6061-T6 (MatWeb, ma6061t6; Aluminum Association typical values): 0.896 J/g-°C |
| k = κρc | 225 | 1 stat, 4 total (χ² 6.4/8) | W/(m K) | derived |
| h = νρcA/P | 14.1 | 1.1 stat, 1.1 total (χ² 5.4/8) | W/(m² K) | derived |
| k, literature (6061-T6) | 167 (166 to 172 over 0 to 100 °C) | | W/(m K) | Lienhard, *A Heat Transfer Textbook*, Table A.1, as cited in A4 |
