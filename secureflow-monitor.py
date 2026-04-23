import sys
import time
import os
import threading
import webbrowser
import warnings
from datetime import datetime
from flask import Flask, jsonify
from flask_cors import CORS
from traffic_engine import TrafficEngine

# Mute sklearn warnings for clean CLI output
warnings.filterwarnings("ignore", category=UserWarning)

app = Flask(__name__)
CORS(app)
engine = TrafficEngine()

# ANSI Color Codes for SOC CLI
class Colors:
    BLUE = '\033[94m'
    CYAN = '\033[96m'
    GREEN = '\033[92m'
    YELLOW = '\033[93m'
    RED = '\033[91m'
    BOLD = '\033[1m'
    UNDERLINE = '\033[4m'
    END = '\033[0m'

@app.route('/api/traffic')
def get_traffic():
    return jsonify(engine.get_latest_results())

@app.route('/api/stats')
def get_stats():
    results = engine.get_latest_results()
    malicious = len([r for r in results if r['type'] == 'MALICIOUS'])
    return jsonify({
        "total_flows": len(engine.flows),
        "threat_count": malicious,
        "active_interceptors": 1
    })

def print_banner():
    banner = rf"""
{Colors.CYAN}{Colors.BOLD}
   ┏┓                          ┏━┓┓ 
   ┗┓┏┓┏┓┓┏┳┓┏┓┏━━┓┏┓┓┏   ┏┓┓  ┣━┃┃ 
   ┗┛┗ ┗┛┗┻┛┗┗ ┗  ┗┛┗┗┻   ┗┻┗  ┻ ┻┗ 
{Colors.END}
{Colors.YELLOW}   [ SOC COMMAND CENTER | v1.6.0-LATEST ]{Colors.END}
{Colors.BLUE}   [ Engine: Neural-RF | Interface: Live-Capture ]{Colors.END}
"""
    print(banner)

def launch_gui():
    path = os.path.abspath("index.html")
    url = f"file://{path}"
    print(f"{Colors.GREEN}[+] Initializing SOC Dashboard Interface...{Colors.END}")
    time.sleep(1)
    print(f"{Colors.GREEN}[+] Launching SecureFlow AI Command Center at: {Colors.UNDERLINE}{url}{Colors.END}")
    webbrowser.open(url)

def start_backend():
    # Run Flask in a separate thread
    app.run(port=5000, debug=False, use_reloader=False)

def monitor_lifecycle():
    model_path = 'secureflow_model.pkl'
    
    os.system('cls' if os.name == 'nt' else 'clear')
    print_banner()
    
    print(f"{Colors.BOLD}[*] System Pre-flight Check...{Colors.END}")
    time.sleep(0.5)
    
    if not os.path.exists(model_path):
        print(f"{Colors.RED}[!] CRITICAL: AI Model 'secureflow_model.pkl' not detected.{Colors.END}")
        print(f"{Colors.YELLOW}[i] Please run 'python train_model.py' first.{Colors.END}")
        sys.exit(1)
    
    print(f"{Colors.GREEN}[+] AI Neural Core: LOADED{Colors.END}")
    print(f"{Colors.GREEN}[+] Traffic Interceptor: INITIALIZING SCAPY...{Colors.END}")
    
    # Start Sniffing in background
    sniff_thread = threading.Thread(target=engine.start_sniffing, daemon=True)
    sniff_thread.start()
    
    # Start Flask API in background
    api_thread = threading.Thread(target=start_backend, daemon=True)
    api_thread.start()
    
    print(f"{Colors.GREEN}[+] API Service: RUNNING ON PORT 5000{Colors.END}")
    time.sleep(0.5)
    print(f"\n{Colors.BOLD}Starting SecureFlow AI Service Loop...{Colors.END}")
    
    launch_gui()
    
    print(f"\n{Colors.BLUE}[*] SOC Backend is running. Monitoring real network traffic...{Colors.END}")
    print(f"{Colors.BLUE}[*] Press Ctrl+C to stop services.{Colors.END}")
    
    try:
        while True:
            ts = datetime.now().strftime("%H:%M:%S")
            active_flows = len(engine.flows)
            print(f"\r[{ts}] [SCAN] Active Flows: {active_flows} | Intercepting Live Traffic...", end="")
            time.sleep(2)
    except KeyboardInterrupt:
        print(f"\n\n{Colors.YELLOW}[!] SOC System Shutdown Initiated...{Colors.END}")
        engine.stop()
        print(f"{Colors.YELLOW}[!] All interceptors detached.{Colors.END}")
        sys.exit(0)

if __name__ == "__main__":
    monitor_lifecycle()

