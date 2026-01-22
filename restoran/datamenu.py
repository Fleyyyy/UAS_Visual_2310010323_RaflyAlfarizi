import sys
from PyQt5 import QtWidgets, uic, QtPrintSupport, QtGui
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
import mysql.connector
from mysql.connector import Error
import datetime

class FormMenu(QtWidgets.QWidget):
    def __init__(self):
        super(FormMenu, self).__init__()
        # Load UI file
        uic.loadUi('datamenu.ui', self)
        
        # Koneksi database
        self.conn = None
        self.connect_database()
        
        # Setup table
        self.setup_table()
        
        # Connect buttons to functions
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.batal)
        self.btnRefresh.clicked.connect(self.load_data)
        
        # Connect tombol Cetak (Pastikan ada tombol btnCetak di UI)
        try:
            self.btnCetak.clicked.connect(self.cetak_data)
        except AttributeError:
            print("Warning: btnCetak belum ada di file .ui")

        # Connect search function
        self.txtCari.textChanged.connect(self.cari_data)
        
        # Connect table selection
        self.tableMenu.cellClicked.connect(self.tampil_data_terpilih)
        
        # Load initial data
        self.load_data()
        self.set_button_state('input')
    
    def connect_database(self):
        """Koneksi ke database MySQL"""
        try:
            self.conn = mysql.connector.connect(
                host='127.0.0.1',
                database='db_restoran',
                user='root',
                password=''  # Sesuaikan password
            )
        except Error as e:
            QMessageBox.critical(self, "Error", f"Gagal terhubung ke database:\n{e}")
    
    def setup_table(self):
        self.tableMenu.setColumnCount(5)
        self.tableMenu.setHorizontalHeaderLabels(['ID', 'Nama Menu', 'Kategori', 'Harga', 'Status'])
        self.tableMenu.setSelectionBehavior(QtWidgets.QAbstractItemView.SelectRows)
        self.tableMenu.setEditTriggers(QtWidgets.QAbstractItemView.NoEditTriggers)
    
    def load_data(self):
        try:
            cursor = self.conn.cursor()
            query = "SELECT id_menu, nama_menu, kategori, harga, status FROM data_menu ORDER BY id_menu"
            cursor.execute(query)
            results = cursor.fetchall()
            
            self.tableMenu.setRowCount(0)
            
            for row_number, row_data in enumerate(results):
                self.tableMenu.insertRow(row_number)
                for column_number, data in enumerate(row_data):
                    if column_number == 3:  # Format harga
                        item = QTableWidgetItem(f"Rp {data:,}")
                    else:
                        item = QTableWidgetItem(str(data))
                    item.setTextAlignment(Qt.AlignCenter)
                    self.tableMenu.setItem(row_number, column_number, item)
            cursor.close()
            self.batal()
        except Error as e:
            QMessageBox.critical(self, "Error", f"Gagal memuat data:\n{e}")
    
    def simpan_data(self):
        if not self.txtNamaMenu.text().strip():
            QMessageBox.warning(self, "Peringatan", "Nama menu harus diisi!")
            return
        
        try:
            cursor = self.conn.cursor()
            query = "INSERT INTO data_menu (nama_menu, kategori, harga, status) VALUES (%s, %s, %s, %s)"
            values = (self.txtNamaMenu.text().strip(), self.cmbKategori.currentText(), 
                      self.spnHarga.value(), self.cmbStatus.currentText())
            cursor.execute(query, values)
            self.conn.commit()
            cursor.close()
            QMessageBox.information(self, "Sukses", "Data berhasil disimpan!")
            self.load_data()
        except Error as e:
            QMessageBox.critical(self, "Error", f"Gagal menyimpan data:\n{e}")
    
    def ubah_data(self):
        if not self.txtIdMenu.text():
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan diubah!")
            return
        try:
            cursor = self.conn.cursor()
            query = "UPDATE data_menu SET nama_menu=%s, kategori=%s, harga=%s, status=%s WHERE id_menu=%s"
            values = (self.txtNamaMenu.text().strip(), self.cmbKategori.currentText(), 
                      self.spnHarga.value(), self.cmbStatus.currentText(), int(self.txtIdMenu.text()))
            cursor.execute(query, values)
            self.conn.commit()
            cursor.close()
            QMessageBox.information(self, "Sukses", "Data berhasil diubah!")
            self.load_data()
        except Error as e:
            QMessageBox.critical(self, "Error", f"Gagal mengubah data:\n{e}")
    
    def hapus_data(self):
        if not self.txtIdMenu.text():
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan dihapus!")
            return
        reply = QMessageBox.question(self, 'Konfirmasi', 'Yakin ingin menghapus?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            try:
                cursor = self.conn.cursor()
                cursor.execute("DELETE FROM data_menu WHERE id_menu=%s", (self.txtIdMenu.text(),))
                self.conn.commit()
                cursor.close()
                QMessageBox.information(self, "Sukses", "Data berhasil dihapus!")
                self.load_data()
            except Error as e:
                QMessageBox.critical(self, "Error", f"Gagal menghapus data:\n{e}")
    
    def batal(self):
        self.txtIdMenu.clear()
        self.txtNamaMenu.clear()
        self.cmbKategori.setCurrentIndex(0)
        self.spnHarga.setValue(0)
        self.cmbStatus.setCurrentIndex(0)
        self.txtCari.clear()
        self.set_button_state('input')
    
    def cari_data(self):
        search_text = self.txtCari.text().lower()
        for row in range(self.tableMenu.rowCount()):
            match = False
            for col in range(self.tableMenu.columnCount()):
                item = self.tableMenu.item(row, col)
                if item and search_text in item.text().lower():
                    match = True
                    break
            self.tableMenu.setRowHidden(row, not match)
    
    def tampil_data_terpilih(self, row, column):
        self.txtIdMenu.setText(self.tableMenu.item(row, 0).text())
        self.txtNamaMenu.setText(self.tableMenu.item(row, 1).text())
        kategori = self.tableMenu.item(row, 2).text()
        index = self.cmbKategori.findText(kategori)
        if index >= 0: self.cmbKategori.setCurrentIndex(index)
        harga = int(self.tableMenu.item(row, 3).text().replace('Rp ', '').replace(',', ''))
        self.spnHarga.setValue(harga)
        status = self.tableMenu.item(row, 4).text()
        index = self.cmbStatus.findText(status)
        if index >= 0: self.cmbStatus.setCurrentIndex(index)
        self.set_button_state('edit')
    
    def set_button_state(self, state):
        self.btnSimpan.setEnabled(state == 'input')
        self.btnUbah.setEnabled(state != 'input')
    
    # --- FUNGSI CETAK PDF ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()
        
    def handle_print(self, printer):
        cursor = self.conn.cursor()
        cursor.execute("SELECT * FROM data_menu")
        results = cursor.fetchall()
        
        # HTML Content
        html = """
        <html>
        <head>
        <style>
            table { border-collapse: collapse; width: 100%; }
            th, td { border: 1px solid black; padding: 8px; text-align: left; }
            th { background-color: #f2f2f2; }
            h2 { text-align: center; }
            .date { text-align: right; font-size: 12px; margin-bottom: 20px; }
        </style>
        </head>
        <body>
            <h2>Laporan Data Menu Restoran</h2>
            <div class="date">Tanggal Cetak: """ + datetime.datetime.now().strftime("%d-%m-%Y %H:%M") + """</div>
            <table>
                <thead>
                    <tr>
                        <th>ID</th>
                        <th>Nama Menu</th>
                        <th>Kategori</th>
                        <th>Harga</th>
                        <th>Status</th>
                    </tr>
                </thead>
                <tbody>
        """
        
        for row in results:
            html += f"""
                <tr>
                    <td>{row[0]}</td>
                    <td>{row[1]}</td>
                    <td>{row[2]}</td>
                    <td>Rp {row[3]:,}</td>
                    <td>{row[4]}</td>
                </tr>
            """
            
        html += """
                </tbody>
            </table>
        </body>
        </html>
        """
        
        document = QtGui.QTextDocument()
        document.setHtml(html)
        document.print_(printer)

    def closeEvent(self, event):
        if self.conn and self.conn.is_connected():
            self.conn.close()
        event.accept()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = FormMenu()
    window.show()
    sys.exit(app.exec_())