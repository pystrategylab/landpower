# P003: Land Power & The Infrastructure Moat

[![PHSL Series](https://img.shields.io/badge/PHSL_Series-P003-1f4e5f.svg)](https://www.pystrategylab.com/freehistorysimulator)
[![Python](https://img.shields.io/badge/Python-3.9%2B-blue.svg)](requirements.txt)
[![Framework](https://img.shields.io/badge/Mesa_2.2.1_%7C_Streamlit-FF4B4B.svg)](requirements.txt)
[![License: MIT](https://img.shields.io/badge/License-MIT-green.svg)](https://opensource.org/licenses/MIT)

**An Agent-Based Modeling (ABM) sandbox translating Halford Mackinder's *Heartland Theory* and the Trans-Siberian Railway into a quantitative simulation of heavy-asset J-curves, zero-marginal-cost logistics, and "Interior Lines."**

> *"Who rules East Europe commands the Heartland; who rules the Heartland commands the World-Island; who rules the World-Island commands the world."*  
> — Halford Mackinder, *The Geographical Pivot of History* (1904)

**Lab Portal:** [PHSL Free Historical Strategy Simulators](https://www.pystrategylab.com/freehistorysimulator)

---

## Overview

In the early growth phase of a market, **light-asset "Sea Power" strategies**—leveraging existing peripheral networks and traffic arbitrage—expand dramatically faster than heavy-asset competitors. Yet over a longer horizon, companies like **JD.com** (self-built fulfillment warehouses), **Amazon** (logistics + AWS), and **ByteDance** (shared technology middle platform) overtake agile incumbents through compounding infrastructure advantages.

**P003: Land Power** models this exact phase transition in Python using **Mesa** and **Streamlit**. On a `30×30` spatial grid partitioned into an interior **Heartland** and peripheral **Rimland**, Land Power agents endure an early CAPEX "Valley of Death" laying continuous rail networks—until declining marginal movement cost unlocks geometric **Interior Lines** superiority.

![Land Power Infrastructure Network Simulation Demo](image/demo.png)
*Continuous brown lines represent the expanding rail infrastructure network (`LineCollection`), enabling rapid radial redeployment across the Heartland while Sea Power agents remain constrained to the Rimland perimeter.*

---

## Model Mechanics

```
                  30 × 30 Spatial Grid (Heartland vs. Rimland)
┌─────────────────────────────────────────────────────────────────────────┐
│  Red Agents (Land Power · 4 center spawns · 2× CAPEX)                   │
│   ├─ Cell has NO railway ──▶ Spend 5 resources to build rail (CAPEX)    │
│   └─ Cell HAS railway    ──▶ Move at cost = 1 / rail_efficiency         │
│                                                                         │
│  Blue Agents (Sea Power · 4 corner spawns · 1× CAPEX)                   │
│   ├─ Rimland / Ocean     ──▶ Move at cost = 1 (fast peripheral growth)  │
│   └─ Inland Heartland    ──▶ Move at cost = 10 (retreats if res < 10)   │
│                                                                         │
│  Compounding Rule (Every 10 Steps):                                     │
│   Agents with resources > 120 spend 50 to spawn a new expansion unit    │
└─────────────────────────────────────────────────────────────────────────┘
```

### Core White-Box Rules (`p003_landpower.py`)

- **Geography (`TerrainCell`)**: Cells within Euclidean distance `radius = width // 2.5` of the center are classified as **Heartland**; outer cells form the **Rimland**.
- **Asymmetric Cost Physics (`EmpireAgent`)**:
  - **Land Power** pays an upfront fixed cost (`-5` resources, skipping movement for that turn) on any unbuilt cell to construct a railway. Once built, traversal cost drops to:
    $$C_{\text{land}} = \frac{1}{\text{rail\_efficiency}}$$
    When `rail_efficiency > 2.0`, inland rail movement drops below maritime Rimland movement (`C_sea = 1`), triggering the strategic crossover.
  - **Sea Power** expands immediately at low cost (`C_sea = 1`) across the Rimland, but suffers a `10×` logistics friction penalty (`C_inland = 10`) when penetrating deep inland and automatically retreats toward the coast if `resources < 10`.
- **Network Compounding**: Claiming an unowned or rival cell yields `+2` resources; every 10 steps, well-capitalized units (`resources > 120`) reinvest `50` resources to replicate.

---

## Historical × MBA Strategy Mapping

| Geopolitical Concept | Corporate Strategy Equivalent | Real-World Archetype |
| :--- | :--- | :--- |
| **Heartland vs. Rimland** | Core Deep-Water Market vs. Peripheral Traffic | Tier-1 supply chain vs. early traffic aggregation |
| **Building the Railway (`-5` CAPEX)** | Upfront Fulfillment & Data Infrastructure Burn | JD Logistics warehouses, Amazon AWS, Tesla Superchargers |
| **Rail Efficiency (`> 2.0`)** | Marginal Fulfillment Cost Collapse | Automated warehousing, algorithmic dispatch |
| **Interior Lines (Radius < Circumference)** | Shared Corporate "Middle Platform" | ByteDance's shared recommendation/monetization stack |
| **Early Deficit → Late Inflection** | The Heavy-Asset **J-Curve** ("Valley of Death") | Multi-year CAPEX investment followed by winner-take-most scale |

---

## Parameters & Suggested Experiments

| Sidebar Control | Range (Default) | Strategic Interpretation |
| :--- | :---: | :--- |
| **Rail Tech Efficiency** (`rail_efficiency`) | `0.0 – 5.0` (`2.0`) | `0.0` = pre-rail friction; `2.0` = steam rail crossover; `5.0` = high-speed rail / digital middle platform |
| **Initial Infrastructure CAPEX** (`investment`) | `20 – 300` (`150`) | Starting capital runway (`Land Power` starts with `2×`, `Sea Power` with `1×`) |
| **Simulation Steps** (`steps`) | `10 – 150` (`80`) | Time horizon required to pass the J-curve inflection point |
| **Render Interval** (`refresh_rate`) | `1 – 10` (`2`) | Frame-skipping cadence for smoother animation performance |

**Recommended Counterfactual Runs:**
1. **The Pre-Rail Columbian Era (`Rail Tech = 0.5, CAPEX = 150`)**: Land movement friction stays prohibitive; Sea Power dominates the perimeter unchallenged.
2. **Mackinder's Crossover (`Rail Tech = 2.5, CAPEX = 150, Steps = 100`)**: Watch Blue surge ahead in Steps `0–30`, then witness Red's continuous railway grid cross the J-curve inflection and overtake total territory.
3. **Underfunded Heavy-Asset Trap (`Rail Tech = 3.0, CAPEX = 30`)**: Even with superior technology, insufficient starting runway causes Land Power to stall inside the "Valley of Death" before its network reaches critical mass.

---

## Quick Start

### Prerequisites
- Python `3.9+`

### Installation & Run
```bash
git clone https://github.com/pystrategylab/landpower.git
cd landpower
pip install -r requirements.txt
streamlit run p003_landpower.py
```

### Zero-Cold-Start Web Edition (`web/` — Cloudflare Pages Ready)
A pure client-side HTML/CSS/JS edition with 1:1 algorithmic parity to the Python source code is included under `web/` (zero backend, zero cold start):
```bash
python3 -m http.server 8080 --directory web
```
Deploy directly to **Cloudflare Pages** by connecting this repository and setting **Build output directory** to `web` (leave Build command empty), or launch via the unified [PHSL Simulators Portal](https://github.com/pystrategylab/phsl-simulators).

### Project Structure
```text
landpower/
├── p003_landpower.py   # Mesa ABM model + LineCollection rail visualizer + Streamlit UI
├── image/
│   └── demo.png        # Simulation output preview
├── requirements.txt    # Python dependencies (streamlit, mesa==2.2.1, pandas, numpy, matplotlib)
├── web/                # Zero-cold-start static HTML/CSS/JS edition (Cloudflare Pages)
└── README.md           # Documentation
```

---

## PHSL Open-Source Series

Part of the **Python Historical Strategy Lab (PHSL)** computational strategy collection (*"Code is Inference. Bleed in the code, to survive in reality."*):

| Project | Repository | Historical Prototype | Strategic Theme |
| :--- | :--- | :--- | :--- |
| **P002** | [**seapower**](https://github.com/pystrategylab/seapower) | 1914 Anglo-German Naval Rivalry | Command of the Sea, Blockade & Overhead Drag |
| **P003** | [**landpower**](https://github.com/pystrategylab/landpower) *(this repo)* | 1904 Trans-Siberian Railway | Heavy-Asset J-Curve & Interior Lines |
| **P004** | [**P004-The-Moat-Trap**](https://github.com/pystrategylab/P004-The-Moat-Trap) | 1940 Maginot Line & Ardennes | Static Moat Trap & Dynamic Capabilities |
| **P005** | [**Fabianism**](https://github.com/pystrategylab/Fabianism) | Second Punic War (Fabius vs. Hannibal) | Asymmetric Attrition & Disruptive Innovation |
| **P006** | [**Gentactix**](https://github.com/pystrategylab/Gentactix) | Battle of Changping & Real GIS Maps | Multi-Model AI Wargame & Geometry Adjudication |
| **P008** | [**P008-Ming-Silver-Crisis**](https://github.com/pystrategylab/P008-Ming-Silver-Crisis) | 1627–1644 Late Ming Silver Crisis | Deflation Death Spiral & Liquidity Crunch |

---

## License

MIT License.  
Built by **Python Historical Strategy Lab (PHSL)** — [pystrategylab.com](https://www.pystrategylab.com) · [research@pystrategylab.com](mailto:research@pystrategylab.com)
