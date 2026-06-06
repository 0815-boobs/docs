import socket
import psutil

print("=" * 110)
print(
    f"{'PID':<6} | {'Lokal':<6} | {'Ziel':<6} | {'Status':<12} | {'Vorschau Parameter'}"
)
print("=" * 110)

# Wir speichern die Treffer, um sie danach detailliert auszugeben
detailed_reports = []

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

                # 3. Alle Programmparameter (Befehlszeile) auslesen
                try:
                    cmd_args = proc.cmdline()
                    full_cmd = " ".join(cmd_args)
                except psutil.AccessDenied:
                    cmd_args = []
                    full_cmd = "[Zugriff verweigert]"

                # Tabellen-Vorschau (auf 50 Zeichen gekürzt)
                preview_cmd = (
                    full_cmd[:47] + "..." if len(full_cmd) > 50 else full_cmd
                )

                # Zeile in die Tabelle drucken
                print(
                    f"{conn.pid:<6} | {l_port:<6} | {service_name:<6} | {status:<12} | {preview_cmd}"
                )

                # Für den detaillierten Bericht speichern
                detailed_reports.append(
                    {
                        "pid": conn.pid,
                        "local": l_port,
                        "target": service_name,
                        "args": cmd_args,
                    }
                )

        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

# --- DETAILLIERTE AUFLISTUNG ALLER PARAMETER ---
print("\n" + "=" * 110)
print(" DETAILLIERTE PARAMETER-AUFLISTUNG DER GEFUNDENEN VERBINDUNGEN")
print("=" * 110)

if not detailed_reports:
    print("Keine aktiven Opera-Verbindungen gefunden.")
else:
    for item in detailed_reports:
        print(
            f"\n📌 PID: {item['pid']} | Lokaler Port: {item['local']} | Ziel: {item['target']}"
        )
        print("   Vollständige Parameter:")

        if not item["args"]:
            print("      [Keine Parameter lesbar oder vorhanden]")
        else:
            # Wir rücken jeden Parameter einzeln ein, damit es extrem lesbar ist
            for i, arg in enumerate(item["args"]):
                # Den eigentlichen Pfad der .exe heben wir optisch hervor
                if i == 0:
                    print(f"      Executable: {arg}")
                else:
                    print(f"      ↳ Parameter: {arg}")

print("\n" + "=" * 110)