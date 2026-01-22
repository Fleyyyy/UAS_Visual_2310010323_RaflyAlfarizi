import sys
import mysql.connector
from PyQt5 import QtWidgets, uic, QtPrintSupport, QtGui
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
from PyQt5.QtGui import QColor
import datetime

class FormStok(QtWidgets.QWidget):
    def __init__(self):
        super(FormStok, self).__init__()
        uic.loadUi('datastok.ui', self)
        self.koneksi_database()
        
        # Init widgets explicitly to avoid findChild issues if names match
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
        except: pass

        self.txtCari.textChanged.connect(self.cari_data)
        self.tableStok.cellClicked.connect(self.pilih_data)
        
        self.btnUbah.setEnabled(False)
        self.load_supplier()
        self.load_data()
        
    def koneksi_database(self):
        self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="db_restoran")
        self.cursor = self.conn.cursor()
    
    def load_supplier(self):
        self.cmbSupplier.clear()
        self.cmbSupplier.addItem("-- Pilih Supplier --", 0)
        self.cursor.execute("SELECT id_supplier, nama_supplier FROM data_supplier")
        for s in self.cursor.fetchall():
            self.cmbSupplier.addItem(s[1], s[0])
            
    def load_data(self):
        query = """SELECT s.id_stok, s.nama_bahan, s.jumlah, s.satuan, s.stok_minimum, sup.nama_supplier
                   FROM data_stok s LEFT JOIN data_supplier sup ON s.id_supplier = sup.id_supplier
                   ORDER BY s.id_stok DESC"""
        self.cursor.execute(query)
        data = self.cursor.fetchall()
        self.tableStok.setRowCount(0)
        for row, row_data in enumerate(data):
            self.tableStok.insertRow(row)
            for col, val in enumerate(row_data):
                item = QTableWidgetItem(str(val) if val else "-")
                item.setTextAlignment(Qt.AlignCenter)
                if col == 2 and int(val) < int(row_data[4]): # Cek Stok Min
                    item.setBackground(QColor(255, 200, 200))
                self.tableStok.setItem(row, col, item)
        self.tableStok.resizeColumnsToContents()

    def simpan_data(self):
        # ... (Kode simpan tetap sama, disederhanakan untuk brevity di jawaban ini)
        if not self.txtNamaBahan.text(): return
        try:
            query = "INSERT INTO data_stok (nama_bahan, jumlah, satuan, stok_minimum, id_supplier) VALUES (%s, %s, %s, %s, %s)"
            vals = (self.txtNamaBahan.text(), self.spnJumlah.value(), self.cmbSatuan.currentText(), self.spnStokMin.value(), self.cmbSupplier.currentData())
            self.cursor.execute(query, vals)
            self.conn.commit()
            self.batal()
            self.load_data()
        except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def ubah_data(self):
        if not self.txtIdStok.text(): return
        try:
            query = "UPDATE data_stok SET nama_bahan=%s, jumlah=%s, satuan=%s, stok_minimum=%s, id_supplier=%s WHERE id_stok=%s"
            vals = (self.txtNamaBahan.text(), self.spnJumlah.value(), self.cmbSatuan.currentText(), self.spnStokMin.value(), self.cmbSupplier.currentData(), self.txtIdStok.text())
            self.cursor.execute(query, vals)
            self.conn.commit()
            self.batal()
            self.load_data()
        except Exception as e: QMessageBox.critical(self, "Error", str(e))

    def hapus_data(self):
        if not self.txtIdStok.text(): return
        if QMessageBox.question(self, 'Hapus', 'Yakin?') == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM data_stok WHERE id_stok=%s", (self.txtIdStok.text(),))
            self.conn.commit()
            self.batal()
            self.load_data()

    def pilih_data(self, row):
        self.txtIdStok.setText(self.tableStok.item(row, 0).text())
        self.txtNamaBahan.setText(self.tableStok.item(row, 1).text())
        self.spnJumlah.setValue(int(self.tableStok.item(row, 2).text()))
        index = self.cmbSatuan.findText(self.tableStok.item(row, 3).text())
        if index >= 0: self.cmbSatuan.setCurrentIndex(index)
        self.spnStokMin.setValue(int(self.tableStok.item(row, 4).text()))
        
        supplier_name = self.tableStok.item(row, 5).text()
        idx = self.cmbSupplier.findText(supplier_name)
        if idx >= 0: self.cmbSupplier.setCurrentIndex(idx)
        
        self.btnSimpan.setEnabled(False)
        self.btnUbah.setEnabled(True)

    def batal(self):
        self.txtIdStok.clear()
        self.txtNamaBahan.clear()
        self.spnJumlah.setValue(0)
        self.spnStokMin.setValue(0)
        self.cmbSupplier.setCurrentIndex(0)
        self.btnSimpan.setEnabled(True)
        self.btnUbah.setEnabled(False)

    def cari_data(self):
        key = f"%{self.txtCari.text()}%"
        query = """SELECT s.id_stok, s.nama_bahan, s.jumlah, s.satuan, s.stok_minimum, sup.nama_supplier
                   FROM data_stok s LEFT JOIN data_supplier sup ON s.id_supplier = sup.id_supplier
                   WHERE s.nama_bahan LIKE %s"""
        self.cursor.execute(query, (key,))
        data = self.cursor.fetchall()
        self.tableStok.setRowCount(0)
        for row, row_data in enumerate(data):
            self.tableStok.insertRow(row)
            for col, val in enumerate(row_data):
                self.tableStok.setItem(row, col, QTableWidgetItem(str(val)))

    # --- FUNGSI CETAK ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()
        
    def handle_print(self, printer):
        # Query dengan Join agar nama supplier muncul, bukan ID
        query = """SELECT s.id_stok, s.nama_bahan, s.jumlah, s.satuan, s.stok_minimum, sup.nama_supplier
                   FROM data_stok s LEFT JOIN data_supplier sup ON s.id_supplier = sup.id_supplier
                   ORDER BY s.id_stok ASC"""
        self.cursor.execute(query)
        results = self.cursor.fetchall()
        
        html = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 6px; text-align: center; }}
                th {{ background-color: #ddd; }}
                h2 {{ text-align: center; }}
            </style>
        </head>
        <body>
            <h2>Laporan Data Stok Bahan</h2>
            <p style="text-align: right;">Dicetak: {datetime.datetime.now().strftime("%d-%m-%Y %H:%M")}</p>
            <table>
                <thead>
                    <tr><th>ID</th><th>Nama Bahan</th><th>Jml</th><th>Satuan</th><th>Min</th><th>Supplier</th></tr>
                </thead>
                <tbody>
        """
        for r in results:
            # Highlight jika stok kurang dari minimum
            bg_color = "white"
            if r[2] < r[4]: bg_color = "#ffcccc" # Merah muda
            
            html += f"""
            <tr style="background-color: {bg_color};">
                <td>{r[0]}</td><td>{r[1]}</td><td>{r[2]}</td><td>{r[3]}</td><td>{r[4]}</td><td>{r[5] or '-'}</td>
            </tr>"""
            
        html += "</tbody></table></body></html>"
        
        doc = QtGui.QTextDocument()
        doc.setHtml(html)
        doc.print_(printer)

if __name__ == '__main__':
    app = QtWidgets.QApplication(sys.argv)
    window = FormStok()
    window.show()
    sys.exit(app.exec_())