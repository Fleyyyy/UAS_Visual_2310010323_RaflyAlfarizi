import sys
import mysql.connector
from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QTableWidgetItem, QHeaderView
from PyQt5 import QtPrintSupport, QtGui
from PyQt5.uic import loadUi
from PyQt5.QtCore import Qt
import datetime

class DataSupplierApp(QWidget):
    def __init__(self):
        super().__init__()
        loadUi('datasupplier.ui', self)
        self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="db_restoran")
        self.cursor = self.conn.cursor()
        
        self.setup_table()
        self.load_data()
        
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.batal)
        self.btnRefresh.clicked.connect(self.load_data)
        
        # Connect btnCetak
        try:
            self.btnCetak.clicked.connect(self.cetak_data)
        except AttributeError:
            pass
            
        self.txtCari.textChanged.connect(self.cari_data)
        self.tableSupplier.cellClicked.connect(self.on_table_click)
        
    def setup_table(self):
        self.tableSupplier.setColumnCount(5)
        self.tableSupplier.setHorizontalHeaderLabels(["ID", "Nama Supplier", "Kontak", "Alamat", "Riwayat"])
        self.tableSupplier.horizontalHeader().setSectionResizeMode(1, QHeaderView.Stretch)

    def load_data(self):
        self.cursor.execute("SELECT * FROM data_supplier ORDER BY id_supplier ASC")
        results = self.cursor.fetchall()
        self.tableSupplier.setRowCount(0)
        for r_idx, row in enumerate(results):
            self.tableSupplier.insertRow(r_idx)
            for c_idx, val in enumerate(row):
                self.tableSupplier.setItem(r_idx, c_idx, QTableWidgetItem(str(val)))
        self.batal()

    def simpan_data(self):
        if not self.txtNamaSupplier.text(): return
        try:
            sql = "INSERT INTO data_supplier (nama_supplier, kontak, alamat, riwayat_pembelian) VALUES (%s, %s, %s, %s)"
            val = (self.txtNamaSupplier.text(), self.txtKontak.text(), self.txtAlamat.toPlainText(), self.txtRiwayat.toPlainText())
            self.cursor.execute(sql, val)
            self.conn.commit()
            self.load_data()
        except Exception as e: QMessageBox.critical(self, "Err", str(e))

    def ubah_data(self):
        if not self.txtIdSupplier.text(): return
        try:
            sql = "UPDATE data_supplier SET nama_supplier=%s, kontak=%s, alamat=%s, riwayat_pembelian=%s WHERE id_supplier=%s"
            val = (self.txtNamaSupplier.text(), self.txtKontak.text(), self.txtAlamat.toPlainText(), self.txtRiwayat.toPlainText(), self.txtIdSupplier.text())
            self.cursor.execute(sql, val)
            self.conn.commit()
            self.load_data()
        except Exception as e: QMessageBox.critical(self, "Err", str(e))

    def hapus_data(self):
        if not self.txtIdSupplier.text(): return
        if QMessageBox.question(self, "Hapus", "Yakin?") == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM data_supplier WHERE id_supplier=%s", (self.txtIdSupplier.text(),))
            self.conn.commit()
            self.load_data()

    def batal(self):
        self.txtIdSupplier.clear()
        self.txtNamaSupplier.clear()
        self.txtKontak.clear()
        self.txtAlamat.clear()
        self.txtRiwayat.clear()

    def cari_data(self):
        key = f"%{self.txtCari.text()}%"
        self.cursor.execute("SELECT * FROM data_supplier WHERE nama_supplier LIKE %s", (key,))
        results = self.cursor.fetchall()
        self.tableSupplier.setRowCount(0)
        for r_idx, row in enumerate(results):
            self.tableSupplier.insertRow(r_idx)
            for c_idx, val in enumerate(row):
                self.tableSupplier.setItem(r_idx, c_idx, QTableWidgetItem(str(val)))

    def on_table_click(self, row, col):
        self.txtIdSupplier.setText(self.tableSupplier.item(row, 0).text())
        self.txtNamaSupplier.setText(self.tableSupplier.item(row, 1).text())
        self.txtKontak.setText(self.tableSupplier.item(row, 2).text())
        self.txtAlamat.setPlainText(self.tableSupplier.item(row, 3).text())
        self.txtRiwayat.setPlainText(self.tableSupplier.item(row, 4).text())

    # --- FITUR CETAK ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()
        
    def handle_print(self, printer):
        self.cursor.execute("SELECT * FROM data_supplier")
        results = self.cursor.fetchall()
        
        html = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 6px; }}
                th {{ background-color: #eee; }}
            </style>
        </head>
        <body>
            <h2 style="text-align: center;">Laporan Data Supplier</h2>
            <p style="text-align: right;">{datetime.datetime.now().strftime("%d %B %Y")}</p>
            <table>
                <thead><tr><th>ID</th><th>Nama Supplier</th><th>Kontak</th><th>Alamat</th></tr></thead>
                <tbody>
        """
        for r in results:
            html += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td></tr>"
        
        html += "</tbody></table></body></html>"
        
        doc = QtGui.QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def closeEvent(self, event):
        if self.conn: self.conn.close()
        event.accept()

if __name__ == "__main__":
    app = QApplication(sys.argv)
    window = DataSupplierApp()
    window.show()
    sys.exit(app.exec_())