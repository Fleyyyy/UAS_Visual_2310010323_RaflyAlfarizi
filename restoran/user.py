import sys
import mysql.connector
from PyQt5 import QtWidgets, uic, QtPrintSupport, QtGui
from PyQt5.QtWidgets import QMessageBox, QTableWidgetItem
from PyQt5.QtCore import Qt
import datetime

class FormUser(QtWidgets.QWidget):
    def __init__(self):
        super(FormUser, self).__init__()
        uic.loadUi('user.ui', self)
        
        self.connect_db()
        self.mode = "tambah"
        
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.mode_ubah)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.batal)
        self.btnRefresh.clicked.connect(self.load_data)
        
        # Connect btnCetak
        try:
            self.btnCetak.clicked.connect(self.cetak_data)
        except AttributeError: pass
        
        self.txtCari.textChanged.connect(self.cari_data)
        self.tableUser.cellClicked.connect(self.pilih_data)
        
        self.load_data()
        self.set_mode_tambah()
        
    def connect_db(self):
        try:
            self.conn = mysql.connector.connect(host="localhost", user="root", password="", database="db_restoran")
            self.cursor = self.conn.cursor()
        except Exception as e: sys.exit(1)
            
    def load_data(self):
        query = "SELECT id_user, username, fullname, role, email, no_telp, status FROM data_user ORDER BY id_user"
        self.cursor.execute(query)
        data = self.cursor.fetchall()
        self.tableUser.setRowCount(0)
        for r, row in enumerate(data):
            self.tableUser.insertRow(r)
            for c, val in enumerate(row):
                self.tableUser.setItem(r, c, QTableWidgetItem(str(val)))
            
    def cari_data(self):
        key = self.txtCari.text().lower()
        for r in range(self.tableUser.rowCount()):
            match = any(key in self.tableUser.item(r, c).text().lower() for c in range(self.tableUser.columnCount()))
            self.tableUser.setRowHidden(r, not match)
            
    def pilih_data(self, row, col):
        self.txtIdUser.setText(self.tableUser.item(row, 0).text())
        self.txtUsername.setText(self.tableUser.item(row, 1).text())
        self.txtFullname.setText(self.tableUser.item(row, 2).text())
        idx = self.cmbRole.findText(self.tableUser.item(row, 3).text())
        if idx >= 0: self.cmbRole.setCurrentIndex(idx)
        self.txtEmail.setText(self.tableUser.item(row, 4).text())
        self.txtNoTelp.setText(self.tableUser.item(row, 5).text())
        idx = self.cmbStatus.findText(self.tableUser.item(row, 6).text())
        if idx >= 0: self.cmbStatus.setCurrentIndex(idx)
        self.txtPassword.clear()
        
    def simpan_data(self):
        # ... logic simpan disederhanakan ...
        username = self.txtUsername.text().strip()
        if not username: return
        try:
            if self.mode == "tambah":
                sql = "INSERT INTO data_user (username, password, fullname, role, email, no_telp, status) VALUES (%s, %s, %s, %s, %s, %s, %s)"
                val = (username, self.txtPassword.text(), self.txtFullname.text(), self.cmbRole.currentText(), self.txtEmail.text(), self.txtNoTelp.text(), self.cmbStatus.currentText())
            else:
                id_user = self.txtIdUser.text()
                if self.txtPassword.text():
                    sql = "UPDATE data_user SET username=%s, password=%s, fullname=%s, role=%s, email=%s, no_telp=%s, status=%s WHERE id_user=%s"
                    val = (username, self.txtPassword.text(), self.txtFullname.text(), self.cmbRole.currentText(), self.txtEmail.text(), self.txtNoTelp.text(), self.cmbStatus.currentText(), id_user)
                else:
                    sql = "UPDATE data_user SET username=%s, fullname=%s, role=%s, email=%s, no_telp=%s, status=%s WHERE id_user=%s"
                    val = (username, self.txtFullname.text(), self.cmbRole.currentText(), self.txtEmail.text(), self.txtNoTelp.text(), self.cmbStatus.currentText(), id_user)
            self.cursor.execute(sql, val)
            self.conn.commit()
            self.batal()
            self.load_data()
        except Exception as e: QMessageBox.critical(self, "Err", str(e))
            
    def mode_ubah(self):
        if not self.txtIdUser.text(): return
        self.mode = "ubah"
        self.set_mode_ubah()
        
    def hapus_data(self):
        if not self.txtIdUser.text(): return
        if QMessageBox.question(self, 'Hapus', 'Yakin?') == QMessageBox.Yes:
            self.cursor.execute("DELETE FROM data_user WHERE id_user = %s", (self.txtIdUser.text(),))
            self.conn.commit()
            self.batal()
            self.load_data()
                
    def batal(self):
        self.txtIdUser.clear()
        self.txtUsername.clear()
        self.txtPassword.clear()
        self.txtFullname.clear()
        self.txtEmail.clear()
        self.txtNoTelp.clear()
        self.cmbRole.setCurrentIndex(0)
        self.mode = "tambah"
        self.set_mode_tambah()
        
    def set_mode_tambah(self):
        self.txtUsername.setReadOnly(False)
        self.btnSimpan.setText("💾 Simpan")
        self.btnUbah.setEnabled(False)
        
    def set_mode_ubah(self):
        self.txtUsername.setReadOnly(True)
        self.btnSimpan.setText("💾 Update")
        self.btnUbah.setEnabled(False)

    # --- FITUR CETAK ---
    def cetak_data(self):
        dialog = QtPrintSupport.QPrintPreviewDialog()
        dialog.paintRequested.connect(self.handle_print)
        dialog.exec_()
        
    def handle_print(self, printer):
        self.cursor.execute("SELECT id_user, username, fullname, role, status FROM data_user")
        results = self.cursor.fetchall()
        
        html = f"""
        <html>
        <head>
            <style>
                table {{ border-collapse: collapse; width: 100%; }}
                th, td {{ border: 1px solid black; padding: 5px; text-align: center; }}
            </style>
        </head>
        <body>
            <h2 style="text-align: center;">Daftar Pengguna Sistem</h2>
            <p>Dicetak: {datetime.datetime.now().strftime("%d-%m-%Y %H:%M")}</p>
            <table>
                <thead><tr><th>ID</th><th>Username</th><th>Fullname</th><th>Role</th><th>Status</th></tr></thead>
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
    window = FormUser()
    window.show()
    sys.exit(app.exec_())