from collections import deque
import GPUtil
import matplotlib.pyplot as plt
import psutil


def plot_complete_dashboard(max_points=20):
    plt.ion()

    # Speicher für alle drei Datenströme
    ram_history = deque([0] * max_points, maxlen=max_points)
    cpu_history = deque([0] * max_points, maxlen=max_points)
    gpu_history = deque([0] * max_points, maxlen=max_points)

    # Wir erstellen 2 Subplots untereinander (2 Zeilen, 1 Spalte)
    fig, (ax1, ax2) = plt.subplots(2, 1, figsize=(10, 8))
    fig.suptitle("Echtzeit-System-Monitor", fontsize=16, fontweight="bold")

    print("Dashboard aktiv. Schließe das Fenster zum Beenden.")

    while True:
        # 1. Daten abrufen
        ram_p = psutil.virtual_memory().percent
        cpu_p = psutil.cpu_percent(interval=None)

        # GPU-Daten abrufen
        gpus = GPUtil.getGPUs()
        # Falls keine GPU gefunden wird oder ein Fehler auftritt, setzen wir 0
        gpu_p = int(gpus[0].load * 100) if gpus else 0

        # Verläufe aktualisieren
        ram_history.append(ram_p)
        cpu_history.append(cpu_p)
        gpu_history.append(gpu_p)

        # Achsen für das Neuzeichnen leeren
        ax1.clear()
        ax2.clear()

        # --- OBERES DIAGRAMM (CPU & RAM) ---
        ax1.plot(
            list(ram_history),
            color="#e74c3c",
            linewidth=2,
            marker="o",
            label=f"RAM ({ram_p}%)",
        )
        ax1.plot(
            list(cpu_history),
            color="#2ecc71",
            linewidth=2,
            marker="s",
            label=f"CPU ({cpu_p}%)",
        )
        ax1.set_ylim(0, 100)
        ax1.set_xlim(0, max_points - 1)
        ax1.set_ylabel("Auslastung in %")
        ax1.set_title("Prozessor & Arbeitsspeicher")
        ax1.grid(True, linestyle="--", alpha=0.6)
        ax1.legend(loc="upper left")

        # --- UNTERES DIAGRAMM (GPU) ---
        gpu_label = (
            f"GPU: {gpus[0].name} ({gpu_p}%)"
            if gpus
            else "Keine NVIDIA GPU erkannt"
        )
        ax2.plot(
            list(gpu_history), color="#f39c12", linewidth=2, marker="^", label=gpu_label
        )
        ax2.set_ylim(0, 100)
        ax2.set_xlim(0, max_points - 1)
        ax2.set_ylabel("Auslastung in %")
        ax2.set_xlabel("Zeitverlauf (Messpunkte)")
        ax2.set_title("Grafikkarte")
        ax2.grid(True, linestyle="--", alpha=0.6)
        ax2.legend(loc="upper left")

        # Fenster-Layout optimieren, damit Titel sich nicht überschneiden
        plt.tight_layout()
        plt.pause(1)

        if not plt.fignum_exists(fig.number):
            break


if __name__ == "__main__":
    try:
        plot_complete_dashboard()
    except KeyboardInterrupt:
        print("\nProgramm beendet.")