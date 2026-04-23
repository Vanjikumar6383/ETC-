# 🚀 Execution Guide: SecureFlow AI

To execute and interact with the **AI-Driven Encrypted Traffic Classifier**, follow the steps below. The system now supports **Real-Time Network Scanning**.

---

## 🛡️ 1. Real-Time Network Scan (Live Interception)
The system now uses **Scapy** and a **Flask Backend** to capture real traffic from your network interface and classify it in real-time.

### 📋 Prerequisites (Windows)
1.  **Install Npcap**: To capture packets on Windows, you **MUST** install [Npcap](https://npcap.com/dist/npcap-1.78.exe). 
    *   *Select "Install Npcap in WinPcap API-compatible Mode" during installation.*
2.  **Admin Privileges**: The monitor script must be run in a terminal with **Administrator** rights to access the network card.

### ⚙️ Running the Monitor
1.  Open **PowerShell/CMD as Administrator**.
2.  Navigate to the project folder.
3.  Run the system:
    ```powershell
    python secureflow-monitor.py
    ```
4.  The system will:
    *   Initialize the AI Neural Core.
    *   Start the Packet Interception engine.
    *   Launch the Flask API on port 5000.
    *   Automatically open the **SOC Dashboard** in your browser.

---

## 🎨 2. Interacting with the SOC Dashboard
The dashboard displays the real-time classification of your network flows.

1.  **Total Flows**: Counter showing every flow detected by the sniffer.
2.  **Threat Count**: Flows classified as "MALICIOUS" by the AI.
3.  **Live Traffic Table**: Displays the Source IP, Traffic Type, and AI Confidence Score for the latest results.
4.  **Terminal Log**: View system status and critical alerts (e.g., "ALERT: Threat detected from...").

---

## 🧠 3. Improving the AI Accuracy
If you want to re-train the model with different characteristics:

1.  Open a terminal and run:
    ```powershell
    python train_model.py
    ```
2.  This will regenerate `secureflow_model.pkl` with the updated training logic.

---

## 📂 Project Structure Overview
-   **`secureflow-monitor.py`**: The main entry point (Backend API + GUI Loader).
-   **`traffic_engine.py`**: The "Heart" of the system. Handles raw packet sniffing and feature extraction.
-   **`index.html` / `main.js`**: The professional SOC frontend.
-   **`train_model.py`**: The machine learning training script.
-   **`secureflow_model.pkl`**: The AI weights file.

> [!IMPORTANT]
> If you see a warning `No libpcap provider available`, it means Npcap is missing. The scanner will not detect traffic until Npcap is installed.
