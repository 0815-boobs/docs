from collections import Counter
import matplotlib.pyplot as plt
import psutil

# Bekannte Ports und Namen, die mit Infatica assoziiert werden
INFATICA_PORT_RANGE = range(10000, 11000)
SUSPICIOUS_PORTS = [4444]
INFATICA_PROCESS_NAMES = [
    "infatica-service-app.exe",
    "infatica",
    "infaticaservice",
]


def scan_infatica_indicators():
    found_connections = []

    # Wir scannen alle Internet-Verbindungen (IPv4 und IPv6)
    for conn in psutil.net_connections(kind="inet"):
        # Wir suchen nach den spezifischen Ports
        r_port = conn.raddr.port if conn.raddr else 0
        l_port = conn.laddr.port if conn.laddr else 0

        # Prozessnamen ermitteln
        proc_name = "Unbekannt"
        if conn.pid:
            try:
                proc_name = psutil.Process(conn.pid).name()
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                continue

        # Prüfung 1: Ist der Prozessname verdächtig?
        is_infatica_proc = any(
            name in proc_name.lower() for name in INFATICA_PROCESS_NAMES
        )

        # Prüfung 2: Werden die typischen Infatica-Ports genutzt?
        is_infatica_port = (
            r_port in INFATICA_PORT_RANGE
            or l_port in INFATICA_PORT_RANGE
            or r_port in SUSPICIOUS_PORTS
            or l_port in SUSPICIOUS_PORTS
        )

        if is_infatica_proc or is_infatica_port:
            found_connections.append(
                f"{proc_name}\n(Port {r_port if r_port != 0 else l_port})"
            )

    return Counter(found_connections)


def plot_infatica_scan():
    # Admin-Hinweis
    print(
        "TIPP: Führe dieses Skript als Administrator aus, damit alle Prozesse erfasst werden!\n"
    )

    data = scan_infatica_indicators()

    fig, ax = plt.subplots(figsize=(10, 5))

    if not data:
        # Falls nichts gefunden wurde, zeigen wir ein grünes "Alles sauber"-Diagramm
        ax.text(
            0.5,
            0.5,
            "Keine aktiven Infatica-Prozesse oder\ntypischen Port-Verbindungen gefunden!",
            ha="center",
            va="center",
            fontsize=14,
            color="#27ae60",
            fontweight="bold",
        )
        ax.set_axis_off()
        ax.set_title("Infatica-Sicherheits-Scan", fontsize=14, fontweight="bold")
    else:
        # Falls etwas gefunden wurde, zeichnen wir ein rotes Warn-Diagramm
        labels = list(data.keys())
        values = list(data.values())

        bars = ax.bar(labels, values, color="#e74c3c", width=0.4)

        # Werte über die Balken schreiben
        for bar in bars:
            yval = bar.get_height()
            ax.text(
                bar.get_x() + bar.get_width() / 2,
                yval + 0.1,
                int(yval),
                ha="center",
                va="bottom",
                fontweight="bold",
            )

        ax.set_ylabel("Anzahl aktiver Verbindungen")
        ax.set_title(
            "⚠️ Gefundene Infatica-Indikatoren auf dem System",
            color="#c0392b",
            fontsize=14,
            fontweight="bold",
        )
        ax.grid(axis="y", linestyle="--", alpha=0.5)

        # Skala anpassen
        ax.set_ylim(0, max(values) + 1)

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_infatica_scan()