import socket
import psutil

# Tabellenkopf mit allen gewünschten Spalten
print(
    f"{'PID':<6} | {'Lokal':<6} | {'Ziel':<6} | {'Status':<12} | {'Pfad & Startparameter'}"
)
print("-" * 110)

for conn in psutil.net_connections(kind="inet"):
    if conn.pid:
        try:
            proc = psutil.Process(conn.pid)
            proc_name = proc.name().lower()

            # Wir filtern nach Opera
            if "opera" in proc_name:
                # 1. Lokaler Port
                l_port = (
                    str(conn.laddr.port) if conn.laddr.port else "N/A"
                )

                # 2. Ziel-Dienst auflösen
                if conn.raddr:
                    try:
                        service_name = socket.getservbyport(
                            conn.raddr.port, "tcp"
                        )
                    except (socket.error, OverflowError):
                        service_name = str(conn.raddr.port)
                else:
                    service_name = "-"

                status = conn.status

                # 3. Textuelle Details (Startparameter) auslesen
                try:
                    cmd_line = " ".join(proc.cmdline())
                except psutil.AccessDenied:
                    cmd_line = "[Keine Rechte zum Lesen der Befehlszeile]"

                # Wir kürzen extrem lange Befehlszeilen für eine saubere Tabellenoptik
                display_cmd = (
                    cmd_line[:255] + "..." if len(cmd_line) > 255 else cmd_line
                )

                # Ausgabe der Zeile
                print(
                    f"{conn.pid:<6} | {l_port:<6} | {service_name:<6} | {status:<12} | {display_cmd}"
                )

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue