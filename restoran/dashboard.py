import sys
import mysql.connector
from PyQt5 import QtWidgets, uic, QtCore, QtGui
from PyQt5.QtWidgets import QMessageBox
from datetime import date

# --- KONEKSI DATABASE ---
def create_connection():
    try:
        connection = mysql.connector.connect(
            host="localhost",
            user="root",
            password="",
            database="db_restoran"
        )
        return connection
    except mysql.connector.Error as err:
        print(f"Error Database: {err}")
        return None

def format_rupiah(angka):
    try:
        return f"Rp {int(angka):,.0f}".replace(",", ".")
    except:
        return str(angka)

def clean_rupiah(text):
    """Menghapus format Rp untuk keperluan database"""
    return text.replace("Rp ", "").replace(".", "")

# =================================================================================
# KELAS FORM MENU
# =================================================================================
class MenuForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('datamenu.ui', self)
        self.load_data()
        
        # Koneksi Tombol
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.btnRefresh.clicked.connect(self.load_data)
        self.tableMenu.itemClicked.connect(self.isi_form_dari_tabel)

    def load_data(self):
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        cursor.execute("SELECT id_menu, nama_menu, kategori, harga, status FROM data_menu")
        result = cursor.fetchall()
        self.tableMenu.setRowCount(0)
        for row, data in enumerate(result):
            self.tableMenu.insertRow(row)
            self.tableMenu.setItem(row, 0, QtWidgets.QTableWidgetItem(str(data[0])))
            self.tableMenu.setItem(row, 1, QtWidgets.QTableWidgetItem(str(data[1])))
            self.tableMenu.setItem(row, 2, QtWidgets.QTableWidgetItem(str(data[2])))
            self.tableMenu.setItem(row, 3, QtWidgets.QTableWidgetItem(format_rupiah(data[3])))
            self.tableMenu.setItem(row, 4, QtWidgets.QTableWidgetItem(str(data[4])))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdMenu.setText(self.tableMenu.item(row, 0).text())
        self.txtNamaMenu.setText(self.tableMenu.item(row, 1).text())
        self.cmbKategori.setCurrentText(self.tableMenu.item(row, 2).text())
        # Hapus format rupiah sebelum masuk ke spinbox
        harga_clean = clean_rupiah(self.tableMenu.item(row, 3).text())
        self.spnHarga.setValue(int(harga_clean))
        self.cmbStatus.setCurrentText(self.tableMenu.item(row, 4).text())

    def clear_inputs(self):
        self.txtIdMenu.clear()
        self.txtNamaMenu.clear()
        self.cmbKategori.setCurrentIndex(0)
        self.spnHarga.setValue(0)
        self.cmbStatus.setCurrentIndex(0)

    def simpan_data(self):
        nama = self.txtNamaMenu.text()
        kategori = self.cmbKategori.currentText()
        harga = self.spnHarga.value()
        status = self.cmbStatus.currentText()

        if not nama:
            QMessageBox.warning(self, "Peringatan", "Nama Menu tidak boleh kosong!")
            return

        conn = create_connection()
        cursor = conn.cursor()
        sql = "INSERT INTO data_menu (nama_menu, kategori, harga, status) VALUES (%s, %s, %s, %s)"
        try:
            cursor.execute(sql, (nama, kategori, harga, status))
            conn.commit()
            QMessageBox.information(self, "Sukses", "Data Menu berhasil disimpan.")
            self.load_data()
            self.clear_inputs()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_menu = self.txtIdMenu.text()
        if not id_menu:
            QMessageBox.warning(self, "Peringatan", "Pilih data dari tabel terlebih dahulu!")
            return
        
        nama = self.txtNamaMenu.text()
        kategori = self.cmbKategori.currentText()
        harga = self.spnHarga.value()
        status = self.cmbStatus.currentText()

        conn = create_connection()
        cursor = conn.cursor()
        sql = "UPDATE data_menu SET nama_menu=%s, kategori=%s, harga=%s, status=%s WHERE id_menu=%s"
        try:
            cursor.execute(sql, (nama, kategori, harga, status, id_menu))
            conn.commit()
            QMessageBox.information(self, "Sukses", "Data berhasil diubah.")
            self.load_data()
            self.clear_inputs()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_menu = self.txtIdMenu.text()
        if not id_menu:
            QMessageBox.warning(self, "Peringatan", "Pilih data yang akan dihapus!")
            return

        reply = QMessageBox.question(self, 'Konfirmasi', f'Hapus menu ID {id_menu}?', QMessageBox.Yes | QMessageBox.No)
        if reply == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            try:
                cursor.execute("DELETE FROM data_menu WHERE id_menu=%s", (id_menu,))
                conn.commit()
                QMessageBox.information(self, "Sukses", "Data berhasil dihapus.")
                self.load_data()
                self.clear_inputs()
            except mysql.connector.Error as e:
                QMessageBox.critical(self, "Error", str(e))
            conn.close()


# =================================================================================
# KELAS FORM PELANGGAN
# =================================================================================
class PelangganForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('datapelanggan.ui', self)
        self.load_data()
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.btnRefresh.clicked.connect(self.load_data)
        self.tablePelanggan.itemClicked.connect(self.isi_form_dari_tabel)

    def load_data(self):
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        cursor.execute("SELECT id_pelanggan, nama_pelanggan, no_telp, email, alamat FROM data_pelanggan")
        result = cursor.fetchall()
        self.tablePelanggan.setRowCount(0)
        for row, data in enumerate(result):
            self.tablePelanggan.insertRow(row)
            for col, val in enumerate(data):
                self.tablePelanggan.setItem(row, col, QtWidgets.QTableWidgetItem(str(val)))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdPelanggan.setText(self.tablePelanggan.item(row, 0).text())
        self.txtNamaPelanggan.setText(self.tablePelanggan.item(row, 1).text())
        self.txtNoTelp.setText(self.tablePelanggan.item(row, 2).text())
        self.txtEmail.setText(self.tablePelanggan.item(row, 3).text())
        self.txtAlamat.setPlainText(self.tablePelanggan.item(row, 4).text())

    def clear_inputs(self):
        self.txtIdPelanggan.clear()
        self.txtNamaPelanggan.clear()
        self.txtNoTelp.clear()
        self.txtEmail.clear()
        self.txtAlamat.clear()

    def simpan_data(self):
        nama = self.txtNamaPelanggan.text()
        telp = self.txtNoTelp.text()
        email = self.txtEmail.text()
        alamat = self.txtAlamat.toPlainText()

        if not nama or not telp:
            QMessageBox.warning(self, "Peringatan", "Nama dan No. Telepon wajib diisi!")
            return

        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO data_pelanggan (nama_pelanggan, no_telp, email, alamat) VALUES (%s, %s, %s, %s)",
                           (nama, telp, email, alamat))
            conn.commit()
            QMessageBox.information(self, "Sukses", "Pelanggan disimpan.")
            self.load_data()
            self.clear_inputs()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_pel = self.txtIdPelanggan.text()
        if not id_pel: return
        
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""UPDATE data_pelanggan SET nama_pelanggan=%s, no_telp=%s, email=%s, alamat=%s 
                              WHERE id_pelanggan=%s""", 
                           (self.txtNamaPelanggan.text(), self.txtNoTelp.text(), self.txtEmail.text(), self.txtAlamat.toPlainText(), id_pel))
            conn.commit()
            QMessageBox.information(self, "Sukses", "Data diubah.")
            self.load_data()
            self.clear_inputs()
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_pel = self.txtIdPelanggan.text()
        if not id_pel: return
        if QMessageBox.question(self, "Hapus", "Yakin hapus pelanggan ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM data_pelanggan WHERE id_pelanggan=%s", (id_pel,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()


# =================================================================================
# KELAS FORM STOK (Dengan ComboBox Supplier)
# =================================================================================
class StokForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('datastok.ui', self)
        self.load_suppliers() # Load combo box first
        self.load_data()
        
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.btnRefresh.clicked.connect(self.load_data)
        self.tableStok.itemClicked.connect(self.isi_form_dari_tabel)

    def load_suppliers(self):
        self.cmbSupplier.clear()
        self.cmbSupplier.addItem("-- Pilih Supplier --", None)
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        cursor.execute("SELECT id_supplier, nama_supplier FROM data_supplier")
        for id_sup, nama in cursor.fetchall():
            self.cmbSupplier.addItem(nama, id_sup) # Simpan ID sebagai userData
        conn.close()

    def load_data(self):
        conn = create_connection()
        cursor = conn.cursor()
        # Ambil nama supplier lewat JOIN
        sql = """SELECT s.id_stok, s.nama_bahan, s.jumlah, s.satuan, s.stok_minimum, sp.nama_supplier 
                 FROM data_stok s LEFT JOIN data_supplier sp ON s.id_supplier = sp.id_supplier"""
        cursor.execute(sql)
        result = cursor.fetchall()
        self.tableStok.setRowCount(0)
        for row, data in enumerate(result):
            self.tableStok.insertRow(row)
            for col, val in enumerate(data):
                self.tableStok.setItem(row, col, QtWidgets.QTableWidgetItem(str(val)))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdStok.setText(self.tableStok.item(row, 0).text())
        self.txtNamaBahan.setText(self.tableStok.item(row, 1).text())
        self.spnJumlah.setValue(int(self.tableStok.item(row, 2).text()))
        self.cmbSatuan.setCurrentText(self.tableStok.item(row, 3).text())
        self.spnStokMin.setValue(int(self.tableStok.item(row, 4).text()))
        
        # Set ComboBox Supplier berdasarkan Text di tabel
        nama_supplier = self.tableStok.item(row, 5).text()
        index = self.cmbSupplier.findText(nama_supplier)
        if index >= 0: self.cmbSupplier.setCurrentIndex(index)

    def clear_inputs(self):
        self.txtIdStok.clear()
        self.txtNamaBahan.clear()
        self.spnJumlah.setValue(0)
        self.spnStokMin.setValue(0)
        self.cmbSupplier.setCurrentIndex(0)
        self.cmbSatuan.setCurrentIndex(0)

    def simpan_data(self):
        nama = self.txtNamaBahan.text()
        id_supplier = self.cmbSupplier.currentData()
        
        if not nama or id_supplier is None:
            QMessageBox.warning(self, "Error", "Nama Bahan dan Supplier harus diisi!")
            return

        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""INSERT INTO data_stok (nama_bahan, jumlah, satuan, stok_minimum, id_supplier) 
                              VALUES (%s, %s, %s, %s, %s)""", 
                           (nama, self.spnJumlah.value(), self.cmbSatuan.currentText(), self.spnStokMin.value(), id_supplier))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Stok disimpan")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_stok = self.txtIdStok.text()
        if not id_stok: return
        conn = create_connection()
        try:
            cursor = conn.cursor()
            cursor.execute("""UPDATE data_stok SET nama_bahan=%s, jumlah=%s, satuan=%s, stok_minimum=%s, id_supplier=%s 
                              WHERE id_stok=%s""",
                           (self.txtNamaBahan.text(), self.spnJumlah.value(), self.cmbSatuan.currentText(), 
                            self.spnStokMin.value(), self.cmbSupplier.currentData(), id_stok))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Stok diupdate")
        except Exception as e:
             QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_stok = self.txtIdStok.text()
        if not id_stok: return
        if QMessageBox.question(self, "Hapus", "Hapus stok ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM data_stok WHERE id_stok=%s", (id_stok,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()

# =================================================================================
# KELAS FORM SUPPLIER
# =================================================================================
class SupplierForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('datasupplier.ui', self)
        self.load_data()
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.btnRefresh.clicked.connect(self.load_data)
        self.tableSupplier.itemClicked.connect(self.isi_form_dari_tabel)

    def load_data(self):
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        cursor.execute("SELECT id_supplier, nama_supplier, kontak, alamat, riwayat_pembelian FROM data_supplier")
        result = cursor.fetchall()
        self.tableSupplier.setRowCount(0)
        for row, data in enumerate(result):
            self.tableSupplier.insertRow(row)
            for col, val in enumerate(data):
                self.tableSupplier.setItem(row, col, QtWidgets.QTableWidgetItem(str(val)))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdSupplier.setText(self.tableSupplier.item(row, 0).text())
        self.txtNamaSupplier.setText(self.tableSupplier.item(row, 1).text())
        self.txtKontak.setText(self.tableSupplier.item(row, 2).text())
        self.txtAlamat.setPlainText(self.tableSupplier.item(row, 3).text())
        self.txtRiwayat.setPlainText(self.tableSupplier.item(row, 4).text())

    def clear_inputs(self):
        self.txtIdSupplier.clear()
        self.txtNamaSupplier.clear()
        self.txtKontak.clear()
        self.txtAlamat.clear()
        self.txtRiwayat.clear()

    def simpan_data(self):
        if not self.txtNamaSupplier.text(): return
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("INSERT INTO data_supplier (nama_supplier, kontak, alamat, riwayat_pembelian) VALUES (%s, %s, %s, %s)",
                       (self.txtNamaSupplier.text(), self.txtKontak.text(), self.txtAlamat.toPlainText(), self.txtRiwayat.toPlainText()))
        conn.commit()
        conn.close()
        self.load_data()
        self.clear_inputs()
        QMessageBox.information(self, "Sukses", "Supplier disimpan")

    def ubah_data(self):
        id_sup = self.txtIdSupplier.text()
        if not id_sup: return
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("UPDATE data_supplier SET nama_supplier=%s, kontak=%s, alamat=%s, riwayat_pembelian=%s WHERE id_supplier=%s",
                       (self.txtNamaSupplier.text(), self.txtKontak.text(), self.txtAlamat.toPlainText(), self.txtRiwayat.toPlainText(), id_sup))
        conn.commit()
        conn.close()
        self.load_data()
        self.clear_inputs()
        QMessageBox.information(self, "Sukses", "Supplier diubah")

    def hapus_data(self):
        id_sup = self.txtIdSupplier.text()
        if not id_sup: return
        if QMessageBox.question(self, "Hapus", "Hapus supplier ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM data_supplier WHERE id_supplier=%s", (id_sup,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()

# =================================================================================
# KELAS FORM USER
# =================================================================================
class UserForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('user.ui', self)
        self.load_data()
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.btnRefresh.clicked.connect(self.load_data)
        self.tableUser.itemClicked.connect(self.isi_form_dari_tabel)

    def load_data(self):
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id_user, username, fullname, role, email, no_telp, status FROM data_user")
        result = cursor.fetchall()
        self.tableUser.setRowCount(0)
        for row, data in enumerate(result):
            self.tableUser.insertRow(row)
            for col, val in enumerate(data):
                self.tableUser.setItem(row, col, QtWidgets.QTableWidgetItem(str(val)))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdUser.setText(self.tableUser.item(row, 0).text())
        self.txtUsername.setText(self.tableUser.item(row, 1).text())
        self.txtFullname.setText(self.tableUser.item(row, 2).text())
        self.cmbRole.setCurrentText(self.tableUser.item(row, 3).text())
        self.txtEmail.setText(self.tableUser.item(row, 4).text())
        self.txtNoTelp.setText(self.tableUser.item(row, 5).text())
        self.cmbStatus.setCurrentText(self.tableUser.item(row, 6).text())
        self.txtPassword.clear() # Jangan tampilkan password lama

    def clear_inputs(self):
        self.txtIdUser.clear()
        self.txtUsername.clear()
        self.txtPassword.clear()
        self.txtFullname.clear()
        self.txtEmail.clear()
        self.txtNoTelp.clear()

    def simpan_data(self):
        if not self.txtUsername.text() or not self.txtPassword.text():
            QMessageBox.warning(self, "Error", "Username dan Password wajib diisi")
            return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""INSERT INTO data_user (username, password, fullname, role, email, no_telp, status) 
                              VALUES (%s, %s, %s, %s, %s, %s, %s)""",
                           (self.txtUsername.text(), self.txtPassword.text(), self.txtFullname.text(), 
                            self.cmbRole.currentText(), self.txtEmail.text(), self.txtNoTelp.text(), self.cmbStatus.currentText()))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "User dibuat")
        except mysql.connector.Error as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_user = self.txtIdUser.text()
        if not id_user: return
        conn = create_connection()
        cursor = conn.cursor()
        
        # Logika: Jika password kosong, jangan update passwordnya
        pwd = self.txtPassword.text()
        if pwd:
            sql = """UPDATE data_user SET username=%s, password=%s, fullname=%s, role=%s, email=%s, no_telp=%s, status=%s WHERE id_user=%s"""
            params = (self.txtUsername.text(), pwd, self.txtFullname.text(), self.cmbRole.currentText(), self.txtEmail.text(), self.txtNoTelp.text(), self.cmbStatus.currentText(), id_user)
        else:
            sql = """UPDATE data_user SET username=%s, fullname=%s, role=%s, email=%s, no_telp=%s, status=%s WHERE id_user=%s"""
            params = (self.txtUsername.text(), self.txtFullname.text(), self.cmbRole.currentText(), self.txtEmail.text(), self.txtNoTelp.text(), self.cmbStatus.currentText(), id_user)

        try:
            cursor.execute(sql, params)
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "User diupdate")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_user = self.txtIdUser.text()
        if not id_user: return
        if QMessageBox.question(self, "Hapus", "Hapus user ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM data_user WHERE id_user=%s", (id_user,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()

# =================================================================================
# KELAS FORM TRANSAKSI
# =================================================================================
class TransaksiForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('transaksipemesanan.ui', self)
        self.load_pelanggan()
        self.load_data()
        
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.btnRefresh.clicked.connect(self.load_data)
        self.tableTransaksi.itemClicked.connect(self.isi_form_dari_tabel)
        
        # Set tanggal hari ini default
        self.dateTanggal.setDate(QtCore.QDate.currentDate())

    def load_pelanggan(self):
        self.cmbPelanggan.clear()
        self.cmbPelanggan.addItem("-- Pilih Pelanggan --", None)
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        cursor.execute("SELECT id_pelanggan, nama_pelanggan FROM data_pelanggan")
        for id_pel, nama in cursor.fetchall():
            self.cmbPelanggan.addItem(nama, id_pel)
        conn.close()

    def load_data(self):
        conn = create_connection()
        cursor = conn.cursor()
        sql = """SELECT t.id_transaksi, p.nama_pelanggan, t.tanggal, t.total_harga, t.status 
                 FROM transaksi_pemesanan t LEFT JOIN data_pelanggan p ON t.id_pelanggan = p.id_pelanggan"""
        cursor.execute(sql)
        result = cursor.fetchall()
        self.tableTransaksi.setRowCount(0)
        for row, data in enumerate(result):
            self.tableTransaksi.insertRow(row)
            self.tableTransaksi.setItem(row, 0, QtWidgets.QTableWidgetItem(str(data[0])))
            self.tableTransaksi.setItem(row, 1, QtWidgets.QTableWidgetItem(str(data[1])))
            self.tableTransaksi.setItem(row, 2, QtWidgets.QTableWidgetItem(str(data[2])))
            self.tableTransaksi.setItem(row, 3, QtWidgets.QTableWidgetItem(format_rupiah(data[3])))
            self.tableTransaksi.setItem(row, 4, QtWidgets.QTableWidgetItem(str(data[4])))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdTransaksi.setText(self.tableTransaksi.item(row, 0).text())
        
        # Set ComboBox Pelanggan
        nama_pelanggan = self.tableTransaksi.item(row, 1).text()
        idx = self.cmbPelanggan.findText(nama_pelanggan)
        if idx >= 0: self.cmbPelanggan.setCurrentIndex(idx)
        
        # Set Tanggal
        tgl_str = self.tableTransaksi.item(row, 2).text() # format YYYY-MM-DD
        qdate = QtCore.QDate.fromString(tgl_str, "yyyy-MM-dd")
        self.dateTanggal.setDate(qdate)

        # Set Total
        total_clean = clean_rupiah(self.tableTransaksi.item(row, 3).text())
        self.txtTotalHarga.setText(total_clean)
        
        self.cmbStatus.setCurrentText(self.tableTransaksi.item(row, 4).text())

    def clear_inputs(self):
        self.txtIdTransaksi.clear()
        self.cmbPelanggan.setCurrentIndex(0)
        self.dateTanggal.setDate(QtCore.QDate.currentDate())
        self.txtTotalHarga.setText("0")
        self.cmbStatus.setCurrentIndex(0)

    def simpan_data(self):
        id_pelanggan = self.cmbPelanggan.currentData()
        if id_pelanggan is None:
            QMessageBox.warning(self, "Error", "Pilih Pelanggan!")
            return
            
        tgl = self.dateTanggal.date().toString("yyyy-MM-dd")
        total = self.txtTotalHarga.text()
        status = self.cmbStatus.currentText()

        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO transaksi_pemesanan (id_pelanggan, tanggal, total_harga, status) VALUES (%s, %s, %s, %s)",
                           (id_pelanggan, tgl, total, status))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Transaksi dibuat")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_trans = self.txtIdTransaksi.text()
        if not id_trans: return
        tgl = self.dateTanggal.date().toString("yyyy-MM-dd")
        
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("""UPDATE transaksi_pemesanan SET id_pelanggan=%s, tanggal=%s, status=%s WHERE id_transaksi=%s""",
                           (self.cmbPelanggan.currentData(), tgl, self.cmbStatus.currentText(), id_trans))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Transaksi diupdate")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_trans = self.txtIdTransaksi.text()
        if not id_trans: return
        if QMessageBox.question(self, "Hapus", "Hapus transaksi ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM transaksi_pemesanan WHERE id_transaksi=%s", (id_trans,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()

# =================================================================================
# KELAS FORM DETAIL TRANSAKSI
# =================================================================================
class DetailTransaksiForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('detailtransaksi.ui', self)
        self.load_combos()
        self.load_data()
        
        self.btnTambah.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.tblDetailTransaksi.itemClicked.connect(self.isi_form_dari_tabel)
        
        # Auto hitung subtotal
        self.spinJumlah.valueChanged.connect(self.hitung_subtotal)
        self.cmbIdMenu.currentIndexChanged.connect(self.hitung_subtotal)

    def load_combos(self):
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor()
        
        # Load Transaksi ID
        self.cmbIdTransaksi.clear()
        cursor.execute("SELECT id_transaksi FROM transaksi_pemesanan ORDER BY id_transaksi DESC")
        for (id_trx,) in cursor.fetchall():
            self.cmbIdTransaksi.addItem(str(id_trx))
            
        # Load Menu (Simpan Harga di userData)
        self.cmbIdMenu.clear()
        cursor.execute("SELECT id_menu, nama_menu, harga FROM data_menu")
        for id_menu, nama, harga in cursor.fetchall():
            self.cmbIdMenu.addItem(f"{nama} ({format_rupiah(harga)})", {'id': id_menu, 'harga': harga})
            
        conn.close()

    def hitung_subtotal(self):
        jumlah = self.spinJumlah.value()
        menu_data = self.cmbIdMenu.currentData()
        if menu_data:
            harga = menu_data['harga']
            subtotal = jumlah * harga
            self.txtSubtotal.setText(str(subtotal))

    def load_data(self):
        conn = create_connection()
        cursor = conn.cursor()
        sql = """SELECT d.id_detail, d.id_transaksi, m.nama_menu, d.jumlah, d.subtotal 
                 FROM detail_transaksi d LEFT JOIN data_menu m ON d.id_menu = m.id_menu"""
        cursor.execute(sql)
        result = cursor.fetchall()
        self.tblDetailTransaksi.setRowCount(0)
        for row, data in enumerate(result):
            self.tblDetailTransaksi.insertRow(row)
            self.tblDetailTransaksi.setItem(row, 0, QtWidgets.QTableWidgetItem(str(data[0])))
            self.tblDetailTransaksi.setItem(row, 1, QtWidgets.QTableWidgetItem(str(data[1])))
            self.tblDetailTransaksi.setItem(row, 2, QtWidgets.QTableWidgetItem(str(data[2])))
            self.tblDetailTransaksi.setItem(row, 3, QtWidgets.QTableWidgetItem(str(data[3])))
            self.tblDetailTransaksi.setItem(row, 4, QtWidgets.QTableWidgetItem(format_rupiah(data[4])))
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdDetail.setText(self.tblDetailTransaksi.item(row, 0).text())
        self.cmbIdTransaksi.setCurrentText(self.tblDetailTransaksi.item(row, 1).text())
        
        nama_menu = self.tblDetailTransaksi.item(row, 2).text()
        # Cari text yang mengandung nama menu
        for i in range(self.cmbIdMenu.count()):
            if nama_menu in self.cmbIdMenu.itemText(i):
                self.cmbIdMenu.setCurrentIndex(i)
                break
                
        self.spinJumlah.setValue(int(self.tblDetailTransaksi.item(row, 3).text()))
        self.txtSubtotal.setText(clean_rupiah(self.tblDetailTransaksi.item(row, 4).text()))

    def clear_inputs(self):
        self.txtIdDetail.clear()
        self.spinJumlah.setValue(1)
        self.txtSubtotal.setText("0")

    def simpan_data(self):
        id_trx = self.cmbIdTransaksi.currentText()
        menu_data = self.cmbIdMenu.currentData()
        if not id_trx or not menu_data: return
        
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO detail_transaksi (id_transaksi, id_menu, jumlah, subtotal) VALUES (%s, %s, %s, %s)",
                           (id_trx, menu_data['id'], self.spinJumlah.value(), self.txtSubtotal.text()))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Detail ditambahkan")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_detail = self.txtIdDetail.text()
        if not id_detail: return
        menu_data = self.cmbIdMenu.currentData()
        
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE detail_transaksi SET id_transaksi=%s, id_menu=%s, jumlah=%s, subtotal=%s WHERE id_detail=%s",
                           (self.cmbIdTransaksi.currentText(), menu_data['id'], self.spinJumlah.value(), self.txtSubtotal.text(), id_detail))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Detail diubah")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_detail = self.txtIdDetail.text()
        if not id_detail: return
        if QMessageBox.question(self, "Hapus", "Hapus detail ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM detail_transaksi WHERE id_detail=%s", (id_detail,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()

# =================================================================================
# KELAS FORM LAPORAN
# =================================================================================
class LaporanForm(QtWidgets.QWidget):
    def __init__(self):
        super().__init__()
        uic.loadUi('laporan.ui', self)
        self.load_data()
        
        self.btnSimpan.clicked.connect(self.simpan_data)
        self.btnUbah.clicked.connect(self.ubah_data)
        self.btnHapus.clicked.connect(self.hapus_data)
        self.btnBatal.clicked.connect(self.clear_inputs)
        self.tableLaporan.itemClicked.connect(self.isi_form_dari_tabel)

    def load_data(self):
        conn = create_connection()
        cursor = conn.cursor()
        cursor.execute("SELECT id_laporan, jenis_laporan, periode, isi_laporan FROM laporan")
        result = cursor.fetchall()
        self.tableLaporan.setRowCount(0)
        for row, data in enumerate(result):
            self.tableLaporan.insertRow(row)
            for col, val in enumerate(data):
                self.tableLaporan.setItem(row, col, QtWidgets.QTableWidgetItem(str(val)))
            self.tableLaporan.setItem(row, 4, QtWidgets.QTableWidgetItem("-")) # Dummy date
        conn.close()

    def isi_form_dari_tabel(self, item):
        row = item.row()
        self.txtIdLaporan.setText(self.tableLaporan.item(row, 0).text())
        self.cmbJenisLaporan.setCurrentText(self.tableLaporan.item(row, 1).text())
        self.txtPeriode.setText(self.tableLaporan.item(row, 2).text())
        self.txtIsiLaporan.setPlainText(self.tableLaporan.item(row, 3).text())

    def clear_inputs(self):
        self.txtIdLaporan.clear()
        self.txtPeriode.clear()
        self.txtIsiLaporan.clear()

    def simpan_data(self):
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("INSERT INTO laporan (jenis_laporan, periode, isi_laporan) VALUES (%s, %s, %s)",
                           (self.cmbJenisLaporan.currentText(), self.txtPeriode.text(), self.txtIsiLaporan.toPlainText()))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Laporan disimpan")
        except Exception as e:
            QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def ubah_data(self):
        id_lap = self.txtIdLaporan.text()
        if not id_lap: return
        conn = create_connection()
        cursor = conn.cursor()
        try:
            cursor.execute("UPDATE laporan SET jenis_laporan=%s, periode=%s, isi_laporan=%s WHERE id_laporan=%s",
                           (self.cmbJenisLaporan.currentText(), self.txtPeriode.text(), self.txtIsiLaporan.toPlainText(), id_lap))
            conn.commit()
            self.load_data()
            self.clear_inputs()
            QMessageBox.information(self, "Sukses", "Laporan diupdate")
        except Exception as e:
             QMessageBox.critical(self, "Error", str(e))
        conn.close()

    def hapus_data(self):
        id_lap = self.txtIdLaporan.text()
        if not id_lap: return
        if QMessageBox.question(self, "Hapus", "Hapus laporan ini?") == QMessageBox.Yes:
            conn = create_connection()
            cursor = conn.cursor()
            cursor.execute("DELETE FROM laporan WHERE id_laporan=%s", (id_lap,))
            conn.commit()
            conn.close()
            self.load_data()
            self.clear_inputs()


# =================================================================================
# DASHBOARD UTAMA
# =================================================================================
class DashboardWindow(QtWidgets.QMainWindow):
    def __init__(self):
        super(DashboardWindow, self).__init__()
        uic.loadUi('dashboard.ui', self)
        
        self.btnMenu.clicked.connect(lambda: self.open_specific_form(MenuForm))
        self.btnPelanggan.clicked.connect(lambda: self.open_specific_form(PelangganForm))
        self.btnStok.clicked.connect(lambda: self.open_specific_form(StokForm))
        self.btnSupplier.clicked.connect(lambda: self.open_specific_form(SupplierForm))
        self.btnTransaksi.clicked.connect(lambda: self.open_specific_form(TransaksiForm))
        self.btnLaporan.clicked.connect(lambda: self.open_specific_form(LaporanForm))
        self.btnUser.clicked.connect(lambda: self.open_specific_form(UserForm))
        
        # Tambahkan tombol baru untuk akses Detail Transaksi jika belum ada di Sidebar
        # Jika tidak ada tombol di UI sidebar, bisa diakses lewat kode manual atau tambahkan tombol di QtDesigner
        # Untuk demo ini, kita anggap Detail Transaksi bagian dari manajemen transaksi.
        # Atau kita bisa buat tombol sementara di form Transaksi untuk buka detail.
        
        self.btnDashboard.clicked.connect(self.load_dashboard_data)
        self.btnLogout.clicked.connect(self.logout)
        
        self.active_windows = []
        self.load_dashboard_data()

    def open_specific_form(self, form_class):
        for window in self.active_windows:
            if isinstance(window, form_class):
                window.show()
                window.raise_()
                window.activateWindow()
                return
        new_window = form_class()
        new_window.show()
        self.active_windows.append(new_window)
        self.active_windows = [w for w in self.active_windows if w.isVisible()]

    def logout(self):
        reply = QMessageBox.question(self, 'Logout', 'Apakah Anda yakin ingin keluar?',
                                     QMessageBox.Yes | QMessageBox.No, QMessageBox.No)
        if reply == QMessageBox.Yes:
            self.close()

    def load_dashboard_data(self):
        conn = create_connection()
        if not conn: return
        cursor = conn.cursor(dictionary=True)
        today = date.today()

        try:
            cursor.execute("SELECT COUNT(*) as total FROM transaksi_pemesanan WHERE tanggal = %s", (today,))
            self.lblCardValue1.setText(str(cursor.fetchone()['total']))

            cursor.execute("SELECT SUM(total_harga) as pendapatan FROM transaksi_pemesanan WHERE tanggal = %s", (today,))
            res = cursor.fetchone()
            pendapatan = res['pendapatan'] if res['pendapatan'] else 0
            self.lblCardValue2.setText(format_rupiah(pendapatan))

            cursor.execute("SELECT COUNT(*) as total FROM data_menu WHERE status = 'tersedia'")
            self.lblCardValue3.setText(str(cursor.fetchone()['total']))

            cursor.execute("""
                SELECT t.id_transaksi, p.nama_pelanggan, t.total_harga, t.status 
                FROM transaksi_pemesanan t
                LEFT JOIN data_pelanggan p ON t.id_pelanggan = p.id_pelanggan
                ORDER BY t.tanggal DESC, t.id_transaksi DESC LIMIT 10
            """)
            recent = cursor.fetchall()
            self.tableTransaksi.setRowCount(0)
            for r, row in enumerate(recent):
                self.tableTransaksi.insertRow(r)
                self.tableTransaksi.setItem(r, 0, QtWidgets.QTableWidgetItem(str(row['id_transaksi'])))
                self.tableTransaksi.setItem(r, 1, QtWidgets.QTableWidgetItem(str(row['nama_pelanggan'])))
                self.tableTransaksi.setItem(r, 2, QtWidgets.QTableWidgetItem(format_rupiah(row['total_harga'])))
                self.tableTransaksi.setItem(r, 3, QtWidgets.QTableWidgetItem(str(row['status'])))

            cursor.execute("SELECT nama_bahan, jumlah, satuan FROM data_stok WHERE jumlah <= stok_minimum")
            low_stock = cursor.fetchall()
            self.listStok.clear()
            for item in low_stock:
                text = f"⚠️ {item['nama_bahan']} - Sisa: {item['jumlah']} {item['satuan']}"
                list_item = QtWidgets.QListWidgetItem(text)
                list_item.setForeground(QtCore.Qt.red)
                self.listStok.addItem(list_item)

        except mysql.connector.Error as err:
            print(f"Error: {err}")
        finally:
            if conn.is_connected():
                cursor.close()
                conn.close()

if __name__ == "__main__":
    app = QtWidgets.QApplication(sys.argv)
    window = DashboardWindow()
    window.show()
    sys.exit(app.exec_())