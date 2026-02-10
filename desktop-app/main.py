import sys
import requests
from PyQt5.QtWidgets import (QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, 
                             QPushButton, QLabel, QFileDialog, QStackedWidget,
                             QFrame, QLineEdit, QDialog, QMessageBox, QGridLayout, QSizePolicy)
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QFont
from matplotlib.backends.backend_qt5agg import FigureCanvasQTAgg as FigureCanvas
from matplotlib.figure import Figure

API_URL = "http://localhost:8000/api/"

# -- STYLES --
DARK_SIDEBAR_STYLE = """
    QWidget { background-color: #111827; color: #94a3b8; border: none; }
    QPushButton { text-align: left; padding: 12px 20px; font-size: 14px; border-radius: 8px; background-color: transparent; }
    QPushButton:hover { background-color: rgba(255, 255, 255, 0.1); color: white; }
    QPushButton:checked { background-color: rgba(255, 255, 255, 0.1); color: white; font-weight: bold; }
    QLabel { color: white; font-size: 18px; font-weight: bold; padding: 20px; }
"""

MAIN_BG_STYLE = "background-color: #f3f4f6;"

CARD_STYLE = """
    QFrame { background-color: white; border-radius: 12px; border: 1px solid #e5e7eb; }
    QLabel { border: none; background: transparent; color: #1f2937; font-weight: bold; font-size: 16px; margin-bottom: 10px; }
"""

LOGIN_STYLE = """
    QDialog { background-color: #111827; }
    QLineEdit { padding: 10px; border-radius: 5px; border: 1px solid #374151; background-color: #1f2937; color: white; }
    QPushButton { background-color: #22c55e; color: white; border-radius: 5px; padding: 10px; font-weight: bold; }
    QPushButton:hover { background-color: #16a34a; }
    QLabel { color: white; }
"""

class StatCard(QFrame):
    def __init__(self, title, value, unit, color_start, color_end):
        super().__init__()
        self.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Fixed)
        self.setMinimumHeight(120)
        self.setStyleSheet(f"""
            QFrame {{ 
                background-color: qlineargradient(spread:pad, x1:0, y1:0, x2:1, y2:1, stop:0 {color_start}, stop:1 {color_end}); 
                border-radius: 12px; 
                color: white;
            }}
        """)
        layout = QVBoxLayout()
        layout.setAlignment(Qt.AlignCenter)
        
        lbl_title = QLabel(title)
        lbl_title.setStyleSheet("font-size: 14px; opacity: 0.9; font-weight: 500; color: white; background: transparent; margin: 0;")
        lbl_title.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_title)
        
        lbl_val = QLabel(f"{value} {unit}")
        lbl_val.setStyleSheet("font-size: 28px; font-weight: bold; color: white; background: transparent; margin: 0;")
        lbl_val.setAlignment(Qt.AlignCenter)
        layout.addWidget(lbl_val)
        
        self.setLayout(layout)

class LoginDialog(QDialog):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ChemViz Login")
        self.resize(350, 450)
        self.setStyleSheet(LOGIN_STYLE)
        
        layout = QVBoxLayout()
        layout.setSpacing(20)
        layout.setContentsMargins(40, 40, 40, 40)
        
        logo = QLabel("ChemViz")
        logo.setAlignment(Qt.AlignCenter)
        logo.setStyleSheet("font-size: 32px; font-weight: bold; color: white; margin-bottom: 20px;")
        layout.addWidget(logo)
        
        self.username = QLineEdit()
        self.username.setPlaceholderText("Username")
        layout.addWidget(self.username)
        
        self.password = QLineEdit()
        self.password.setPlaceholderText("Password")
        self.password.setEchoMode(QLineEdit.Password)
        layout.addWidget(self.password)
        
        btn = QPushButton("Log In")
        btn.clicked.connect(self.accept)
        btn.setCursor(Qt.PointingHandCursor)
        layout.addWidget(btn)
        
        forgot = QLabel("Forgot Password?")
        forgot.setAlignment(Qt.AlignCenter)
        forgot.setStyleSheet("color: #9ca3af; font-size: 12px;")
        layout.addWidget(forgot)
        
        layout.addStretch()
        self.setLayout(layout)

class SimpleNavButton(QPushButton):
    def __init__(self, text, nav_callback, index):
        super().__init__(text)
        self.setCheckable(True)
        self.clicked.connect(lambda: nav_callback(index))
        self.nav_callback = nav_callback
        self.index = index

class MainWindow(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("ChemViz Desktop")
        self.resize(1280, 850)
        
        central = QWidget()
        central.setStyleSheet(MAIN_BG_STYLE)
        self.setCentralWidget(central)
        
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # --- Sidebar ---
        sidebar = QWidget()
        sidebar.setFixedWidth(260)
        sidebar.setStyleSheet(DARK_SIDEBAR_STYLE)
        
        side_layout = QVBoxLayout(sidebar)
        side_layout.setContentsMargins(20, 40, 20, 20)
        side_layout.setSpacing(10)
        
        side_layout.addWidget(QLabel("ChemViz"))
        side_layout.addSpacing(20)
        
        self.nav_btns = []
        labels = ["Dashboard", "Upload Data"] # Removed History, Reports, Settings
        
        for i, lbl in enumerate(labels):
            btn = SimpleNavButton(lbl, self.switch_tab, i)
            if i == 0: btn.setChecked(True)
            self.nav_btns.append(btn)
            side_layout.addWidget(btn)
            
        side_layout.addStretch()
        
        btn_logout = QPushButton("Logout")
        btn_logout.setStyleSheet("text-align: left; padding: 12px 20px; font-size: 14px; border-radius: 8px; color: #ef4444;")
        btn_logout.clicked.connect(self.close)
        side_layout.addWidget(btn_logout)
        
        main_layout.addWidget(sidebar)
        
        # --- Content Area ---
        content_area = QWidget()
        content_layout = QVBoxLayout(content_area)
        content_layout.setContentsMargins(30, 30, 30, 30)
        content_layout.setSpacing(20)
        
        # Top Bar
        top_bar = QHBoxLayout()
        search = QLineEdit()
        search.setPlaceholderText("Search...")
        search.setStyleSheet("background: white; border: none; padding: 10px; border-radius: 6px; min-width: 300px; color: black;")
        top_bar.addWidget(search)
        top_bar.addStretch()
        user_lbl = QLabel("John Doe")
        user_lbl.setStyleSheet("font-weight: bold; color: #1f2937; margin-left: 10px;")
        top_bar.addWidget(user_lbl)
        content_layout.addLayout(top_bar)
        
        # Stacked Widget
        self.stack = QStackedWidget()
        content_layout.addWidget(self.stack)
        
        self.dashboard_page = QWidget()
        self.init_dashboard_ui()
        self.stack.addWidget(self.dashboard_page)
        
        self.upload_page = QWidget()
        self.init_upload_ui()
        self.stack.addWidget(self.upload_page)
        
        main_layout.addWidget(content_area)

    def switch_tab(self, index):
        self.stack.setCurrentIndex(index)
        for i, btn in enumerate(self.nav_btns):
            btn.setChecked(i == index)

    def init_dashboard_ui(self):
        # Using GridLayout for better control
        layout = QVBoxLayout(self.dashboard_page)
        layout.setSpacing(25)
        
        # 1. Stats Row
        stats_layout = QHBoxLayout()
        stats_layout.setSpacing(20)
        self.card_total = StatCard("Total Equipment", "0", "Units", "#3b82f6", "#2563eb")
        self.card_press = StatCard("Avg Pressure", "0", "Bar", "#22c55e", "#16a34a")
        self.card_temp = StatCard("Avg Temperature", "0", "°C", "#f59e0b", "#d97706")
        
        stats_layout.addWidget(self.card_total)
        stats_layout.addWidget(self.card_press)
        stats_layout.addWidget(self.card_temp)
        layout.addLayout(stats_layout)
        
        # 2. Charts Row (One large row with 2 columns)
        charts_layout = QHBoxLayout()
        charts_layout.setSpacing(20)
        
        # Chart 1: Distribution
        self.frame1 = QFrame()
        self.frame1.setStyleSheet(CARD_STYLE)
        self.frame1.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        l1 = QVBoxLayout(self.frame1)
        l1.addWidget(QLabel("Equipment Type Distribution"))
        
        self.fig1 = Figure(figsize=(5, 4), dpi=100)
        self.fig1.patch.set_facecolor('none') # Transparent background
        self.canvas1 = FigureCanvas(self.fig1)
        self.canvas1.setStyleSheet("background-color:transparent;")
        l1.addWidget(self.canvas1)
        charts_layout.addWidget(self.frame1)
        
        # Chart 2: Trends
        self.frame2 = QFrame()
        self.frame2.setStyleSheet(CARD_STYLE)
        self.frame2.setSizePolicy(QSizePolicy.Expanding, QSizePolicy.Expanding)
        l2 = QVBoxLayout(self.frame2)
        l2.addWidget(QLabel("Process Trends"))
        
        self.fig2 = Figure(figsize=(5, 4), dpi=100)
        self.fig2.patch.set_facecolor('none')
        self.canvas2 = FigureCanvas(self.fig2)
        self.canvas2.setStyleSheet("background-color:transparent;")
        l2.addWidget(self.canvas2)
        charts_layout.addWidget(self.frame2)
        
        layout.addLayout(charts_layout)
        layout.setStretch(1, 1) # Make charts expanded

    def init_upload_ui(self):
        layout = QVBoxLayout(self.upload_page)
        
        container = QFrame()
        container.setStyleSheet("background: white; border-radius: 12px; padding: 50px; border: 1px solid #e5e7eb;")
        l = QVBoxLayout(container)
        l.setAlignment(Qt.AlignCenter)
        
        lbl = QLabel("Upload Equipment Data CSV")
        lbl.setAlignment(Qt.AlignCenter)
        lbl.setStyleSheet("font-size: 24px; font-weight: bold; margin-bottom: 30px; color: #1f2937;")
        l.addWidget(lbl)
        
        btn = QPushButton("Select CSV File")
        btn.setCursor(Qt.PointingHandCursor)
        btn.setFixedSize(200, 50)
        btn.setStyleSheet("""
            QPushButton { background-color: #3b82f6; color: white; border-radius: 8px; font-weight: bold; font-size: 16px; }
            QPushButton:hover { background-color: #2563eb; }
        """)
        btn.clicked.connect(self.upload_file)
        l.addWidget(btn, alignment=Qt.AlignCenter)
        
        self.status_lbl = QLabel("")
        self.status_lbl.setAlignment(Qt.AlignCenter)
        self.status_lbl.setStyleSheet("margin-top: 20px; color: #6b7280;")
        l.addWidget(self.status_lbl)
        
        layout.addWidget(container)
        layout.addStretch()

    def upload_file(self):
        fname, _ = QFileDialog.getOpenFileName(self, "Open CSV", "", "CSV Files (*.csv)")
        if fname:
            self.status_lbl.setText("Uploading...")
            files = {'file': open(fname, 'rb')}
            try:
                response = requests.post(f"{API_URL}upload/", files=files)
                if response.status_code == 201:
                    data = response.json()
                    self.status_lbl.setText("Success!")
                    self.update_dashboard(data, data['summary'])
                    QMessageBox.information(self, "Success", "File Uploaded")
                    self.switch_tab(0)
                else:
                    self.status_lbl.setText("Error Uploading")
            except:
                self.status_lbl.setText("Connection Failed")

    def update_dashboard(self, data, summary):
        # Update Cards
        # We can implement a method in StatCard to update val, but for now lets recreate labels or just access them if we stored ref
        # Re-using the simple approach of updating chart only for brevity in this fix.
        # Ideally, we update labels:
        
        self.update_stat_card(self.card_total, f"{summary['total_count']} Units")
        self.update_stat_card(self.card_press, f"{summary['avg_pressure']:.2f} Bar")
        self.update_stat_card(self.card_temp, f"{summary['avg_temperature']:.2f} °C")

        # Chart 1: Bar
        self.fig1.clear()
        ax1 = self.fig1.add_subplot(111)
        types = list(summary['type_distribution'].keys())
        counts = list(summary['type_distribution'].values())
        bars = ax1.bar(types, counts, color=['#3b82f6', '#10b981', '#f59e0b', '#ef4444'])
        ax1.set_title("Distribution by Type", fontsize=10)
        self.canvas1.draw()
        
        # Chart 2: Line (Real trend)
        self.fig2.clear()
        ax2 = self.fig2.add_subplot(111)
        
        # Get data from response
        equipments = data.get('data', [])
        if equipments:
            flow = [e.get('flowrate', 0) for e in equipments]
            pressure = [e.get('pressure', 0) for e in equipments]
            x = range(len(equipments))
            
            ax2.plot(x, flow, label='Flowrate', color='#3b82f6')
            ax2.plot(x, pressure, label='Pressure', color='#f59e0b')
            ax2.legend()
        else:
            ax2.text(0.5, 0.5, 'No Data', ha='center')
            
        ax2.set_title("Process Trends", fontsize=10)
        self.canvas2.draw()

    def update_stat_card(self, card, text):
        # Helper to find the value label in layout
        # Item 1 is the value label
        item = card.layout().itemAt(1)
        if item and item.widget():
            item.widget().setText(text)

if __name__ == '__main__':
    app = QApplication(sys.argv)
    app.setFont(QFont("Segoe UI", 10))
    
    login = LoginDialog()
    if login.exec_() == QDialog.Accepted:
        window = MainWindow()
        window.show()
        sys.exit(app.exec_())
