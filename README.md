# LootRadar

A lightweight desktop application built with **Python** and **PyQt6** to discover, filter, wishlist, and track free game giveaways, DLCs, and loot across PC gaming platforms.

> Giveaway data is **Powered by [GamerPower](https://www.gamerpower.com/)**.

---

## Features

- **Live Giveaway Feed** — Fetches active giveaways asynchronously with live countdown timers.
- **Multi-Criteria Filtering** — Filter by platform (**Steam**, **Epic Games**, **GOG**, **Ubisoft Connect**), category (**Full Games**, **DLC & Loot**, **Early Access**, **Others**), keyword search, and saved wishlist.
- **Wishlist Persistence** — Save favorite giveaways locally via `QSettings`.
- **Background Monitoring & Tray Alerts** — Minimizes to system tray and periodically checks for new giveaways with desktop notifications.
- **Windows Startup Support** — Optional autorun toggle inside the Settings dialog.

---

## Requirements

- Python **3.10+**
- Dependencies listed in [`requirements.txt`](requirements.txt):
  - `PyQt6`
  - `requests`

---

## Quick Start

```bash
git clone https://github.com/meguustudio/lootradar.git
cd lootradar
python -m venv .venv
# Windows (PowerShell)
.venv\Scripts\Activate.ps1
# Linux / macOS
# source .venv/bin/activate

pip install -r requirements.txt
python lootradar.py
```

---

## Attribution & Third-Party Licenses

- Giveaway data is **Powered by [GamerPower](https://www.gamerpower.com/)**.
- Bundled fonts (**Inter** and **Rajdhani**) are licensed under the **SIL Open Font License 1.1** — see [`lootradar_app/assets/fonts/OFL.txt`](lootradar_app/assets/fonts/OFL.txt).
- See [`THIRD_PARTY_NOTICES.md`](THIRD_PARTY_NOTICES.md) for the complete list of third-party software and attributions.

---

## License

Copyright (C) 2026 **isostra (Meguustudio)**

This program is free software: you can redistribute it and/or modify it under the terms of the **GNU General Public License** as published by the Free Software Foundation, either **version 3** of the License, or (at your option) any later version.

This program is distributed in the hope that it will be useful, but WITHOUT ANY WARRANTY; without even the implied warranty of MERCHANTABILITY or FITNESS FOR A PARTICULAR PURPOSE. See the [`LICENSE`](LICENSE) file for the full GNU General Public License v3.0 text.
