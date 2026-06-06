import collections
import os
import sys
import clr  # Paket 'pythonnet'
import matplotlib.pyplot as plt

import OpenHardwareMonitor

# 1. OpenHardwareMonitor DLL einbinden
dll_path = os.path.join(os.path.dirname(__file__), "OpenHardwareMonitorLib.dll")

if not os.path.exists(dll_path):
    print(f"FEHLER: Die Datei 'OpenHardwareMonitorLib.dll' wurde nicht gefunden!")
    sys.exit(1)

clr.AddReference(dll_path)
from OpenHardwareMonitor import Hardware


def get_hardware_monitor():
    computer = Hardware.Computer()
    computer.CPUEnabled = True  # CPU-Sensoren aktivieren
    computer.GPUEnabled = True  # GPU-Sensoren aktivieren
    computer.Open()
    return computer


def get_power_usage(computer):
    cpu_watts = 0
    gpu_watts = 0

    try:
        for hardware in computer.Hardware:
            hardware.Update()

            # --- CPU Verbrauch auslesen ---
            if hardware.HardwareType == Hardware.HardwareType.CPU:
                for sensor in hardware.Sensors:
                    # Wir suchen den Sensor für die Leistung (Power)
                    if (
                        sensor.SensorType == Hardware.SensorType.Power
                        and "Package" in sensor.Name
                    ):
                        cpu_watts = sensor.Value

            # --- GPU Verbrauch auslesen ---
            elif hardware.HardwareType in [
                Hardware.HardwareType.GpuNvidia,
                Hardware.HardwareType.GpuAti,
            ]:
                for sensor in hardware.Sensors:
                    if (
                        sensor.SensorType == Hardware.SensorType.Power
                        and "GPU Power" in sensor.Name
                    ):
                        gpu_watts = sensor.Value
    except Exception as e:
        print(f"Fehler beim Auslesen der Sensoren: {e}")

    # Manchmal geben Sensoren None zurück, wenn sie noch nicht bereit sind
    cpu_watts = cpu_watts if cpu_watts is not None else 0
    gpu_watts = gpu_watts if gpu_watts is not None else 0

    return round(cpu_watts, 1), round(gpu_watts, 1)


def plot_energy_dashboard(max_points=30):
    plt.ion()
    computer = get_hardware_monitor()

    # Speicher für die Verläufe (Watt)
    cpu_power_history = collections.deque([0] * max_points, maxlen=max_points)
    gpu_power_history = collections.deque([0] * max_points, maxlen=max_points)
    total_power_history = collections.deque([0] * max_points, maxlen=max_points)

    fig, ax = plt.subplots(figsize=(10, 6))

    print("Strommessung aktiv. Schließe das Fenster zum Beenden.")

    try:
        while True:
            # Watt-Zahlen abfragen
            cpu_w, gpu_w = get_power_usage(computer)
            total_w = cpu_w + gpu_w

            cpu_power_history.append(cpu_w)
            gpu_power_history.append(gpu_w)
            total_power_history.append(total_w)

            ax.clear()

            # Linien für CPU, GPU und Gesamtverbrauch zeichnen
            ax.plot(
                list(cpu_power_history),
                color="#3498db",
                linewidth=2,
                label=f"CPU ({cpu_w} W)",
            )
            ax.plot(
                list(gpu_power_history),
                color="#e67e22",
                linewidth=2,
                label=f"GPU ({gpu_w} W)",
            )
            ax.plot(
                list(total_power_history),
                color="#2ecc71",
                linewidth=2,
                linestyle="--",
                label=f"Gesamt (CPU+GPU: {round(total_w, 1)} W)",
            )

            # Max-Skalierung dynamisch anpassen
            max_val = max(total_power_history)
            ax.set_ylim(0, max(max_val + 20, 100))

            ax.set_xlim(0, max_points - 1)
            ax.set_ylabel("Leistung in Watt")
            ax.set_xlabel("Zeitverlauf (Sekunden)")
            ax.set_title("Echtzeit-Energieverbrauch (Zentrale Komponenten)")
            ax.grid(True, linestyle="--", alpha=0.6)
            ax.legend(loc="upper left")

            plt.pause(1)

            if not plt.fignum_exists(fig.number):
                break
    finally:
        computer.Close()


if __name__ == "__main__":
    try:
        plot_energy_dashboard()
    except KeyboardInterrupt:
        print("\nMessung beendet.")
