import socket
import threading
from queue import Queue
import time

ascii_art = r"""
 ________  ___  __    ________  ________   ________   _______   ________     
|\   ____\|\  \|\  \ |\   __  \|\   ___  \|\   ___  \|\  ___ \ |\   __  \    
\ \  \___|\ \  \/  /|\ \  \|\  \ \  \\ \  \ \  \\ \  \ \   __/|\ \  \|\  \   
 \ \_____  \ \   ___  \ \   __  \ \  \\ \  \ \  \\ \  \ \  \_|/_\ \   _  _\  
  \|____|\  \ \  \\ \  \ \  \ \  \ \  \\ \  \ \  \\ \  \ \  \_|\ \ \  \\  \| 
    ____\_\  \ \__\\ \__\ \__\ \__\ \__\\ \__\ \__\\ \__\ \_______\ \__\\ _\ 
   |\_________\|__| \|__|\|__|\|__|\|__| \|__|\|__| \|__|\|_______|\|__|\|__|
   \|_________|                                                               
                        >>> Scanner de ports en Python <<
"""
print(ascii_art)

target = input("Entrez l'adresse IP ou le domaine : ")
mode = input(" Mode (rapide / complet) : ").lower()

try:
    target_ip = socket.gethostbyname(target)
except socket.gaierror:
    print("Impossible de résoudre l'adresse IP.")
    exit()

if mode == "rapide":
    # Ports communs
    ports_to_scan = [
        20, 21, 22, 23, 25, 53, 67, 68, 80, 110,
        139, 143, 443, 445, 3306, 3389, 8080
    ]
    print(f"🔍 Mode rapide : {len(ports_to_scan)} ports connus seront testés")
else:
    ports_to_scan = range(1, 65536)
    print("🔍 Mode complet : scan de tous les ports (1-65535)")

open_ports = []

def scan_port(ip, port):
    try:
        s = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
        s.settimeout(0.5)
        result = s.connect_ex((ip, port))
        s.close()
        if result == 0:
            print(f"[+] Port {port} ouvert")
            open_ports.append(port)
    except Exception:
        pass
def port_scanner(ip, ports, threads=500):
    print(f"\n-> Scan de {ip} en cours...\n")
    start_time = time.time()

    q = Queue()
    for port in ports:
        q.put(port)

    def worker():
        while not q.empty():
            port = q.get()
            scan_port(ip, port)
            q.task_done()

    for _ in range(threads):
        t = threading.Thread(target=worker)
        t.daemon = True
        t.start()

    q.join()
    duration = time.time() - start_time
    print("\n- Scan terminé en %.2f secondes." % duration)

    if open_ports:
        print("\n📊 Résumé :")
        for port in sorted(open_ports):
            print(f"   -> Port {port} ouvert")
    else:
        print("\n⚠️ Aucun port ouvert trouvé.")

try:
    port_scanner(target_ip, ports_to_scan)
except KeyboardInterrupt:
    print("\n⛔ Scan interrompu par l’utilisateur.")

input("Appuyez sur Entrée pour fermer...")
