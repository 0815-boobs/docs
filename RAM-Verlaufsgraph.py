from collections import deque
import matplotlib.pyplot as plt
import psutil


def plot_ram_history(max_points=32):
    # Interaktiven Modus aktivieren
    plt.ion()

    # Eine 'deque' ist wie eine Liste, wirft aber automatisch alte Elemente raus,
    # wenn die maximale Länge erreicht ist. Perfekt für einen Live-Graphen!
    history = deque([0] * max_points, maxlen=max_points)

    fig, ax = plt.subplots(figsize=(8, 4))

    print("Diagramm wird geöffnet. Schließe das Fenster zum Beenden.")

    while True:
        # Aktuelle Auslastung in Prozent holen
        percent = psutil.virtual_memory().percent
        history.append(percent)

        ax.clear()

        # Linie zeichnen
        ax.plot(list(history), color="#e74c3c", linewidth=2, marker="o")

        # Optisches Tuning
        ax.set_ylim(0, 100)
        ax.set_xlim(0, max_points - 1)
        ax.set_ylabel("Auslastung in %")
        ax.set_xlabel("Zeitverlauf (Messpunkte)")
        ax.set_title(f"RAM-Auslastung im Verlauf (Aktuell: {percent}%)")
        ax.grid(True, linestyle="--", alpha=0.6)

        # Kurze Pause vor der nächsten Messung (1 Sekunde)
        plt.pause(1)

        # Prüfen, ob das Fenster geschlossen wurde
        if not plt.fignum_exists(fig.number):
            break


if __name__ == "__main__":
    try:
        plot_ram_history()
    except KeyboardInterrupt:
        print("\nProgramm beendet.")