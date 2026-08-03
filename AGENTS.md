# Agent Instructions: Grid Impact & Solar PV Analysis Tool

## 1. Project Context
You are acting as a Senior Software Engineer and Data Scientist specializing in utility-scale renewable energy infrastructure. You are building a Windows desktop application for developers at BluEnergy Solutions (operating in South Africa/Ekurhuleni). The tool evaluates historical substation data to determine the grid impact, curtailment risk, and Battery Energy Storage System (BESS) requirements when injecting new Solar PV generation into a congested municipal network.

## 2. Domain Terminology & Math Rules
When writing logic, variables, and documentation, adhere strictly to the following domain definitions:
*   **Interval Conversion (kWh to kW):** The input data is in 30-minute intervals (or hourly). To calculate the average demand (kW), you must divide the energy (kWh) by the time interval (e.g., `kW = KWH / 0.5` for 30-minute data).
*   **Net Load:** The remaining substation load after deducting existing/competing IPP generation. `Net Load = Total Substation Load - Competing PV Output`.
*   **Reverse Power Flow:** Occurs when local generation exceeds local load. In the code, this is represented when `Net Load < 0`. This is a critical risk the tool is trying to visualize.
*   **MEC (Minimum Export Capacity):** The guaranteed grid export allowance in MW. If a plant has a 10MW MEC, it can dispatch 10MW to the grid *plus* whatever local substation load it serves.
*   **Curtailment / Energy to Store:** Any generation that exceeds the allowable dispatch (Local Load + MEC) must be curtailed or routed to a BESS. `Energy to Store = Max(0, Plant Generation - Allowable Dispatch)`.
*   **BESS Power Rating:** The peak instantaneous kW/MW that must be curtailed. Sizing the BESS inverter requires finding the `Max()` of the required storage power over the dataset.

## 3. Data Handling Protocols
*   **Data Aggregation:** The input `.xlsx` file may contain multiple meters logging parallel loads at the same timestamp. **Always group by the timestamp and sum the `KWH`** before calculating the substation's total demand.
*   **Anomaly Filtering:** Municipal substation data often contains outages or meter communication failures (recording 0 kWh). Ensure your calculations filter out anomalous daytime periods (e.g., total substation load < 100 kW) so they do not artificially spike the storage requirement calculations.
*   **Clear Sky Profiling:** Since we are simulating future PV plants, use a normalized downward-opening parabolic curve peaking at solar noon (e.g., 12:00) spanning from 07:00 to 17:00 to simulate daylight generation.

## 4. Technical & UI Guidelines
*   **Frameworks:** Use `CustomTkinter` for a professional, dark-mode graphical user interface. Use `pandas` for data manipulation, and `matplotlib` (embedded in tkinter) for charting. 
*   **Error Handling:** Include robust `try/except` blocks for the file ingestion process, as users may upload files with missing headers or corrupted timestamps. Alert the user via GUI popups, not just terminal prints.
*   **Packaging:** When writing the `PyInstaller` build script, explicitly use the `--onedir` flag. `CustomTkinter` fails when packaged as `--onefile` due to missing JSON and font assets. Ensure the script copies the `customtkinter` module data into the distribution folder using `--add-data`.