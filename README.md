# 💰 Catatan Pengeluaran (Session-Based Expense Tracker)

Aplikasi pencatat pengeluaran harian berbasis **Streamlit** dengan tema pink pastel.
Data disimpan **sementara** di `st.session_state`, jadi **hilang saat tab/browser ditutup**.
Tidak ada database atau file eksternal.

## ✨ Fitur

- Total pengeluaran yang ter-update real-time, plus badge "Session aktif" dengan animasi pulse
- Statistik: jumlah item dan ringkasan pengeluaran per kategori
- Form input dengan validasi (nama maks. 40 karakter, jumlah minimal Rp 1, kategori wajib dipilih)
- 8 kategori berikon emoji: 🍔 Makanan, 🚗 Transport, 🛍️ Belanja, 🎬 Hiburan, 📱 Tagihan, 💊 Kesehatan, 🐷 Tabungan, 📦 Lainnya
- Tanggal pengeluaran bisa dipilih; riwayat menampilkan tanggal dan jam pencatatan
- Pencarian nama dan filter berdasarkan kategori
- Ringkasan total dan persentase pengeluaran per kategori
- Musik latar instrumental lokal yang tenang dan ceria, dengan kontrol putar dan loop
- Dekorasi background ilustratif pastel berupa awan, kucing, celengan, dan dompet
- Dua pilihan tema: Cerah dan Malam, dengan warna teks dan komponen yang menyesuaikan
- Tampilan responsif untuk layar ponsel dan fokus keyboard yang terlihat
- Hapus semua dengan konfirmasi
- Format Rupiah otomatis (`Rp 25.000`)

## 📁 Struktur Project

```
expense-tracker/
├── app.py                  # file utama Streamlit (logika + CSS)
├── requirements.txt        # dependensi (hanya streamlit)
├── README.md               # dokumentasi ini
├── .gitignore
└── .streamlit/
    └── config.toml         # memaksa tema terang
```

## 🚀 Menjalankan Secara Lokal

Prasyarat: Python 3.9+

```bash
# 1. Masuk ke folder project
cd expense-tracker

# 2. (Opsional tapi disarankan) buat virtual environment
python -m venv venv
source venv/bin/activate        # macOS/Linux
venv\Scripts\activate           # Windows

# 3. Install dependensi
pip install -r requirements.txt

# 4. Jalankan aplikasi
streamlit run app.py
```

Buka `http://localhost:8501` di browser.

## ☁️ Deploy ke Streamlit Community Cloud

1. **Push ke GitHub**
   ```bash
   git init
   git add .
   git commit -m "Pencatat pengeluaran pertama"
   git branch -M main
   git remote add origin https://github.com/USERNAME/expense-tracker.git
   git push -u origin main
   ```
2. Buka [share.streamlit.io](https://share.streamlit.io) dan login dengan akun GitHub.
3. Klik **Create app** → pilih repository `expense-tracker`, branch `main`, dan main file path `app.py`.
4. Klik **Deploy**. Setelah beberapa menit, aplikasi bisa diakses lewat link publik.

## 🧠 Cara Kerja Session State

- `st.session_state` adalah penyimpanan di memori server yang terikat pada **satu sesi browser (satu tab)**.
- Streamlit menjalankan ulang `app.py` dari atas setiap ada interaksi. Variabel biasa akan ter-reset, tapi isi `st.session_state` bertahan selama sesi hidup.
- `st.session_state.expenses` diisi `[]` hanya jika belum ada, lalu dipakai sebagai daftar pengeluaran.
- Tombol memakai `on_click` (callback) agar data diubah **sebelum** halaman digambar ulang. Karena itu total dan daftar langsung ter-update.
- Tab ditutup atau di-refresh → sesi baru → `expenses` kembali kosong. Ini memang disengaja.
- Setiap pengeluaran berbentuk dict: `{id, name, amount, category, time}`.

## 📝 Catatan

- Jam input memakai zona waktu **WIB (UTC+7)**. Server Streamlit Cloud berjalan di UTC, jadi offset dihitung manual tanpa library tambahan.
- Fitur hapus per item membutuhkan Streamlit **≥ 1.39** (dukungan `key` pada container).
- Jika tampilan terlihat gelap, pastikan folder `.streamlit/config.toml` ikut ter-commit.
