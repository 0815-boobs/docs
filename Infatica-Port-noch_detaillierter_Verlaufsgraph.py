from collections import Counter, defaultdict
import ipaddress
import os
import geoip2.database
import matplotlib.pyplot as plt
import psutil

# Name der heruntergeladenen MaxMind-Datenbankdatei
DB_FILE = "GeoLite2-City.mmdb"


def get_network_and_geo_data():
    app_protocols = defaultdict(lambda: {"TCP": 0, "UDP": 0})
    countries = []

    # Prüfen, ob die Datenbankdatei existiert
    if not os.path.exists(DB_FILE):
        print(f"WARNUNG: '{DB_FILE}' nicht im Skript-Ordner gefunden!")
        print("Der Geo-IP-Graph wird leer bleiben.")
        db_exists = False
    else:
        db_exists = True
        # Wir öffnen die Datenbank einmal für den gesamten Scan
        reader = geoip2.database.Reader(DB_FILE)

    def is_local_address(ip_str):
        try:
            addr = ipaddress.ip_address(ip_str)
            return addr.is_private or addr.is_loopback or addr.is_link_local
        except ValueError:
            return False

    for conn in psutil.net_connections(kind="inet"):
        if conn.status not in ["ESTABLISHED", "LISTEN"]:
            continue

        # 1. Prozessname ermitteln
        try:
            proc_name = (
                psutil.Process(conn.pid).name() if conn.pid else "System"
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            proc_name = "Unbekannt"

        # 2. Netzwerkebene (TCP vs UDP)
        proto = "TCP" if conn.type == 1 else "UDP"
        app_protocols[proc_name][proto] += 1

        # 3. Geo-IP-Mapping mit geoip2
        if db_exists and conn.status == "ESTABLISHED" and conn.raddr:
            remote_ip: str = conn.raddr.ip

            # Lokale IPs ignorieren
            if is_local_address(remote_ip):
                countries.append("Lokal (Heimnetz)")
                continue

            try:
                # Schnelle lokale Abfrage in der MaxMind-Datei
                response = reader.city(remote_ip)
                if response.country.name:
                    countries.append(response.country.name)
                else:
                    countries.append("Unbekannt")
            except Exception:
                # Falls die IP nicht in der DB gefunden wird
                countries.append("Unbekannt")

    if db_exists:
        reader.close()  # Datenbank sauber schließen

    return app_protocols, Counter(countries)


def plot_soc_dashboard():
    print("Scanne Netzwerk und lese Geo-IP-Datenbank aus...\n")
    app_protocols, country_counts = get_network_and_geo_data()

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8))
    fig.suptitle(
        "Erweiterte Netzwerk- & Geo-Analyse (via GeoIP2)",
        fontsize=14,
        fontweight="bold",
    )

    # --- OBERES DIAGRAMM: NETZWERKEBENEN ---
    sorted_apps = sorted(
        app_protocols.items(),
        key=lambda item: item[1]["TCP"] + item[1]["UDP"],
        reverse=True,
    )[:6]

    app_names = [item[0] for item in sorted_apps]
    tcp_vals = [item[1]["TCP"] for item in sorted_apps]
    udp_vals = [item[1]["UDP"] for item in sorted_apps]

    ax1.bar(app_names, tcp_vals, label="TCP", color="#3498db", width=0.4)
    ax1.bar(
        app_names,
        udp_vals,
        bottom=tcp_vals,
        label="UDP",
        color="#e67e22",
        width=0.4,
    )

    ax1.set_ylabel("Anzahl Verbindungen")
    ax1.set_title("Verteilung nach Netzwerkprotokoll (TCP vs. UDP)")
    ax1.legend(loc="upper right")
    ax1.grid(axis="y", linestyle="--", alpha=0.5)

    # --- UNTERES DIAGRAMM: GEO-IP-MAPPING ---
    if country_counts:
        sorted_countries = dict(
            sorted(country_counts.items(), key=lambda item: item[1], reverse=True)
        )
        c_labels = list(sorted_countries.keys())[:8]
        c_values = list(sorted_countries.values())[:8]

        ax2.bar(c_labels, c_values, color="#2ecc71", width=0.4)
        ax2.set_ylabel("Anzahl Verbindungen")
        ax2.set_title("Geografisches Ziel der aktiven Verbindungen (MaxMind)")
        ax2.grid(axis="y", linestyle="--", alpha=0.5)
    else:
        ax2.text(
            0.5,
            0.5,
            "Keine aktiven Internetverbindungen oder DB fehlt.",
            ha="center",
            va="center",
        )

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_soc_dashboard()