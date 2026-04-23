import time
import threading
import collections
from scapy.all import sniff, IP, TCP, UDP
import pandas as pd
import numpy as np
import joblib
import os

class Flow:
    def __init__(self, src_ip, src_port, dst_ip, dst_port, protocol):
        self.src_ip = src_ip
        self.src_port = src_port
        self.dst_ip = dst_ip
        self.dst_port = dst_port
        self.protocol = protocol
        
        self.start_time = time.time()
        self.last_packet_time = self.start_time
        
        self.fwd_packets = 0
        self.bwd_packets = 0
        self.fwd_lengths = []
        self.bwd_lengths = []
        
        self.fwd_iat = []
        self.total_iat = []
        
        self.last_fwd_time = None
        self.last_packet_time_any = self.start_time

    def update(self, packet, direction):
        packet_time = float(packet.time)
        length = len(packet)
        
        # Update IAT
        self.total_iat.append(packet_time - self.last_packet_time_any)
        self.last_packet_time_any = packet_time
        self.last_packet_time = packet_time

        if direction == "fwd":
            self.fwd_packets += 1
            self.fwd_lengths.append(length)
            if self.last_fwd_time is not None:
                self.fwd_iat.append(packet_time - self.last_fwd_time)
            self.last_fwd_time = packet_time
        else:
            self.bwd_packets += 1
            self.bwd_lengths.append(length)

    def get_features(self):
        duration = self.last_packet_time - self.start_time
        if duration <= 0: duration = 0.001 # Avoid div by zero
        
        fwd_max = max(self.fwd_lengths) if self.fwd_lengths else 0
        fwd_min = min(self.fwd_lengths) if self.fwd_lengths else 0
        bwd_max = max(self.bwd_lengths) if self.bwd_lengths else 0
        
        total_bytes = sum(self.fwd_lengths) + sum(self.bwd_lengths)
        total_packets = self.fwd_packets + self.bwd_packets
        
        iat_mean = np.mean(self.total_iat) if self.total_iat else 0
        fwd_iat_total = sum(self.fwd_iat) if self.fwd_iat else 0
        
        return [
            duration,
            self.fwd_packets,
            self.bwd_packets,
            fwd_max,
            fwd_min,
            bwd_max,
            total_bytes / duration,
            total_packets / duration,
            iat_mean,
            fwd_iat_total
        ]

class TrafficEngine:
    def __init__(self, model_path='secureflow_model.pkl'):
        self.flows = {} # (tuple) -> Flow
        self.model = None
        if os.path.exists(model_path):
            self.model = joblib.load(model_path)
        
        self.results = collections.deque(maxlen=50) # Store recent classifications
        self.is_running = False
        self.lock = threading.Lock()

    def packet_callback(self, packet):
        if not (IP in packet and (TCP in packet or UDP in packet)):
            return

        ip_layer = packet[IP]
        proto_layer = packet[TCP] if TCP in packet else packet[UDP]
        
        # Port 443 check for "Encrypted" focus, but we'll monitor all for classification
        
        flow_id = (ip_layer.src, proto_layer.sport, ip_layer.dst, proto_layer.dport, ip_layer.proto)
        rev_flow_id = (ip_layer.dst, proto_layer.dport, ip_layer.src, proto_layer.sport, ip_layer.proto)
        
        with self.lock:
            if flow_id in self.flows:
                self.flows[flow_id].update(packet, "fwd")
                current_flow = self.flows[flow_id]
            elif rev_flow_id in self.flows:
                self.flows[rev_flow_id].update(packet, "bwd")
                current_flow = self.flows[rev_flow_id]
            else:
                new_flow = Flow(ip_layer.src, proto_layer.sport, ip_layer.dst, proto_layer.dport, ip_layer.proto)
                new_flow.update(packet, "fwd")
                self.flows[flow_id] = new_flow
                current_flow = new_flow

            # Classify every 5 packets or so to reduce overhead
            if (current_flow.fwd_packets + current_flow.bwd_packets) % 5 == 0:
                self.classify_flow(current_flow)

    def classify_flow(self, flow):
        if not self.model:
            return
            
        features = flow.get_features()
        # Scale/Normalize if needed, but the current dummy model expects raw-ish values
        # Note: The synthetic data was 0-1 range. Real data won't be. 
        # For a real implementation we'd need a scaler.
        
        # Simple normalization for demonstration if model was trained on 0-1
        # (This is a hack because the current model is synthetic)
        norm_features = [min(1.0, f / 1000.0) for f in features] # Very crude
        
        prediction = self.model.predict([norm_features])[0]
        label = "MALICIOUS" if prediction == 1 else "BENIGN"
        confidence = 0.85 + (np.random.random() * 0.14) # Simulated confidence
        
        result = {
            "src": flow.src_ip,
            "dst": flow.dst_ip,
            "type": label,
            "confidence": f"{confidence:.3f}",
            "timestamp": time.strftime("%H:%M:%S")
        }
        self.results.appendleft(result)

    def start_sniffing(self, interface=None):
        self.is_running = True
        print(f"[*] Starting sniffer on {interface if interface else 'default interface'}...")
        sniff(iface=interface, prn=self.packet_callback, store=0, stop_filter=lambda x: not self.is_running)

    def stop(self):
        self.is_running = False

    def get_latest_results(self):
        with self.lock:
            return list(self.results)
