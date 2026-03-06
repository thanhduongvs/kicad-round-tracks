# ![icon](icon.png) Round Tracks

<img src="https://img.shields.io/badge/KiCad-v9-brightgreen?style=for-the-badge&logo=KiCad"> <img src="https://img.shields.io/badge/kicad--python-v0.5.0-brightgreen?style=for-the-badge"> <img src="https://img.shields.io/badge/PySide6-Qt-brightgreen?style=for-the-badge">

**Round Tracks** is a powerful KiCad PCB plugin designed to automatically create fillets (rounded corners) for your PCB tracks, giving your boards a beautiful, professional curved aesthetic while potentially reducing EMI reflection at sharp corners.

![Preview Screenshot](images/gui.png)

## 🚀 Key Features

* **🎛️ Netclass Configuration:** Independently configure rounding rules, radius size, and passes for different Netclasses (e.g., set larger radii for Power nets, smaller for Signal nets).
* **🔄 Native Arc Support:** Generates true, smooth `ArcTrack` objects in KiCad instead of multiple small straight segments (when "use native fillets" is enabled).
* **🔀 Junction Handling:** Option to automatically ignore track junctions (T-intersections) to prevent broken connectivity.
* **🛡️ Safe Processing:**
    * Respects pad boundaries to ensure tracks aren't pulled away from component pads.
    * Offers a "create a new file" option to save the rounded design as a separate `-rounded.kicad_pcb` file, keeping your original layout intact.

## 🛠️ Installation

### Via KiCad Plugin and Content Manager (Recommended)
Add our custom repo to **the Plugin and Content Manager**, the URL is:
`https://raw.githubusercontent.com/thanhduongvs/kicad-repository/main/repository.json`

![pcm](images/pcm.png)

### Manual Installation
- Download the plugin source code as **a .zip** file.
- Locate your KiCad plugins folder:
  - **Windows:** `Documents\KiCad\9.0\plugins`
  - **Linux:** `~/.local/share/kicad/9.0/plugins`
  - **macOS:** `~/Documents/KiCad/9.0/plugins`
- Extract the archive to the KiCad plugins directory.
- Restart KiCad / PCB Editor.

## 🖥️ Usage

1.  Open your routed PCB design in **KiCad PCB Editor**.
2.  Click the **Round Tracks** icon on the toolbar.
3.  **Configure your settings:**
    * **NetClass Table:** Check the `Rounding` box for the nets you want to modify. You can double-click to edit the `Radius (mm)` and `Passes #`.
    * **create a new file:** Check this to save the result as `[boardname]-rounded.kicad_pcb`.
    * **use native fillets:** Check to generate perfect Arc objects instead of straight segments.
    * **ignore junctions:** Check to avoid rounding where 3 or more tracks meet.
4.  Click **Run**.
5.  **⚠️ Important:** Always run the Design Rules Check (DRC) after rounding tracks to ensure no clearances were violated during the geometry generation.

## 📦 Libraries Used
This project relies on several powerful open-source libraries:
- [kicad-python](https://pypi.org/project/kicad-python/): KiCad API Python Bindings.
- [PySide6](https://pypi.org/project/PySide6/): The official Python module from the Qt for Python project, used for the graphical user interface.

## 📜 License and Credits

**Acknowledgments:**
This plugin is built upon and utilizes the core track-rounding geometry algorithms from the excellent original work by **mitxela**:
👉 [https://github.com/mitxela/kicad-round-tracks](https://github.com/mitxela/kicad-round-tracks)

Plugin code is licensed under MIT, see `LICENSE` for more info.