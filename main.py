from PySide6.QtWidgets import *
from PySide6.QtCore import QDate, Qt
from PySide6.QtGui import QPixmap, QIcon
from extractor import WhatsAppExtractor
import exporter
import sys
import os

def resource_path(relative_path):
    """ Get absolute path to resource, works for dev and for PyInstaller """
    try:
        # PyInstaller creates a temp folder and stores path in _MEIPASS
        base_path = sys._MEIPASS
    except Exception:
        base_path = os.path.abspath(".")

    return os.path.join(base_path, relative_path)

class App(QMainWindow):
    def __init__(self):
        super().__init__()
        self.setWindowTitle("WhatsApp Contact Extractor")
        self.setWindowIcon(QIcon(resource_path("icon.ico")))
        self.setGeometry(200, 200, 700, 500)

        layout = QVBoxLayout()
        widget = QWidget()
        widget.setLayout(layout)
        self.setCentralWidget(widget)

        # Logo
        logo_label = QLabel()
        pixmap = QPixmap(resource_path("logo.png"))
        logo_label.setPixmap(pixmap)
        logo_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(logo_label)

        # Login and Scan buttons
        self.btn_login = QPushButton("Login WhatsApp (Open Browser)")
        self.btn_scan = QPushButton("Start Scan (Collect Numbers)")

        # Date filter
        self.date_filter = QDateEdit()
        self.date_filter.setDate(QDate.currentDate())
        self.date_filter.setCalendarPopup(True)

        # Scraping options
        self.scrape_option = QComboBox()
        self.scrape_option.addItems(["Chat History", "Group"])

        # Custom contact name
        self.custom_name = QLineEdit()
        self.custom_name.setPlaceholderText("Enter custom name (e.g., cus)")

        # Table for displaying contacts
        self.table = QTableWidget()
        self.table.setColumnCount(3)
        self.table.setHorizontalHeaderLabels(["Name", "Phone Number", "Source Chat"])
        self.table.horizontalHeader().setStretchLastSection(True)

        # Export buttons
        self.btn_export_json = QPushButton("Export JSON")
        self.btn_export_csv = QPushButton("Export CSV")
        self.btn_export_vcf = QPushButton("Export VCF")
        self.btn_export_txt = QPushButton("Export TXT")

        # Status label
        self.status = QLabel("Status: Idle")

        # Group scraping instruction
        self.group_scrape_info = QLabel("For group scraping, please open the group's info pane before scanning.")
        self.group_scrape_info.setVisible(False)

        # Save location
        self.save_path = os.getcwd()
        self.btn_save_path = QPushButton("Pilih Lokasi Simpan")
        self.save_path_label = QLabel(f"Lokasi: {self.save_path}")

        # Layout management
        form_layout = QFormLayout()
        form_layout.addRow("Date Filter:", self.date_filter)
        form_layout.addRow("Scrape Option:", self.scrape_option)
        form_layout.addRow("Custom Name:", self.custom_name)

        layout.addWidget(self.btn_login)
        layout.addLayout(form_layout)

        save_layout = QHBoxLayout()
        save_layout.addWidget(self.btn_save_path)
        save_layout.addWidget(self.save_path_label)
        layout.addLayout(save_layout)

        layout.addWidget(self.group_scrape_info)
        layout.addWidget(self.btn_scan)
        layout.addWidget(self.table)

        export_layout = QHBoxLayout()
        export_layout.addWidget(self.btn_export_json)
        export_layout.addWidget(self.btn_export_csv)
        export_layout.addWidget(self.btn_export_vcf)
        export_layout.addWidget(self.btn_export_txt)

        layout.addLayout(export_layout)
        layout.addWidget(self.status)

        # Creator Info
        creator_label = QLabel("Instagram: 📷 @wawansft")
        creator_label.setAlignment(Qt.AlignCenter)
        layout.addWidget(creator_label)

        self.extractor = WhatsAppExtractor()
        self.data = []

        self.btn_login.clicked.connect(self.login)
        self.btn_scan.clicked.connect(self.scan)
        self.btn_export_json.clicked.connect(self.export_json)
        self.btn_export_csv.clicked.connect(self.export_csv)
        self.btn_export_vcf.clicked.connect(self.export_vcf)
        self.btn_export_txt.clicked.connect(self.export_txt)
        self.scrape_option.currentTextChanged.connect(self.toggle_group_scrape_info)
        self.btn_save_path.clicked.connect(self.select_save_path)

    def select_save_path(self):
        path = QFileDialog.getExistingDirectory(self, "Pilih Folder Simpan")
        if path:
            self.save_path = path
            self.save_path_label.setText(f"Lokasi: {self.save_path}")

    def toggle_group_scrape_info(self, text):
        self.group_scrape_info.setVisible(text == "Group")

    def login(self):
        try:
            self.status.setText('Status: Opening browser for WhatsApp Web (scan QR)...')
            self.extractor.login()
            QMessageBox.information(self, "Info", "Silakan scan QR Code di browser yang terbuka.")
            self.extractor.wait_logged_in()
            self.status.setText('Status: Logged in')
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.status.setText('Status: Error')

    def scan(self):
        try:
            self.status.setText('Status: Scanning... (this may take a while)')
            QApplication.processEvents()

            scrape_mode = self.scrape_option.currentText()

            if scrape_mode == "Chat History":
                date_from = self.date_filter.date().toString("yyyy-MM-dd")
                data = self.extractor.scan_all_chats(date_from=date_from)
            else: # Group
                try:
                    data = self.extractor.scan_group_members()
                except Exception as e:
                    QMessageBox.critical(self, "Error", str(e))
                    self.status.setText('Status: Error')
                    data = []

            self.data = data
            self._update_table()

            QMessageBox.information(self, "Done", f"Berhasil menemukan {len(data)} nomor!")
            self.status.setText(f'Status: Found {len(data)} numbers')
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
            self.status.setText('Status: Error')

    def _update_table(self):
        custom_name_prefix = self.custom_name.text()
        self.table.setRowCount(len(self.data))
        for i, d in enumerate(self.data):
            phone = d.get('phone')
            chat_preview = d.get('chat', '')

            # Apply custom name
            if custom_name_prefix:
                name = f"{custom_name_prefix} {i+1:02d}"
                d['name'] = name
            else:
                d['name'] = phone

            self.table.setItem(i, 0, QTableWidgetItem(d['name']))
            self.table.setItem(i, 1, QTableWidgetItem(phone))
            self.table.setItem(i, 2, QTableWidgetItem(chat_preview))

    def export_json(self):
        path = os.path.join(self.save_path, "contacts.json")
        exporter.export_json(self.data, path)
        QMessageBox.information(self, "Saved", f"JSON berhasil disimpan: {path}")

    def export_csv(self):
        path = os.path.join(self.save_path, "contacts.csv")
        exporter.export_csv(self.data, path)
        QMessageBox.information(self, "Saved", f"CSV berhasil disimpan: {path}")

    def export_vcf(self):
        path = os.path.join(self.save_path, "contacts.vcf")
        exporter.export_vcf(self.data, path)
        QMessageBox.information(self, "Saved", f"VCF berhasil disimpan: {path}")

    def export_txt(self):
        path = os.path.join(self.save_path, "contacts.txt")
        exporter.export_txt(self.data, path)
        QMessageBox.information(self, "Saved", f"TXT berhasil disimpan: {path}")

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = App()
    window.show()
    sys.exit(app.exec())
