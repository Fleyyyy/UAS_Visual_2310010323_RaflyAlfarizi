import sys
import mysql.connector
from PyQt5 import QtWidgets, uic, QtPrintSupport, QtGui
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
import datetime

class FormPelanggan(QtWidgets.QWidget):
    def __init__(self):
        super(FormPelanggan, self).__init__()
        uic.loadUi('datapelanggan.ui', self)
        self.koneksi_database()
        
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.batal)
        self.btnRefresh.clicked.connect(self.load_data)
        
        # Connect btnCetak
        try:
            self.btnCetak = self.findChild(QtWidgets.QPushButton, 'btnCetak')
            if self.btnCetak:
                self.btnCetak.clicked.connect(self.cetak_data)
        except:
            pass

        self.txtCari.textChanged.connect(self.cari_data)
        self.tablePelanggan.cellClicked.connect(self.pilih_data)
        self.btnUbah.setEnabled(False)
        self.load_data()
        
    def koneksi_database(self):
        try:
            self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="db_restoran")
            self.cursor = self.conn.cursor()
        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Error", f"Gagal koneksi database: {err}")
    
    def load_data(self):
        try:
            query = "SELECT id_pelanggan, nama_pelanggan, no_telp, email, alamat FROM data_pelanggan ORDER BY id_pelanggan DESC"
            self.cursor.execute(query)
            data = self.cursor.fetchall()
            self.tablePelanggan.setRowCount(0)
            for row, row_data in enumerate(data):
                self.tablePelanggan.insertRow(row)
                for col, val in enumerate(row_data):
                    item = QTableWidgetItem(str(val) if val else "")
                    item.setTextAlignment(Qt.AlignCenter)
                    self.tablePelanggan.setItem(row, col, item)
            self.tablePelanggan.resizeColumnsToContents()
        except mysql.connector.Error as err:
            QMessageBox.critical(self, "Error", f"Gagal load data: {err}")

    def simpan_data(self):
        nama = self.txtNamaPelanggan.text().strip()
        if not nama: return
        try:
            query = "INSERT INTO data_pelanggan (nama_pelanggan, no_telp, email, alamat) VALUES (%s, %s, %s, %s)"
            vals = (nama, self.txtNoTelp.text(), self.txtEmail.text(), self.txtAlamat.toPlainText())
            self.cursor.execute(query, vals)
            self.conn.commit()
            QMessageBox.information(self, "Sukses", "Disimpan!")
            self.batal()
            self.load_data()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))

    def ubah_data(self):
        id_plg = self.txtIdPelanggan.text()
        if not id_plg: return
        try:
            query = "UPDATE data_pelanggan SET nama_pelanggan=%s, no_telp=%s, email=%s, alamat=%s WHERE id_pelanggan=%s"
            vals = (self.txtNamaPelanggan.text(), self.txtNoTelp.text(), self.txtEmail.text(), self.txtAlamat.toPlainText(), id_plg)
            self.cursor.execute(query, vals)
            self.conn.commit()
            QMessageBox.information(self, "Sukses", "Diubah!")
            self.batal()
            self.load_data()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))

    def hapus_data(self):
        id_plg = self.txtIdPelanggan.text()
        if not id_plg: return
        if QMessageBox.question(self, 'Hapus', 'Yakin?') == QMessageBox.Yes:
            try:
                self.cursor.execute("DELETE FROM data_pelanggan WHERE id_pelanggan=%s", (id_plg,))
                self.conn.commit()
                QMessageBox.information(self, "Sukses", "Dihapus!")
                self.batal()
                self.load_data()
            except mysql.connector.Error as e:
                QMessageBox.critical(self, "Error", str(e))

    def pilih_data(self, row):
        self.txtIdPelanggan.setText(self.tablePelanggan.item(row, 0).text())
        self.txtNamaPelanggan.setText(self.tablePelanggan.item(row, 1).text())
        self.txtNoTelp.setText(self.tablePelanggan.item(row, 2).text())
        self.txtEmail.setText(self.tablePelanggan.item(row, 3).text())
        self.txtAlamat.setPlainText(self.tablePelanggan.item(row, 4).text())
        self.btnSimpan.setEnabled(False)
        self.btnUbah.setEnabled(True)

    def batal(self):
        self.txtIdPelanggan.clear()
        self.txtNamaPelanggan.clear()
        self.txtNoTelp.clear()
        self.txtEmail.clear()
        self.txtAlamat.clear()
        self.btnSimpan.setEnabled(True)
        self.btnUbah.setEnabled(False)

    def cari_data(self):
        key = f"%{self.txtCari.text()}%"
        self.cursor.execute("SELECT * FROM data_pelanggan WHERE nama_pelanggan LIKE %s OR no_telp LIKE %s", (key, key))
        data = self.cursor.fetchall()
        self.tablePelanggan.setRowCount(0)
        for row, row_data in enumerate(data):
            self.tablePelanggan.insertRow(row)
            for col, val in enumerate(row_data):
                self.tablePelanggan.setItem(row, col, QTableWidgetItem(str(val)))

    # --- FITUR CETAK ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()
        
    def handle_print(self, printer):
        self.cursor.execute("SELECT * FROM data_pelanggan")
        results = self.cursor.fetchall()
        
        html = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 6px; }}
                h2 {{ text-align: center; }}
            </style>
        </head>
        <body>
            <h2>Laporan Data Pelanggan</h2>
            <p style="text-align: right;">Tanggal: {datetime.datetime.now().strftime("%d-%m-%Y")}</p>
            <table>
                <thead><tr><th>ID</th><th>Nama</th><th>Telp</th><th>Email</th><th>Alamat</th></tr></thead>
                <tbody>
        """
        for r in results:
            html += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td></tr>"
        html += "</tbody></table></body></html>"
        
        doc = QtGui.QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = FormPelanggan()
    window.show()
    sys.exit(app.exec_())