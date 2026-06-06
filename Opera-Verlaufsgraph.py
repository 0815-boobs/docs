import psutil

print(f"{'PID':<8} | {'Lokaler Port':<15} | {'Ziel-IP:Port':<25} | {'Status'}")
print("-" * 65)

# Wir scannen alle Internetverbindungen
for conn in psutil.net_connections(kind="inet"):
    if conn.pid:
        try:
            # Wir prüfen, ob der Prozess "opera" im Namen trägt
            proc_name = psutil.Process(conn.pid).name().lower()
            if "opera" in proc_name:
                l_port = conn.laddr.port if conn.laddr else "N/A"
                
                if conn.raddr:
                    r_addr = f"{conn.raddr.ip}:{conn.raddr.port}"
                else:
                    r_addr = "Wartet (LISTEN)"
                
                print(f"{conn.pid:<8} | {l_port:<15} | {r_addr:<25} | {conn.status}")
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue