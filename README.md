# Natuna GPS Spoofing Detection

Proyek ini adalah sistem deteksi anomali navigasi berbasis perangkat lunak untuk mengidentifikasi indikasi spoofing GPS pada kapal, dengan fokus pada wilayah Laut Natuna Utara. Aplikasi ini memanfaatkan data navigasi seperti latitude, longitude, speed over ground (SOG), dan course over ground (COG) untuk menghasilkan skor risiko dan menilai apakah suatu pergerakan kapal mencurigakan.

## Tujuan Proyek

Proyek ini dibangun untuk:

- mendeteksi perilaku navigasi yang tidak wajar,
- mengidentifikasi potensi spoofing GPS secara dini,
- memberikan penilaian risiko dalam bentuk kategori normal, low risk, medium risk, dan high risk,
- menyediakan antarmuka interaktif untuk analisis, simulasi, dan pelaporan.

## Fitur Utama

- Deteksi anomaly berbasis:
  - speed check,
  - course/rate of turn check,
  - geofence check,
  - border proximity check.
- Mesin risk scoring untuk menentukan tingkat ancaman.
- Simulasi skenario serangan seperti:
  - normal route,
  - sudden jump,
  - slow drift,
  - geofence escape.
- Dashboard interaktif berbasis Streamlit.
- Sistem login dan role-based access (admin, analyst, user).
- Pencatatan audit dan laporan hasil analisis.
- Dukungan eksperimen benchmarking dan evaluasi performa.
- Mode eksperimen enkripsi/Paillier untuk analisis yang lebih privat dan aman.

## Teknologi yang Digunakan

- Python
- Streamlit
- Pandas
- Folium / Plotly untuk visualisasi
- SQLite untuk basis data lokal
- Shapely untuk geospatial logic
- Paillier-based crypto experiment untuk mode encrypted analysis

## Struktur Proyek

- app.py: antarmuka utama aplikasi Streamlit
- detection_engine.py: logika deteksi anomali
- risk_engine.py: perhitungan skor risiko
- data_loader.py: pemrosesan dataset input
- simulation.py: generator data simulasi serangan
- dashboard.py: komponen visual dashboard
- report.py dan report_generator.py: pembuatan laporan
- auth.py dan admin.py: autentikasi serta panel admin
- audit.py: pencatatan aktivitas pengguna
- benchmark.py: pengukuran performa dan benchmark
- database.py: manajemen database lokal
- crypto_engine.py dan crypto_keys.py: eksperimen enkripsi homomorphic

## Dataset

Proyek ini dapat memproses dataset yang berada di folder datasets/, antara lain:

- normal_route.csv
- sudden_jump.csv
- slow_drift.csv
- mixed_attack_spoofing.csv
- geofence_escape.csv

## Cara Menjalankan

1. Aktifkan environment virtual:

   ```powershell
   .\venv\Scripts\Activate.ps1
   ```

2. Jalankan aplikasi:

   ```powershell
   streamlit run app.py
   ```

3. Buka browser ke alamat yang ditampilkan oleh Streamlit.

## Kredensial default

Aplikasi ini sudah menyediakan akun demo:

- admin / admin123
- analyst / analyst123
- user / user123

## Catatan

Proyek ini merupakan prototipe riset dan fokus utamanya adalah demonstrasi deteksi GPS spoofing berbasis data navigasi, bukan implementasi sistem keamanan maritim produksi.
