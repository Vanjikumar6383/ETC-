# 🐉 Kali Linux Implementation Guide: SecureFlow AI

This guide covers how to set up, deploy, and run the **SecureFlow AI Encrypted Traffic Classifier** in a Kali Linux environment for network security monitoring.

---

## 🛠️ 1. Environment Setup

Kali Linux comes with Python pre-installed, but you need to set up the environment and ensure **Tshark** (Wireshark's CLI) is available for high-speed packet metadata extraction.

### Step 1: Install Python Dependencies
Open your terminal in the project directory and run:
```bash
sudo apt update
sudo apt install python3-pip wireshark tshark -y
pip install -r requirements.txt
```

### Step 2: Configure Permissions (Important)
Allow your user to capture traffic without being root:
```bash
sudo dpkg-reconfigure wireshark-common
# Select 'Yes' and add your user to the group:
sudo usermod -a -G wireshark $USER
```
*Note: Restart your terminal after this step.*

---

## 🚀 2. Running the Tools

You have three primary ways to interact with the project on Kali Linux:

### A. The Kali-Style Monitor (Recommended for CLI)
Run the professional CLI monitor to watch traffic classification in real-time with Kali's signature aesthetic.
```bash
python3 secureflow-monitor.py
```

### B. The SOC Dashboard (Visual Analysis)
To view the enterprise-grade dashboard on Kali:
```bash
# Simply open index.html in Firefox
firefox index.html
```
*The dashboard will show simulated real-time data and historical alerts for forensic investigation.*

### C. Training the AI Engine
If you have new traffic datasets (CSV format) or want to retrain the model:
```bash
python3 train_model.py
```

---

## 📡 3. Live Traffic Integration (Expert Use)

To classify **Live Traffic** from your Kali network adapter (`eth0` or `wlan0`), use **Tshark** to feed metadata into the engine.

### Run a Live Capture:
```bash
tshark -i eth0 -T fields -E separator=, -e frame.len -e frame.time_delta -e ip.src -e ip.dst -e tcp.srcport -e tcp.dstport > live_flow.csv
```

### Classification Tip:
The `secureflow-monitor.py` script is currently configured to simulate flows. To bridge it to your live `live_flow.csv`, simply point the `traffic_engine.py` reader to your Tshark output file.

---

## 📂 Troubleshooting Kali-Specific Issues
- **Permission Denied**: If Tshark errors, run it with `sudo` once to verify the interface is active.
- **Library Mismatch**: If `sklearn` errors, ensure you are using a Virtual Environment (`venv`) to avoid conflicts with Kali's system libraries.
- **Display Error**: If Firefox doesn't render CSS correctly, ensure you are in the project root folder where `style.css` is located.

---

### 🛡️ Summary of SecureFlow AI on Kali:
| Component | Kali Tool / Command | Purpose |
| :--- | :--- | :--- |
| **Capture** | `tshark` | Raw packet metadata extraction |
| **Analysis** | `secureflow-monitor` | AI classification display |
| **Forensics** | `Wireshark` | Deep dive into flagged malicious flows |
| **Dashboard** | `Firefox` | Management and SOC visualization |
