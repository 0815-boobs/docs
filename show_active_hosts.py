#!/usr/bin/env python3
import subprocess
import socket
import re

def safe_run(cmd):
    """Run command safely with encoding handling"""
    try:
        result = subprocess.run(cmd, capture_output=True, text=True,
                              encoding='utf-8', errors='replace', timeout=10)
        return result.stdout
    except Exception as e:
        return f"Error: {e}"

def get_local_ip():
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_DGRAM)
        s.connect(("8.8.8.8", 80))
        ip = s.getsockname()[0]
        s.close()
        return ip
    except:
        return "127.0.0.1"

print("=" * 70)
print("AKTIVE HOSTS - NETZWERK UEBERSICHT")
print("=" * 70)

local_ip = get_local_ip()
print(f"\nLokale IP: {local_ip}")

# Gateway
print("\n" + "=" * 70)
print("STANDARD GATEWAY")
print("=" * 70)
ipconfig = safe_run(['ipconfig'])
for line in ipconfig.split('\n'):
    if 'Default Gateway' in line or 'Standardgateway' in line:
        print(line.strip())

# ARP Table
print("\n" + "=" * 70)
print("ARP-TABELLE (Bekannte Hosts)")
print("=" * 70)
arp = safe_run(['arp', '-a'])
arp_entries = {}
for line in arp.split('\n'):
    if '.' in line and '-' in line:
        parts = line.split()
        if len(parts) >= 2 and re.match(r'\d+\.\d+\.\d+\.\d+', parts[0]):
            ip = parts[0].strip()
            mac = parts[1].strip()
            arp_entries[ip] = mac
            try:
                hostname = socket.gethostbyaddr(ip)[0]
            except:
                hostname = "Unknown"
            print(f"IP: {ip:15} MAC: {mac:17} Host: {hostname}")

if not arp_entries:
    print("Keine Eintraege gefunden")

# Active Connections
print("\n" + "=" * 70)
print("AKTIVE VERBINDUNGEN (netstat)")
print("=" * 70)
netstat = safe_run(['netstat', '-n'])
active_ips = set()
for line in netstat.split('\n'):
    parts = line.split()
    for part in parts:
        if re.match(r'\d+\.\d+\.\d+\.\d+', part):
            ip = part.split(':')[0]
            if ip not in ('0.0.0.0', '127.0.0.1', '::1'):
                active_ips.add(ip)

for ip in sorted(active_ips):
    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except:
        hostname = "Unknown"
    print(f"{ip:15} - {hostname}")

# Summary
print("\n" + "=" * 70)
print("ZUSAMMENFASSUNG")
print("=" * 70)
all_hosts = set(arp_entries.keys()) | active_ips
print(f"Insgesamt gefundene Hosts: {len(all_hosts)}")
for ip in sorted(all_hosts):
    try:
        hostname = socket.gethostbyaddr(ip)[0]
    except:
        hostname = "Unknown"
    in_arp = "ARP" if ip in arp_entries else ""
    in_conn = "CONN" if ip in active_ips else ""
    status = f"[{in_arp} {in_conn}]".replace("  ", " ").strip()
    print(f"{ip:15} - {hostname:30} {status}")

print("\n" + "=" * 70)
print("NETZWERK ADAPTER")
print("=" * 70)
adapters = safe_run(['ipconfig', '/all'])
print(adapters[:2000])
