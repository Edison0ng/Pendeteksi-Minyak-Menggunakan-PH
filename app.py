import customtkinter as ctk
from tkinter import messagebox
import mysql.connector
import numpy as np
import skfuzzy as fuzz
from skfuzzy import control as ctrl

# ==========================================
# SETUP UI TEMA MODERN
# ==========================================
ctk.set_appearance_mode("Dark") 
ctk.set_default_color_theme("blue") 

class FuzzyMinyakApp(ctk.CTk):
    def __init__(self):
        super().__init__()

        self.title("Sistem AI Pendeteksi Kualitas Minyak Goreng")
        self.geometry("550x650")
        self.resizable(False, False)

        # Inisialisasi Model Fuzzy saat aplikasi dibuka
        self.inisialisasi_model_fuzzy()

        # --- FONT SETTINGS ---
        font_title = ctk.CTkFont(family="Segoe UI", size=22, weight="bold")
        font_label = ctk.CTkFont(family="Segoe UI", size=14)
        font_button = ctk.CTkFont(family="Segoe UI", size=15, weight="bold")

        # --- JUDUL APLIKASI ---
        self.label_judul = ctk.CTkLabel(self, text="Uji Kualitas Minyak Goreng\n(Metode Fuzzy Mamdani & Scikit-Fuzzy)", font=font_title, text_color="#3498db")
        self.label_judul.pack(pady=(30, 20))

        # --- FRAME FORM INPUT ---
        self.frame_input = ctk.CTkFrame(self, width=450, corner_radius=15)
        self.frame_input.pack(pady=10, padx=40, fill="both", expand=True)

        self.label_merek = ctk.CTkLabel(self.frame_input, text="Merek / Sampel Minyak:", font=font_label)
        self.label_merek.pack(anchor="w", padx=20, pady=(15, 5))
        self.entry_merek = ctk.CTkEntry(self.frame_input, placeholder_text="Contoh: Minyak Curah", width=400, height=40)
        self.entry_merek.pack(padx=20, pady=(0, 10))

        self.label_ph = ctk.CTkLabel(self.frame_input, text="Nilai pH (0.0 - 14.0):", font=font_label)
        self.label_ph.pack(anchor="w", padx=20, pady=(5, 5))
        self.entry_ph = ctk.CTkEntry(self.frame_input, placeholder_text="Ideal: 5.1 - 5.4", width=400, height=40)
        self.entry_ph.pack(padx=20, pady=(0, 10))

        self.label_adc = ctk.CTkLabel(self.frame_input, text="Nilai Kejernihan ADC (0 - 1023):", font=font_label)
        self.label_adc.pack(anchor="w", padx=20, pady=(5, 5))
        self.entry_adc = ctk.CTkEntry(self.frame_input, placeholder_text="Jernih > 275", width=400, height=40)
        self.entry_adc.pack(padx=20, pady=(0, 20))

        # --- TOMBOL PROSES ---
        self.btn_proses = ctk.CTkButton(self, text="Analisis Model & Simpan Data", font=font_button, height=50, corner_radius=10, command=self.proses_data)
        self.btn_proses.pack(pady=(20, 10))

        # --- LABEL HASIL OUTPUT ---
        self.label_skor = ctk.CTkLabel(self, text="Skor Defuzzifikasi: -", font=ctk.CTkFont(family="Segoe UI", size=14))
        self.label_skor.pack(pady=(5, 0))
        
        self.label_hasil = ctk.CTkLabel(self, text="Menunggu data...", font=ctk.CTkFont(family="Segoe UI", size=20, weight="bold"), text_color="gray")
        self.label_hasil.pack(pady=(5, 20))

    # ==========================================
    # PEMBENTUKAN MODEL SCIKIT-FUZZY
    # ==========================================
    def inisialisasi_model_fuzzy(self):
        # 1. Variabel Semesta (Universe of Discourse)
        self.ph = ctrl.Antecedent(np.arange(0, 14.1, 0.1), 'ph')
        self.kejernihan = ctrl.Antecedent(np.arange(0, 1024, 1), 'kejernihan')
        self.kualitas = ctrl.Consequent(np.arange(0, 101, 1), 'kualitas')

        # 2. Kurva Keanggotaan (Membership Function)
        self.ph['rendah'] = fuzz.trapmf(self.ph.universe, [0, 0, 4.5, 5.1])
        self.ph['ideal'] = fuzz.trapmf(self.ph.universe, [4.5, 5.1, 5.4, 6.0])
        self.ph['tinggi'] = fuzz.trapmf(self.ph.universe, [5.4, 6.0, 14, 14])

        self.kejernihan['keruh'] = fuzz.trapmf(self.kejernihan.universe, [0, 0, 200, 237])
        self.kejernihan['cukup'] = fuzz.trimf(self.kejernihan.universe, [200, 237, 275])
        self.kejernihan['jernih'] = fuzz.trapmf(self.kejernihan.universe, [237, 275, 1023, 1023])

        self.kualitas['jelek'] = fuzz.trimf(self.kualitas.universe, [0, 0, 50])
        self.kualitas['sedang'] = fuzz.trimf(self.kualitas.universe, [25, 50, 75])
        self.kualitas['bagus'] = fuzz.trimf(self.kualitas.universe, [50, 100, 100])

        # 3. Rule Base Jurnal
        rule1 = ctrl.Rule(self.ph['ideal'] & self.kejernihan['jernih'], self.kualitas['bagus'])
        rule2 = ctrl.Rule(self.ph['ideal'] & self.kejernihan['cukup'], self.kualitas['sedang'])
        rule3 = ctrl.Rule(self.ph['rendah'] | self.kejernihan['keruh'], self.kualitas['jelek'])
        rule4 = ctrl.Rule(self.ph['tinggi'] | self.kejernihan['keruh'], self.kualitas['jelek'])

        # 4. Engine Komputasi
        kualitas_ctrl = ctrl.ControlSystem([rule1, rule2, rule3, rule4])
        self.mesin_fuzzy = ctrl.ControlSystemSimulation(kualitas_ctrl)

    # ==========================================
    # KONEKSI DATABASE
    # ==========================================
    def simpan_ke_db(self, merek, ph, adc, hasil):
        try:
            db = mysql.connector.connect(
                host="localhost", user="root", password="", database="db_minyak_goreng"
            )
            cursor = db.cursor()
            sql = "INSERT INTO riwayat_uji (merek_minyak, nilai_ph, nilai_adc_kejernihan, hasil_keputusan) VALUES (%s, %s, %s, %s)"
            cursor.execute(sql, (merek, ph, adc, hasil))
            db.commit()
            db.close()
            return True
        except Exception as e:
            messagebox.showerror("Error Database", f"Koneksi MySQL gagal:\n{e}")
            return False

    # ==========================================
    # PROSES UTAMA (KLIK TOMBOL)
    # ==========================================
    def proses_data(self):
        merek = self.entry_merek.get()
        ph_str = self.entry_ph.get()
        adc_str = self.entry_adc.get()

        # Validasi Input
        if not merek or not ph_str or not adc_str:
            messagebox.showwarning("Peringatan", "Lengkapi semua form input!")
            return
        try:
            val_ph = float(ph_str)
            val_adc = int(adc_str)
        except ValueError:
            messagebox.showerror("Error", "Format input salah! pH harus angka desimal (titik), ADC harus angka bulat.")
            return

        # Eksekusi Model Prediksi Scikit-Fuzzy
        try:
            self.mesin_fuzzy.input['ph'] = val_ph
            self.mesin_fuzzy.input['kejernihan'] = val_adc
            self.mesin_fuzzy.compute()
            skor_akhir = self.mesin_fuzzy.output['kualitas']
            
            # Labeling Hasil
            if skor_akhir >= 60:
                keputusan = "BAGUS"
                warna = "#2ecc71" # Hijau
            elif 40 <= skor_akhir < 60:
                keputusan = "SEDANG"
                warna = "#f1c40f" # Kuning
            else:
                keputusan = "JELEK"
                warna = "#e74c3c" # Merah
                
        except ValueError:
            skor_akhir = 0
            keputusan = "JELEK (Di luar Rule)"
            warna = "#e74c3c"

        # Simpan Database & Update UI
        sukses = self.simpan_ke_db(merek, val_ph, val_adc, keputusan)
        if sukses:
            self.label_skor.configure(text=f"Skor Defuzzifikasi (Centroid): {skor_akhir:.2f} / 100")
            self.label_hasil.configure(text=f"STATUS: {keputusan} ✅ Tersimpan", text_color=warna)

            # Kosongkan form untuk uji berikutnya
            self.entry_merek.delete(0, 'end')
            self.entry_ph.delete(0, 'end')
            self.entry_adc.delete(0, 'end')

if __name__ == "__main__":
    app = FuzzyMinyakApp()
    app.mainloop()