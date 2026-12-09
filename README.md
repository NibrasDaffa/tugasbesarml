# 🏠 Aplikasi Web Prediksi Harga Rumah (Machine Learning – CRISP-DM)

Aplikasi web penaksiran harga jual rumah untuk studi kasus **PT Rumah Impian Properti** yang dibangun sebagai implementasi **Tugas Besar Machine Learning Bagian 3**. Aplikasi ini mengintegrasikan model *Machine Learning Goodfit* (**Gradient Boosting Regressor**) yang dilatih dan diunduh dari **Google Colab** dalam format **`.pth`** (`model/model_harga_rumah_goodfit.pth`) ke dalam antarmuka pengguna (**VueJS 3**) dan backend (**Flask Python**).

---

## ✨ Fitur Utama Aplikasi
- **User Interface Interaktif (VueJS 3):** Form spesifikasi properti (kualitas material, lokasi/kawasan, luas bangunan, luas basement, luas tanah, kapasitas garasi, tahun dibangun & renovasi, kamar mandi, dan perapian) lengkap dengan konversi otomatis `sqft` ke `m²`.
- **Preset Contoh Properti 1-Klik:** Memudahkan pengujian cepat untuk kategori *Rumah Keluarga Modern*, *Villa Eksekutif Mewah*, dan *Rumah Minimalis Ekonomis*.
- **Model Goodfit Terintegrasi di Source Code:** File `model/model_harga_rumah_goodfit.pth` langsung dimuat oleh `app.py` beserta *pipeline preprocessing* (`SimpleImputer`, `StandardScaler`, `OneHotEncoder`) dan *Feature Engineering* otomatis (`TotalSF`, `HouseAge`, `RemodAge`, `TotalBath`).
- **Estimasi Lengkap & Riwayat Prediksi:** Menampilkan estimasi harga dalam **USD ($)** dan konversi **IDR (Rp)**, rentang harga wajar berdasarkan MAPE model, visualisasi kontribusi fitur (*Feature Importance*), serta tabel riwayat penaksiran.

---

## 📂 Struktur Source Code
```text
aplikasi-prediksi-harga-rumah/
├── app.py                                           # Backend Flask & REST API (/api/predict)
├── requirements.txt                                 # Daftar dependensi Python
├── README.md                                        # Dokumentasi proyek GitHub
├── model/
│   ├── model_harga_rumah_goodfit.pth                # File model Goodfit hasil download dari Google Colab
│   └── model_metadata.json                          # Metadata evaluasi model & daftar kawasan
├── notebooks/
│   └── Part3_Export_dan_Download_Model_Colab.ipynb  # Notebook Google Colab ekspor & download model .pth
├── templates/
│   └── index.html                                   # Halaman utama User Interface (VueJS 3)
└── static/
    ├── css/style.css                                # Desain tampilan modern responsif
    └── js/app.js                                    # Logika reaktif frontend VueJS 3
```

---

## 🚀 Cara Menjalankan Aplikasi Secara Lokal

1. **Clone repositori ini:**
   ```bash
   git clone https://github.com/USERNAME_ANDA/aplikasi-prediksi-harga-rumah.git
   cd aplikasi-prediksi-harga-rumah
   ```

2. **Instal dependensi Python:**
   ```bash
   pip install -r requirements.txt
   ```

3. **Jalankan server aplikasi:**
   ```bash
   python app.py
   ```

4. **Buka di browser:**
   Akses `http://127.0.0.1:5000`

---

## 🔌 Dokumentasi REST API

- **`GET /api/model-info`** — Mengambil informasi metrik model `.pth`, daftar kawasan (*Neighborhood*), dan bobot *Feature Importance*.
- **`POST /api/predict`** — Mengirim JSON spesifikasi rumah dan menerima hasil estimasi harga.
  ```json
  {
    "OverallQual": 7,
    "Neighborhood": "CollgCr",
    "GrLivArea": 1850,
    "TotalBsmtSF": 950,
    "LotArea": 9600,
    "GarageCars": 2,
    "YearBuilt": 2005,
    "YearRemodAdd": 2006,
    "FullBath": 2,
    "HalfBath": 1,
    "Fireplaces": 1
  }
  ```
