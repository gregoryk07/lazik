import getpass
import os
import time
import paramiko
from watchdog.observers import Observer
from watchdog.events import FileSystemEventHandler


# --- KLASA OBSŁUGUJĄCA ZDARZENIA ZMIANY PLIKÓW ---
class FileChangeHandler(FileSystemEventHandler):
    def __init__(self, hostname, port, username, password, file_mapping, post_command):
        self.hostname = hostname
        self.port = port
        self.username = username
        self.password = password
        self.file_mapping = file_mapping
        self.post_command = post_command
        
        # Zapamiętujemy bezwzględne ścieżki lokalne, aby łatwo je dopasować
        self.tracked_files = {os.path.abspath(k): v for k, v in file_mapping.items()}
        # Słownik do zapobiegania podwójnym zdarzeniom (niektóre edytory wysyłają 2 eventy przy 1 zapisie)
        self.last_modified = {}

    def on_modified(self, event):
        # Ignorujemy katalogi
        if event.is_directory:
            return
            
        local_path = os.path.abspath(event.src_path)
        
        # Sprawdzamy, czy zmodyfikowany plik jest na naszej liście
        if local_path in self.tracked_files:
            current_time = time.time()
            # Anty-debounce: ignoruj zdarzenia powtarzające się szybciej niż w ciągu 1 sekundy
            if local_path in self.last_modified and (current_time - self.last_modified[local_path] < 1.0):
                return
            self.last_modified[local_path] = current_time

            remote_path = self.tracked_files[local_path]
            filename = os.path.basename(local_path)
            
            print(f"\n[Zmiana wykryta] Plik '{filename}' został zmodyfikowany.")
            self.process_upload_and_restart(local_path, remote_path)

    def process_upload_and_restart(self, local_path, remote_path):
        """Łączy się z SSH, przesyła jeden zmieniony plik i restartuje usługę."""
        ssh_client = None
        sftp = None
        try:
            # 1. Połączenie SSH
            ssh_client = paramiko.SSHClient()
            ssh_client.set_missing_host_key_policy(paramiko.AutoAddPolicy())
            ssh_client.connect(
                hostname=self.hostname, port=self.port, 
                username=self.username, password=self.password
            )

            # 2. Wysyłanie zmienionego pliku
            sftp = ssh_client.open_sftp()
            print(f" -> Aktualizacja: {os.path.basename(local_path)} -> {remote_path}")
            
            def progress_callback(bytes_transferred, total_bytes):
                percentage = (bytes_transferred / total_bytes) * 100
                print(f"\r    Postęp: {bytes_transferred}/{total_bytes} bajtów ({percentage:.2f}%)", end="", flush=True)

            sftp.put(local_path, remote_path, callback=progress_callback)
            print("\n   [Sukces] Plik zaktualizowany.")
            
            sftp.close()
            sftp = None

            # 3. Wykonanie polecenia restartu
            if self.post_command:
                print(f" -> Wykonuję: {self.post_command}")
                stdin, stdout, stderr = ssh_client.exec_command(self.post_command)
                
                if self.post_command.strip().startswith("sudo"):
                    stdin.write(self.password + '\n')
                    stdin.flush()

                output = stdout.read().decode('utf-8').strip()
                error = stderr.read().decode('utf-8').strip()

                if "[sudo] password for" in error:
                    error_lines = error.splitlines()
                    error = "\n".join([line for line in error_lines if "[sudo] password for" not in line]).strip()

                if output: print(f"   Wynik:\n{output}")
                if error: print(f"   Błędy:\n{error}")
                if not output and not error:
                    print("   [Sukces] Usługa zrestartowana poprawnie.")

        except Exception as e:
            print(f"   [Błąd] Coś poszło nie tak podczas automatycznej aktualizacji: {e}")
        finally:
            if sftp: sftp.close()
            if ssh_client: ssh_client.close()
            print("Oczekiwanie na kolejne zmiany... (Naciśnij Ctrl+C, aby przerwać)")


# --- URUCHOMIENIE PROGRAMU ---
if __name__ == "__main__":
    SERVER_IP = "192.168.255.1"
    SSH_PORT = 22
    SSH_USER = "gregoryk07"

    SSH_PASSWORD = getpass.getpass(
        prompt=f"Podaj hasło SSH dla {SSH_USER}@{SERVER_IP}: "
    )

    FILES_TO_UPLOAD = {
        "lazik_logs.py": "/home/gregoryk07/lazik_rev2/lazik_logs.py",
        "logic.py": "/home/gregoryk07/lazik_rev2/logic.py",
        "main.py": "/home/gregoryk07/lazik_rev2/main.py",
        "motors.py": "/home/gregoryk07/lazik_rev2/motors.py",
        "statusLED.py": "/home/gregoryk07/lazik_rev2/statusLED.py",
        "LCD1602.py": "/home/gregoryk07/lazik_rev2/LCD1602.py",
        "servos.py" : "/home/gregoryk07/lazik_rev2/servos.py",
        "camera.py" : "/home/gregoryk07/lazik_rev2/camera.py"
    }

    COMMAND_TO_RUN = "sudo -S systemctl restart lazik_rev2"

    # Katalog, w którym znajdują się pliki skryptu (domyślnie bieżący folder '.')
    WATCH_DIRECTORY = "." 

    # Inicjalizacja handlera zdarzeń oraz obserwatora watchdog
    event_handler = FileChangeHandler(
        SERVER_IP, SSH_PORT, SSH_USER, SSH_PASSWORD, FILES_TO_UPLOAD, COMMAND_TO_RUN
    )
    
    observer = Observer()
    observer.schedule(event_handler, path=WATCH_DIRECTORY, recursive=False)
    
    print(f"\n[Uruchomiono monitorowanie] Śledzę zmiany w katalogu: '{os.path.abspath(WATCH_DIRECTORY)}'")
    print("Zapisz dowolny plik z listy, aby automatycznie go przesłać i zrestartować łazika.")
    print("Naciśnij Ctrl+C, aby zakończyć działanie programu.\n")
    
    observer.start()
    
    try:
        while True:
            time.sleep(1)  # Utrzymuje główny wątek przy życiu
    except KeyboardInterrupt:
        print("\nZatrzymywanie monitorowania plików...")
        observer.stop()
    
    observer.join()
    print("Program został zamknięty.")
