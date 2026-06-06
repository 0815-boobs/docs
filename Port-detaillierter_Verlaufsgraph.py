import matplotlib.pyplot as plt
import psutil


def get_ultra_detailed_ports():
    connections_data = []

    # Wir rufen alle aktiven IPv4-Verbindungen ab
    for conn in psutil.net_connections(kind="inet4"):
        # Wir filtern nach echten Verbindungen ins Internet oder lauschenden Ports
        if conn.status in ["ESTABLISHED", "LISTEN", "TIME_WAIT"]:
            # Lokale Daten
            l_ip, l_port = conn.laddr
            # Remote Daten (kann bei LISTEN leer sein)
            r_ip, r_port = (
                conn.raddr if conn.raddr else ("0.0.0.0", 0)
            )

            # Prozessnamen holen
            try:
                proc_name = (
                    psutil.Process(conn.pid).name()
                    if conn.pid
                    else "System"
                )
            except (psutil.NoSuchProcess, psutil.AccessDenied):
                proc_name = "Unbekannt"

            connections_data.append(
                {
                    "protocol": "TCP" if conn.type == 1 else "UDP",
                    "local_port": l_port,
                    "remote_port": r_port,
                    "status": conn.status,
                    "process": proc_name,
                }
            )

    return connections_data


def plot_port_matrix():
    data = get_ultra_detailed_ports()

    if not data:
        print("Keine aktiven Verbindungen gefunden.")
        return

    # Wir filtern Verbindungen heraus, die keinen Remote-Port haben (Status LISTEN)
    # um das Diagramm auf echte Internet-Interaktionen zu fokussieren.
    active_conns = [d for d in data if d["remote_port"] != 0]

    local_ports = [d["local_port"] for d in active_conns]
    remote_ports = [d["remote_port"] for d in active_conns]
    labels = [f"{d['process']} ({d['protocol']})" for d in active_conns]

    fig, ax = plt.subplots(figsize=(12, 7))

    # Wir zeichnen die Punkte. Die Größe (s) und Farbe (c) machen es übersichtlich.
    scatter = ax.scatter(
        remote_ports,
        local_ports,
        s=100,
        c="#8e44ad",
        alpha=0.7,
        edgecolors="black",
    )

    # Jeden Punkt im Diagramm mit dem Programmnamen beschriften
    for i, label in enumerate(labels):
        ax.annotate(
            label,
            (remote_ports[i], local_ports[i]),
            xytext=(5, 5),
            textcoords="offset points",
            fontsize=8,
        )

    # Bekannte Standard-Ports auf der X-Achse markieren, falls vorhanden
    ax.axvline(x=443, color="red", linestyle="--", alpha=0.3, label="HTTPS (443)")
    ax.axvline(x=80, color="blue", linestyle="--", alpha=0.3, label="HTTP (80)")

    ax.set_xlabel("Ziel-Port auf dem Server im Internet (Remote Port)")
    ax.set_ylabel("Ausgangs-Port auf deinem Laptop (Local Port)")
    ax.set_title(
        "Detaillierte Windows Port-Interaktions-Matrix",
        fontsize=14,
        fontweight="bold",
    )
    ax.grid(True, linestyle=":", alpha=0.6)
    ax.legend(loc="upper right")

    plt.tight_layout()
    plt.show()


if __name__ == "__main__":
    plot_port_matrix()
