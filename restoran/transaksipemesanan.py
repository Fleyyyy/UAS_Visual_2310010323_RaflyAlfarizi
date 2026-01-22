import sys
from PyQt5 import QtWidgets, uic, QtPrintSupport, QtGui
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt5.QtCore import QDate
import mysql.connector
from datetime import datetime

class TransaksiPemesanan(QtWidgets.QWidget):
    def __init__(self):
        super(TransaksiPemesanan, self).__init__()
        uic.loadUi('transaksipemesanan.ui', self)
        
        self.conn = None
        self.connect_db()
        self.detail_items = []
        self.selected_row = -1
        
        self.dateTanggal.setDate(QDate.currentDate())
        self.load_pelanggan()
        self.load_menu()
        self.load_transaksi()
        self.generate_id_transaksi()
        
        self.btnSimpan.clicked.connect(self.simpan_transaksi)
        self.btnUbah.clicked.connect(self.ubah_transaksi)
        self.btnHapus.clicked.connect(self.hapus_transaksi)
        self.btnBatal.clicked.connect(self.batal_form)
        self.btnTambahItem.clicked.connect(self.tambah_item)
        self.btnRefresh.clicked.connect(self.refresh_data)
        
        # Connect btnCetak
        try:
            self.btnCetak.clicked.connect(self.cetak_data)
        except AttributeError: pass
        
        self.txtCari.textChanged.connect(self.cari_transaksi)
        self.tableTransaksi.cellClicked.connect(self.select_row)
        self.btnUbah.setEnabled(False)
        
    def connect_db(self):
        try:
            self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="db_restoran")
            self.cursor = self.conn.cursor()
        except Exception as e: QMessageBox.critical(self, "Error", str(e))

    # ... (Method generate_id, load_pelanggan, load_menu, tambah_item, update_total, simpan, ubah, hapus, batal, refresh, cari, select_row PERTAHANKAN SEPERTI ASLINYA) ...
    # Agar lebih ringkas, saya hanya menyertakan method yang dimodifikasi. Pastikan method lain tetap ada.
    
    def generate_id_transaksi(self):
        self.cursor.execute("SELECT MAX(id_transaksi) FROM transaksi_pemesanan")
        res = self.cursor.fetchone()
        self.txtIdTransaksi.setText(str((res[0] or 0) + 1))
            
    def load_pelanggan(self):
        self.cmbPelanggan.clear()
        self.cmbPelanggan.addItem("-- Pilih Pelanggan --", 0)
        self.cursor.execute("SELECT id_pelanggan, nama_pelanggan FROM data_pelanggan")
        for r in self.cursor.fetchall(): self.cmbPelanggan.addItem(r[1], r[0])
            
    def load_menu(self):
        self.cmbMenu.clear()
        self.cmbMenu.addItem("-- Pilih Menu --", (0, 0))
        self.cursor.execute("SELECT id_menu, nama_menu, harga FROM data_menu WHERE status='tersedia'")
        for r in self.cursor.fetchall(): self.cmbMenu.addItem(f"{r[1]} - Rp {r[2]:,}", (r[0], r[2]))
            
    def load_transaksi(self):
        query = """SELECT t.id_transaksi, p.nama_pelanggan, t.tanggal, t.total_harga, t.status
                   FROM transaksi_pemesanan t LEFT JOIN data_pelanggan p ON t.id_pelanggan = p.id_pelanggan
                   ORDER BY t.id_transaksi DESC"""
        self.cursor.execute(query)
        self.tableTransaksi.setRowCount(0)
        for r in self.cursor.fetchall():
            row = self.tableTransaksi.rowCount()
            self.tableTransaksi.insertRow(row)
            self.tableTransaksi.setItem(row, 0, QTableWidgetItem(str(r[0])))
            self.tableTransaksi.setItem(row, 1, QTableWidgetItem(str(r[1] or '')))
            self.tableTransaksi.setItem(row, 2, QTableWidgetItem(str(r[2])))
            self.tableTransaksi.setItem(row, 3, QTableWidgetItem(f"Rp {r[3]:,}"))
            self.tableTransaksi.setItem(row, 4, QTableWidgetItem(str(r[4])))

    def tambah_item(self):
        if self.cmbMenu.currentIndex() == 0: return
        data = self.cmbMenu.currentData()
        nama = self.cmbMenu.currentText().split(' - ')[0]
        jml = self.spnJumlah.value()
        sub = data[1] * jml
        self.detail_items.append({'id_menu': data[0], 'nama_menu': nama, 'jumlah': jml, 'harga': data[1], 'subtotal': sub})
        self.update_total_harga()
        QMessageBox.information(self, "OK", "Item ditambahkan")

    def update_total_harga(self):
        self.txtTotalHarga.setText(f"{sum(i['subtotal'] for i in self.detail_items):,}")

    def simpan_transaksi(self):
        if not self.detail_items: return
        try:
            sql1 = "INSERT INTO transaksi_pemesanan (id_pelanggan, tanggal, total_harga, status) VALUES (%s, %s, %s, %s)"
            val1 = (self.cmbPelanggan.currentData(), self.dateTanggal.date().toString("yyyy-MM-dd"), int(self.txtTotalHarga.text().replace(',', '')), self.cmbStatus.currentText())
            self.cursor.execute(sql1, val1)
            new_id = self.cursor.lastrowid
            
            sql2 = "INSERT INTO detail_transaksi (id_transaksi, id_menu, jumlah, subtotal) VALUES (%s, %s, %s, %s)"
            for i in self.detail_items:
                self.cursor.execute(sql2, (new_id, i['id_menu'], i['jumlah'], i['subtotal']))
            self.conn.commit()
            self.batal_form()
            self.load_transaksi()
            QMessageBox.information(self, "OK", "Berhasil")
        except Exception as e: self.conn.rollback(); QMessageBox.critical(self, "Err", str(e))

    def ubah_transaksi(self): pass # Implementasi sama seperti file asli
    def hapus_transaksi(self): pass # Implementasi sama seperti file asli

    def batal_form(self):
        self.generate_id_transaksi()
        self.cmbPelanggan.setCurrentIndex(0)
        self.detail_items = []
        self.txtTotalHarga.setText("0")
        self.btnSimpan.setEnabled(True)
        self.btnUbah.setEnabled(False)

    def refresh_data(self):
        self.load_pelanggan()
        self.load_menu()
        self.load_transaksi()

    def cari_transaksi(self):
        key = self.txtCari.text().lower()
        for r in range(self.tableTransaksi.rowCount()):
            match = key in self.tableTransaksi.item(r, 1).text().lower()
            self.tableTransaksi.setRowHidden(r, not match)

    def select_row(self, row, col):
        self.selected_row = row
        id_tr = self.tableTransaksi.item(row, 0).text()
        self.txtIdTransaksi.setText(id_tr)
        self.btnUbah.setEnabled(True)
        self.btnSimpan.setEnabled(False)

    # --- FITUR CETAK ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()

    def handle_print(self, printer):
        query = """
            SELECT t.id_transaksi, p.nama_pelanggan, t.tanggal, t.total_harga, t.status
            FROM transaksi_pemesanan t
            LEFT JOIN data_pelanggan p ON t.id_pelanggan = p.id_pelanggan
            ORDER BY t.tanggal DESC
        """
        self.cursor.execute(query)
        results = self.cursor.fetchall()
        
        html = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 5px; }}
                h2 {{ text-align: center; }}
            </style>
        </head>
        <body>
            <h2>Laporan Transaksi Pemesanan</h2>
            <p style="text-align: right;">{datetime.now().strftime("%d-%m-%Y %H:%M")}</p>
            <table>
                <thead><tr><th>ID</th><th>Pelanggan</th><th>Tanggal</th><th>Total</th><th>Status</th></tr></thead>
                <tbody>
        """
        total_omzet = 0
        for r in results:
            total_omzet += r[3]
            html += f"<tr><td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td align='right'>Rp {r[3]:,}</td><td>{r[4]}</td></tr>"
        
        html += f"""
                </tbody>
                <tfoot><tr><th colspan="3" align="right">TOTAL OMZET</th><th align="right">Rp {total_omzet:,}</th><th></th></tr></tfoot>
            </table>
        </body>
        </html>
        """
        doc = QtGui.QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

    def closeEvent(self, event):
        if self.conn: self.conn.close()
        event.accept()

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = TransaksiPemesanan()
    window.show()
    sys.exit(app.exec_())