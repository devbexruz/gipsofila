import sys
import os
import time
import requests
from PyQt5.QtWidgets import QApplication, QMainWindow
from PyQt5.QtCore import QRunnable, QThreadPool, pyqtSignal, QObject
from PyQt5 import uic

# =====================================================================
# 1-BLOK: EXTERNAL SERVICES (Tashqi servislar bilan aloqa qatlami)
# =====================================================================
class GipsofilaAPIService:
    """Faqat tashqi serverlar bilan aloqa qiluvchi alohida xizmat qatlami"""
    def __init__(self, base_url="https://api.gipsofila.uz/v1"):
        self.base_url = base_url

    def fetch_live_statistics(self) -> dict:
        """Jonli statistikani olib kelish (Faqat ma'lumotni qaytaradi)"""
        response = requests.get(f"{self.base_url}/live-stats", timeout=5)
        if response.status_code == 200:
            return response.json()
        raise Exception(f"Server xatoligi: {response.status_code}")

    def fetch_user_profile(self, user_id: int) -> dict:
        """Profil ma'lumotlarini olib kelish"""
        response = requests.get(f"{self.base_url}/users/{user_id}", timeout=5)
        return response.json()


# =====================================================================
# 2-BLOK: UNIVERSAL BACKGROUND WORKER (Fonda ishlatuvchi mator)
# =====================================================================
class WorkerSignals(QObject):
    data_received = pyqtSignal(dict)
    error = pyqtSignal(str)

class RealTimeWorker(QRunnable):
    """
    Ushbu worker endi universal! Unga har qanday servis metodini berib yuborish mumkin.
    U o'sha metodni har 'interval' soniyada fonda chaqirib turadi.
    """
    def __init__(self, service_function, interval=2):
        super().__init__()
        self.service_function = service_function  # Bajarilishi kerak bo'lgan funksiya
        self.interval = interval
        self.signals = WorkerSignals()
        self.is_running = True

    def run(self):
        while self.is_running:
            try:
                # Tashqi servis funksiyasini chaqiramiz
                data = self.service_function()
                # Natijani asosiy oqimga uzatamiz
                self.signals.data_received.emit(data)
            except Exception as e:
                self.signals.error.emit(str(e))
            
            time.sleep(self.interval)

    def stop(self):
        self.is_running = False


# =====================================================================
# 3-BLOK: VIEW (UI yuklash)
# =====================================================================
MAIN_STYLE = """
    /* Asosiy Oyna Sozlamalari */
    QMainWindow { background-color: #0E0E10; }
    QLabel#lbl_title { color: #FFFFFF; font-size: 20px; font-weight: bold; font-family: 'Segoe UI'; }
    QLabel#label_status { color: #71717A; font-family: 'Segoe UI'; font-size: 12px; }
    QScrollArea { border: none; background-color: transparent; }
    QWidget#scrollAreaWidgetContents { background-color: transparent; }

    /* + Yangi Test Qo'shish Tugmasi */
    QPushButton#btn_add_test {
        background-color: #10B981;
        color: #FFFFFF;
        border: none;
        padding: 8px 16px;
        border-radius: 6px;
        font-weight: 600;
        font-family: 'Segoe UI';
    }
    QPushButton#btn_add_test:hover { background-color: #059669; }

    /* Pastki Start/Stop Tugmalari */
    QPushButton#btn_start { background-color: #1F1F23; color: #E0E0E0; border: 1px solid #333; padding: 6px 12px; border-radius: 4px; }
    QPushButton#btn_stop { background-color: #1F1F23; color: #EF4444; border: 1px solid #333; padding: 6px 12px; border-radius: 4px; }
    QPushButton#btn_start:hover, QPushButton#btn_stop:hover { background-color: #2D2D34; }

    /* ================= CARDS ARXITEKTURASI ================= */
    QFrame[objectName^="card_"] {
        background-color: #18181C;
        border: 1px solid #26262B;
        border-radius: 8px;
        padding: 12px;
    }
    QFrame[objectName^="card_"]:hover {
        background-color: #1F1F23;
        border: 1px solid #3F3F46;
    }
    QLabel[objectName$="_title"] { color: #FAFAFA; font-size: 15px; font-weight: 600; font-family: 'Segoe UI'; }
    QLabel[objectName$="_about"] { color: #A1A1AA; font-size: 13px; font-family: 'Segoe UI'; }
    QLabel[objectName$="_count"] { color: #71717A; font-size: 12px; }
    QLabel[objectName$="_price"] { color: #10B981; font-size: 13px; font-weight: bold; }

    /* ================= HOVER BUTTONS CONTROL (EDIT & DELETE) ================= */
    QPushButton[objectName^="btn_edit_"], QPushButton[objectName^="btn_delete_"] {
        background: transparent;
        border: none;
        font-size: 15px;
        max-width: 24px;
        max-height: 24px;
        color: transparent; /* Tinch holatda ko'rinmaydi */
    }
    
    /* Card Hover bo'lganda action tugmalarni rangini ochish */
    QFrame#card_1:hover QPushButton#btn_edit_1 { color: #A1A1AA; }
    QFrame#card_1:hover QPushButton#btn_delete_1 { color: #EF4444; } /* O'chirish qizg'ish tusda */
    
    QFrame#card_2:hover QPushButton#btn_edit_2 { color: #A1A1AA; }
    QFrame#card_2:hover QPushButton#btn_delete_2 { color: #EF4444; }

    /* Tugmalar ustiga borganda yorishishi */
    QPushButton[objectName^="btn_edit_"]:hover { color: #FFFFFF !important; }
    QPushButton[objectName^="btn_delete_"]:hover { color: #F87171 !important; }
"""
class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        current_dir = os.path.dirname(os.path.abspath(__file__))
        uic.loadUi(os.path.join(current_dir, "designs/main_window.ui"), self)
        
        self.setStyleSheet(MAIN_STYLE)


# =====================================================================
# 4-BLOK: PRESENTER (Hammasini bog'lovchi bosh miya)
# =====================================================================
class AppPresenter:
    def __init__(self, view, api_service: GipsofilaAPIService):
        self.view = view
        self.api_service = api_service  # Tashqi servis ob'ekti presenterga beriladi
        self.thread_pool = QThreadPool.globalInstance()
        self.worker = None

        # Signallarni bog'lash
        self.view.btn_start.clicked.connect(self.start_live_updates)
        self.view.btn_stop.clicked.connect(self.stop_live_updates)

    def start_live_updates(self):
        if self.worker is None or not self.worker.is_running:
            # Workerga aynan qaysi servis funksiyasini fonda ishlatishni ko'rsatamiz:
            # E'tibor bering, funksiyani chaqirmaymiz (yani qavs qo'yilmaydi), shunchaki o'zini beramiz
            self.worker = RealTimeWorker(
                service_function=self.api_service.fetch_live_statistics, 
                interval=2
            )
            
            self.worker.signals.data_received.connect(self.on_data_incoming)
            self.worker.signals.error.connect(self.on_error)
            
            self.thread_pool.start(self.worker)
            self.view.label_status.setText("Real-time tizim ishlamoqda...")

    def on_data_incoming(self, data):
        temp = data.get("temperature", "??")
        self.view.label_status.setText(f"Jonli harorat: {temp}°C")

    def on_error(self, err_msg):
        self.view.label_status.setText(f"Tarmoqda xatolik!")

    def stop_live_updates(self):
        if self.worker:
            self.worker.stop()
            self.view.label_status.setText("Tizim to'xtatildi.")


# =====================================================================
# 5-BLOK: ENGINE START
# =====================================================================
if __name__ == "__main__":
    app = QApplication(sys.argv)
    
    # 1. Servisni yaratamiz
    api_service = GipsofilaAPIService()
    
    # 2. View-ni yaratamiz
    view = MainWindow()
    
    # 3. Presenterga Servis va View-ni bog'lab topshiramiz (Dependency Injection)
    presenter = AppPresenter(view=view, api_service=api_service)
    
    view.show()
    sys.exit(app.exec_())