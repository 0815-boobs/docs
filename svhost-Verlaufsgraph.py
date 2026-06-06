import psutil
import matplotlib.pyplot as plt
from collections import defaultdict

def get_all_services_network_data():
    # Mapping von PID auf Dienst-Details
    pid_to_services = defaultdict(list)
    
    # 1. Alle laufenden Windows-Dienste erfassen
    for service in psutil.win_service_iter():
        try:
            s_info = service.as_dict()
            if s_info['status'] == 'running' and s_info['pid'] is not None:
                pid_to_services[s_info['pid']].append({
                    'display_name': s_info['display_name'],
                    'name': s_info['name'],
                    'binpath': s_info['binpath']
                })
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    service_results = []

    # 2. Alle Prozesse mit Netzwerkverbindungen scannen
    for proc in psutil.process_iter(['pid', 'name']):
        try:
            pid = proc.info['pid']
            p = psutil.Process(pid)
            conns = len(p.connections())
            
            # Dienste für diese PID abrufen
            services = pid_to_services.get(pid, [])
            
            if services:
                for s in services:
                    # Kennzeichnung: Ist es ein svchost-Container oder ein Eigenprozess?
                    is_shared = "svchost.exe" in proc.info['name'].lower()
                    type_label = "[Shared]" if is_shared else "[Own]"
                    
                    label = f"{type_label} {s['display_name']}\n(PID: {pid})"
                    
                    service_results.append({
                        'label': label,
                        'connections': conns,
                        'full_name': s['display_name']
                    })
            elif conns > 0:
                # Prozesse ohne expliziten Windows-Dienst (z.B. Chrome, Steam, Infatica)
                label = f"[App] {proc.info['name']}\n(PID: {pid})"
                service_results.append({
                    'label': label,
                    'connections': conns,
                    'full_name': proc.info['name']
                })
                
        except (psutil.NoSuchProcess, psutil.AccessDenied):
            continue

    return service_results

def plot_service_network_dashboard():
    print("Analysiere alle Systemdienste und Anwendungen...")
    data = get_all_services_network_data()

    # Nach Netzwerk-Sockets sortieren und Top 10 nehmen
    data = sorted(data, key=lambda x: x['connections'], reverse=True)[:10]

    labels = [d['label'] for d in data]
    conns = [d['connections'] for d in data]

    fig, ax = plt.subplots(figsize=(14, 7))

    # Farbschema: Blau für Shared, Grün für Own/App
    colors = ['#3498db' if "[Shared]" in l else '#2ecc71' for l in labels]

    bars = ax.bar(labels, conns, color=colors, width=0.6)

    # Werte IN die Balken schreiben
    for bar in bars:
        yval = bar.get_height()
        if yval > 0:
            ax.text(
                bar.get_x() + bar.get_width()/2,
                yval / 2,
                int(yval),
                ha='center', va='center', color='white', fontweight='bold'
            )

    ax.set_ylabel("Anzahl Netzwerk-Verbindungen (Sockets)")
    ax.set_title("Top Netzwerk-Aktivität: Dienste & Anwendungen", fontsize=15, fontweight='bold')
    
    # Legende manuell hinzufügen
    from matplotlib.lines import Line2D
    legend_elements = [
        Line2D([0], [0], color='#3498db', lw=4, label='Shared Service (svchost)'),
        Line2D([0], [0], color='#2ecc71', lw=4, label='Own Process / App')
    ]
    ax.legend(handles=legend_elements, loc='upper right')

    ax.grid(axis='y', linestyle='--', alpha=0.3)
    plt.xticks(rotation=30, ha='right', fontsize=9)
    plt.tight_layout()
    plt.show()

if __name__ == "__main__":
    plot_service_network_dashboard()