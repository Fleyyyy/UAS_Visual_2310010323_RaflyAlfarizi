import sys
import mysql.connector
from PyQt5 import uic, QtPrintSupport, QtGui
from PyQt5.QtWidgets import QApplication, QWidget, QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
import datetime

class DetailTransaksiApp(QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('detailtransaksi.ui', self)
        
        self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="db_restoran")
        self.cursor = self.conn.cursor()
        
        self.btnTambah.clicked.connect(self.tambah_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.batal)
        
        # Connect btnCetak
        try:
            self.btnCetak.clicked.connect(self.cetak_data)
        except AttributeError: pass
            
        self.tblDetailTransaksi.cellClicked.connect(self.table_clicked)
        self.txtCari.textChanged.connect(self.cari_data)
        self.spinJumlah.valueChanged.connect(self.hitung_subtotal)
        self.cmbIdMenu.currentIndexChanged.connect(self.hitung_subtotal)
        
        self.load_data()
        self.load_transaksi_combo()
        self.load_menu_combo()

    def load_transaksi_combo(self):
        self.cmbIdTransaksi.clear()
        self.cursor.execute("SELECT id_transaksi FROM transaksi_pemesanan")
        for r in self.cursor.fetchall(): self.cmbIdTransaksi.addItem(str(r[0]), r[0])

    def load_menu_combo(self):
        self.cmbIdMenu.clear()
        self.cursor.execute("SELECT id_menu, nama_menu, harga FROM data_menu WHERE status='tersedia'")
        for r in self.cursor.fetchall(): self.cmbIdMenu.addItem(f"{r[1]}", {'id': r[0], 'harga': r[2]})

    def hitung_subtotal(self):
        if self.cmbIdMenu.currentIndex() >= 0:
            data = self.cmbIdMenu.currentData()
            self.txtSubtotal.setText(str(data['harga'] * self.spinJumlah.value()))

    def load_data(self):
        query = """SELECT dt.id_detail, dt.id_transaksi, m.nama_menu, dt.jumlah, dt.subtotal 
                   FROM detail_transaksi dt LEFT JOIN data_menu m ON dt.id_menu = m.id_menu 
                   ORDER BY dt.id_detail DESC"""
        self.cursor.execute(query)
        res = self.cursor.fetchall()
        self.tblDetailTransaksi.setRowCount(0)
        for r, row in enumerate(res):
            self.tblDetailTransaksi.insertRow(r)
            for c, val in enumerate(row):
                if c == 4: val = f"Rp {val:,}"
                self.tblDetailTransaksi.setItem(r, c, QTableWidgetItem(str(val)))

    def tambah_data(self):
        try:
            sql = "INSERT INTO detail_transaksi (id_transaksi, id_menu, jumlah, subtotal) VALUES (%s, %s, %s, %s)"
            val = (self.cmbIdTransaksi.currentData(), self.cmbIdMenu.currentData()['id'], self.spinJumlah.value(), int(self.txtSubtotal.text()))
            self.cursor.execute(sql, val)
            self.conn.commit()
            self.load_data()
            self.batal()
        except Exception as e: QMessageBox.critical(self, "Err", str(e))

    def ubah_data(self):
        if not self.txtIdDetail.text(): return
        try:
            sql = "UPDATE detail_transaksi SET id_transaksi=%s, id_menu=%s, jumlah=%s, subtotal=%s WHERE id_detail=%s"
            val = (self.cmbIdTransaksi.currentData(), self.cmbIdMenu.currentData()['id'], self.spinJumlah.value(), int(self.txtSubtotal.text()), self.txtIdDetail.text())
            self.cursor.execute(sql, val)
            self.conn.commit()
            self.load_data()
            self.batal()
        except Exception as e: QMessageBox.critical(self, "Err", str(e))

    def hapus_data(self):
        if not self.txtIdDetail.text(): return
        if QMessageBox.question(self, "Hapus", "Yakin?") == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM detail_transaksi WHERE id_detail=%s", (self.txtIdDetail.text(),))
            self.conn.commit()
            self.load_data()
            self.batal()

    def batal(self):
        self.txtIdDetail.clear()
        self.spinJumlah.setValue(1)
        self.txtSubtotal.clear()

    def table_clicked(self, row, col):
        self.txtIdDetail.setText(self.tblDetailTransaksi.item(row, 0).text())
        
        id_tr = int(self.tblDetailTransaksi.item(row, 1).text())
        idx = self.cmbIdTransaksi.findData(id_tr)
        if idx >= 0: self.cmbIdTransaksi.setCurrentIndex(idx)
        
        nama_menu = self.tblDetailTransaksi.item(row, 2).text()
        idx = self.cmbIdMenu.findText(nama_menu)
        if idx >= 0: self.cmbIdMenu.setCurrentIndex(idx)
        
        self.spinJumlah.setValue(int(self.tblDetailTransaksi.item(row, 3).text()))

    def cari_data(self):
        pass # Implementasi pencarian standar

    # --- FITUR CETAK ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()
        
    def handle_print(self, printer):
        query = """SELECT dt.id_detail, dt.id_transaksi, m.nama_menu, dt.jumlah, dt.subtotal 
                   FROM detail_transaksi dt LEFT JOIN data_menu m ON dt.id_menu = m.id_menu 
                   ORDER BY dt.id_transaksi ASC"""
        self.cursor.execute(query)
        results = self.cursor.fetchall()
        
        html = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 5px; }}
            </style>
        </head>
        <body>
            <h2 style="text-align: center;">Laporan Detail Transaksi</h2>
            <p>Tanggal: {datetime.datetime.now().strftime("%d-%m-%Y")}</p>
            <table>
                <thead><tr><th>ID Detail</th><th>ID Transaksi</th><th>Menu</th><th>Jml</th><th>Subtotal</th></tr></thead>
                <tbody>
        """
        for r in results:
            html += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td align='center'>{r[3]}</td><td align='right'>Rp {r[4]:,}</td></tr>"
        
        html += "</tbody></table></body></html>"
        doc = QtGui.QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def closeEvent(self, event):
        if self.conn: self.conn.close()
        event.accept()

if __name__ == '__main__':
    app = QApplication(sys.argv)
    window = DetailTransaksiApp()
    window.show()
    sys.exit(app.exec_())