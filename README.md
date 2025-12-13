# Project 003: Land Power & Infrastructure Moat
### An Agent-Based Strategic Simulator for Python & MBA

> **"Who rules East Europe commands the Heartland; who rules the Heartland commands the World-Island; who rules the World-Island commands the world."**
> — Halford Mackinder, 1904

---

## Introduction

**Project 003 (P003)** is the third flagship simulator from the **Python Strategic Lab**.

In the first half of the internet era, businesses grew accustomed to **"Sea Power Thinking"**: light assets, rapid connections, and "Traffic is King." But in the second half, why did companies like **JD.com**—which spent 10 years building heavy warehouses—build an unassailable moat? Why does **ByteDance** produce hit apps like a factory using its powerful "Middle Platform"?

This project uses **Agent-Based Modeling (ABM)** with Python to dynamically simulate how **"Land Power"** overtakes **"Sea Power"** through **Infrastructure Construction** in a long-term strategic game.

## Core Logic & Business Mapping

The model constructs a grid world containing a **Heartland** and a **Rimland**, where two opposing forces compete:

| Force | Historical Archetype | Business Mapping | Core Characteristics |
| :--- | :--- | :--- | :--- |
| **Red (Land Power)** | Russia / Germany | **JD.com / Amazon** | **Heavy Assets**. Extremely slow start due to negative cash flow from `Build Railway` (CAPEX). However, once the network is formed, marginal transport costs approach zero. |
| **Blue (Sea Power)** | UK / USA | **Alibaba / Pinduoduo (Early)** | **Light Assets**. Rapid start by leveraging existing edge networks (Rimland). However, penetrating the "Deep Water Zone" (Inland) incurs prohibitively high costs due to lack of owned infrastructure. |

### Key Variable: Rail Efficiency
This parameter simulates the technological leap from "Horse Carriages" to "High-Speed Rail." When `efficiency > 2.0`, land transport costs drop below sea transport costs, triggering the strategic advantage of **"Interior Lines."**

## Demo

*(Please save your simulation screenshot as `images/demo.png` and it will appear here)*

![Demo Screenshot](image/demo.png)

> **Visual Highlight**: Observe the spreading dark brown lines (railways). This represents the physical infrastructure moat and the geometric basis of "Interior Lines."

## Quick Start

### 1. Prerequisites
Ensure you have Python 3.8+ installed. You need to install the following dependencies:
* streamlit
* mesa==2.2.1
* pandas
* numpy
* matplotlib

You can install them via the provided requirements file:

```bash
pip install -r requirements.txt
2. Run the Simulator
Navigate to the project directory and run:

Bash

streamlit run p003_landpower.py
3. Interaction
Adjust Parameters: Use the sidebar to tweak Rail Tech and CAPEX (Initial Investment).

Observe the Curve: Watch the Red line's "J-Curve" growth to understand the strategic value of delayed gratification.

MBA Business Insights
This simulator is not just a coding demo; it explains profound business strategy principles:

The J-Curve: Explains why heavy-asset models must endure a "Valley of Death" (early losses) to achieve exponential growth later.

Infrastructure Moat: When competitors are still bargaining over fulfillment costs per order, your owned network allows for a "Dimensional Strike" with superior efficiency.

Middle Platform as Interior Lines: A corporate "Middle Platform" is essentially a digital railway network. It allows companies to deploy resources (data/tech) to any business frontline instantly, achieving "Local Superiority."

Project Structure
p003_landpower.py: Core Source Code (Streamlit + Mesa)

requirements.txt: Project Dependencies

README.md: Documentation

images/: Folder for demo images

About Python Strategic Lab
We are an open-source initiative dedicated to refactoring Business Strategy Education using Computational Simulation. Our goal is to build 100 classic historical and business game theory models.

Code is Strategy.


License: MIT | Created by Python Strategic Lab
