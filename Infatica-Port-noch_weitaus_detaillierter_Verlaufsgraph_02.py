from collections import Counter, defaultdict
import os
# import geoip2.database
import matplotlib.pyplot as plt
import psutil

# Name der heruntergeladenen MaxMind-Datenbankdatei
DB_FILE = "GeoLite2-City.mmdb"
# Typische Ports, auf denen Proxy-Hintergrunddienste lauschen
PEER_SUSPICIOUS_PORTS = range(10000, 11000)


def get_network_and_geo_data():
    app_protocols = defaultdict(lambda: {"TCP": 0, "UDP": 0})
    countries = []
    peer_detected = False

    if not os.path.exists(DB_FILE):
        db_exists = False
    else:
        db_exists = True
        reader = geoip2.database.Reader(DB_FILE)

    for conn in psutil.net_connections(kind="inet"):
        if conn.status not in ["ESTABLISHED", "LISTEN"]:
            continue

        # Peer-Check: Lauscht ein Prozess auf einem verdächtigen Port?
        l_port = conn.laddr.port if conn.laddr else 0
        if conn.status == "LISTEN" and (
            l_port in PEER_SUSPICIOUS_PORTS or l_port == 4444
        ):
            peer_detected = True

        # Prozessname ermitteln
        try:
            proc_name = (
                psutil.Process(conn.pid).name() if conn.pid else "System"
            )
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            proc_name = "Unbekannt"

        # Netzwerkebene (TCP vs UDP)
        proto = "TCP" if conn.type == 1 else "UDP"
        app_protocols[proc_name][proto] += 1

        # Geo-IP-Mapping
        if db_exists and conn.status == "ESTABLISHED" and conn.raddr:
            remote_ip = conn.raddr.ip
            if remote_ip.startswith(("127.", "192.168.", "10.", "172.")):
                countries.append("Lokal (Heimnetz)")
                continue

            try:
                response = reader.city(remote_ip)
                if response.country.name:
                    countries.append(response.country.name)
                else:
                    countries.append("Unbekannt")
            except Exception:
                countries.append("Unbekannt")

    if db_exists:
        reader.close()

    return app_protocols, Counter(countries), peer_detected


def plot_soc_dashboard():
    print("Führe forensischen Netzwerk-Scan durch...\n")
    app_protocols, country_counts, peer_detected = (
        get_network_and_geo_data()
    )

    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(11, 8))
    fig.suptitle(
        "Erweiterte Netzwerk- & Geo-Analyse mit Peer-Erkennung",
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

    # Balken zeichnen
    bars_tcp = ax1.bar(
        app_names, tcp_vals, label="TCP", color="#3498db", width=0.5
    )
    bars_udp = ax1.bar(
        app_names,
        udp_vals,
        bottom=tcp_vals,
        label="UDP",
        color="#e67e22",
        width=0.5,
    )

    # Zahlen IN die TCP-Balken schreiben
    for bar in bars_tcp:
        yval = bar.get_height()
        if yval > 0:  # Nur anzeigen, wenn der Wert größer als 0 ist
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                yval / 2,  # Genau in die Mitte des Balkens
                int(yval),
                ha="center",
                va="center",
                color="white",
                fontweight="bold",
            )

    # Zahlen IN die UDP-Balken schreiben
    for i, bar in enumerate(bars_udp):
        yval = bar.get_height()
        if yval > 0:
            # Da die UDP-Balken oben aufsitzen, müssen wir die TCP-Höhe dazurechnen
            base_height = tcp_vals[i]
            ax1.text(
                bar.get_x() + bar.get_width() / 2,
                base_height + (yval / 2),
                int(yval),
                ha="center",
                va="center",
                color="white",
                fontweight="bold",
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

        bars_geo = ax2.bar(c_labels, c_values, color="#2ecc71", width=0.5)

        # Zahlen IN die Geo-Balken schreiben
        for bar in bars_geo:
            yval = bar.get_height()
            if yval > 0:
                ax2.text(
                    bar.get_x() + bar.get_width() / 2,
                    yval / 2,
                    int(yval),
                    ha="center",
                    va="center",
                    color="white",
                    fontweight="bold",
                )

        ax2.set_ylabel("Anzahl Verbindungen")

        if peer_detected:
            ax2.set_title(
                "⚠️ ACHTUNG: Laptop agiert möglicherweise als Proxy-Peer! (Auffällige LISTEN-Ports)",
                color="#c0392b",
                fontweight="bold",
            )
        else:
            ax2.set_title(
                "Geografisches Ziel der aktiven Verbindungen (Keine Peer-Auffälligkeiten)",
                color="#27ae60",
            )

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