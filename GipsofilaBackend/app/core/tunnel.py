import subprocess
import time
import signal
import sys
from app.core.config import settings

class TunnelManager:
    def __init__(self):
        self.process = None

    def start_tunnel(self):
        # SSH buyrug'i
        # -N: Buyruq bajarmaslik (faqat port yo'naltirish)
        # -R: Remote port forwarding
        ssh_cmd = [
            "ssh", "-o", "ExitOnForwardFailure=yes", 
            "-R", "8083:127.0.0.1:8000", 
            f"{settings.SERVER_USER}@{settings.SERVER_IP}", "-N"
        ]

        print(f"🚀 SSH Tunnel ochilmoqda: {settings.WEBHOOK_URL} -> localhost:8083")
        
        try:
            self.process = subprocess.Popen(ssh_cmd)
            # Tunnel bog'lanishi uchun 2 soniya kutamiz
            time.sleep(2)
            print("✅ Tunnel muvaffaqiyatli o'rnatildi.")
        except Exception as e:
            print(f"❌ Tunnelni ochishda xatolik: {e}")

    def stop_tunnel(self):
        if self.process:
            print("\n🛑 Tunnel yopilmoqda...")
            self.process.terminate()
            self.process.wait()
            print("✅ Tunnel yopildi.")

tunnel_manager = TunnelManager()