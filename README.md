<p align="center">
  <h1 align="center">📶 Simulasi Modulasi Digital</h1>
  <p align="center">
    Aplikasi interaktif untuk mensimulasikan dan memvisualisasikan
    <b>Amplitude Shift Keying (ASK)</b>, <b>Frequency Shift Keying (FSK)</b>,
    <b>Phase Shift Keying (PSK)</b>, dan
    <b>Quadrature Amplitude Modulation (QAM)</b> menggunakan Streamlit.
  </p>
</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-blue?logo=python&logoColor=white" alt="Python Version">
  <img src="https://img.shields.io/badge/Streamlit-1.30%2B-FF4B4B?logo=streamlit&logoColor=white" alt="Streamlit">
  <img src="https://img.shields.io/badge/NumPy-1.24%2B-013243?logo=numpy&logoColor=white" alt="NumPy">
  <img src="https://img.shields.io/badge/License-MIT-green.svg" alt="License: MIT">
</p>

---

## 📷 Preview

<table>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshot-01-beranda.png" alt="Tampilan beranda aplikasi"><br>
      <sub><b>Tampilan awal aplikasi</b> — header dan sidebar parameter simulasi</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshot-02-ask.png" alt="Simulasi Amplitude Shift Keying"><br>
      <sub><b>Amplitude Shift Keying (ASK)</b> — bit stream, carrier, dan hasil modulasi</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshot-03-fsk.png" alt="Simulasi Frequency Shift Keying"><br>
      <sub><b>Frequency Shift Keying (FSK)</b> — bit stream, carrier, dan hasil modulasi</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshot-04-psk.png" alt="Simulasi Phase Shift Keying"><br>
      <sub><b>Phase Shift Keying (PSK)</b> — bit stream, carrier, dan hasil modulasi</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshot-05-qam.png" alt="Simulasi Quadrature Amplitude Modulation"><br>
      <sub><b>Quadrature Amplitude Modulation (QAM)</b> — sinyal termodulasi dan constellation diagram (I-Q plot)</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshot-06-perbandingan.png" alt="Perbandingan ASK vs FSK vs PSK"><br>
      <sub><b>Perbandingan ASK vs FSK vs PSK</b> — satu bit stream yang sama untuk ketiga modulasi</sub>
    </td>
  </tr>
  <tr>
    <td align="center" width="50%">
      <img src="docs/screenshot-07-spektrum.png" alt="Spektrum frekuensi FFT"><br>
      <sub><b>Spektrum Frekuensi (FFT)</b> — perbandingan bandwidth ASK vs FSK vs PSK vs QAM</sub>
    </td>
    <td align="center" width="50%">
      <img src="docs/screenshot-08-noise-ber.png" alt="Simulasi noise AWGN dan BER"><br>
      <sub><b>Noise & BER</b> — sinyal sebelum/sesudah AWGN dan perbandingan BER antar modulasi</sub>
    </td>
  </tr>
</table>

---

## 📑 Daftar Isi

1. [Cara Instalasi & Menjalankan Aplikasi](#-cara-instalasi--menjalankan-aplikasi)
2. [Apa itu Modulasi Digital?](#-apa-itu-modulasi-digital)
3. [Amplitude Shift Keying (ASK)](#-amplitude-shift-keying-ask)
4. [Frequency Shift Keying (FSK)](#-frequency-shift-keying-fsk)
5. [Phase Shift Keying (PSK)](#-phase-shift-keying-psk)
6. [Quadrature Amplitude Modulation (QAM)](#-quadrature-amplitude-modulation-qam)
7. [Constellation Diagram](#-constellation-diagram)
8. [Bit Error Rate (BER) dan SNR](#-bit-error-rate-ber-dan-snr)
9. [Tabel Perbandingan ASK vs FSK vs PSK vs QAM](#-tabel-perbandingan-ask-vs-fsk-vs-psk-vs-qam)
10. [Cara Menggunakan Aplikasi](#-cara-menggunakan-aplikasi)
11. [Struktur Project](#-struktur-project)
12. [Lisensi](#-lisensi)
13. [Catatan](#-catatan)

---

## 🚀 Cara Instalasi & Menjalankan Aplikasi

### 1. Clone repository

```bash
git clone <url-repository-anda>
cd "MODULASI DIGITAL"
```

### 2. Install dependency

Disarankan menggunakan virtual environment terlebih dahulu:

```bash
python -m venv venv
venv\Scripts\activate      # Windows
# source venv/bin/activate # macOS/Linux
```

Kemudian install seluruh dependency:

```bash
pip install -r requirements.txt
```

### 3. Jalankan aplikasi

```bash
streamlit run app.py
```

Aplikasi akan otomatis terbuka di browser pada alamat `http://localhost:8501`.

---

## 📘 Apa itu Modulasi Digital?

**Modulasi digital** adalah proses mengubah salah satu parameter (amplitudo,
frekuensi, atau fase) dari sinyal pembawa (**carrier signal**) agar
bervariasi sesuai dengan data digital berupa deretan bit (**bit stream**,
0 dan 1) — berbeda dengan **modulasi analog** yang mengubah parameter
carrier mengikuti sinyal pesan kontinu (misalnya gelombang sinus suara).

Perbedaan utama dengan modulasi analog:

| Aspek | Modulasi Analog | Modulasi Digital |
|---|---|---|
| Sinyal pesan | Kontinu (sinyal analog, mis. suara) | Diskrit (deretan bit 0/1) |
| Parameter carrier | Berubah **kontinu** mengikuti amplitudo sinyal pesan | Berubah **diskrit/bertingkat** mengikuti nilai bit |
| Ketahanan noise | Lebih rentan terhadap distorsi bertahap | Dapat dideteksi & dikoreksi (regenerasi sinyal) |
| Contoh skema | AM, FM, PM | ASK, FSK, PSK, QAM |

Modulasi digital banyak digunakan pada sistem telekomunikasi modern (Wi-Fi,
4G/5G, modem kabel, satelit) karena lebih tahan terhadap noise, mendukung
enkripsi & kompresi data, serta memungkinkan deteksi dan koreksi error.
Project ini merupakan **lanjutan** dari project sebelumnya, [Simulasi
Modulasi Analog (AM/FM/PM)](../MODULASI), sebagai pasangan pembelajaran
modulasi analog vs digital.

Aplikasi ini menyimulasikan empat skema modulasi digital dasar: **ASK**,
**FSK**, **PSK**, dan **QAM**.

---

## 🟧 Amplitude Shift Keying (ASK)

**Definisi:** ASK adalah teknik modulasi digital di mana **amplitudo**
sinyal carrier diubah sesuai nilai bit data, sementara frekuensi dan fase
carrier dijaga tetap konstan.

**Rumus matematis:**

```
s_ASK(t) = A(b) · cos(2π fc t)
A(b) = A0 jika b = 0, A1 jika b = 1
```

**Parameter yang mempengaruhi:**

- `fc` — frekuensi carrier
- `A0`, `A1` — amplitudo carrier untuk bit 0 dan bit 1 (jika `A0 = 0`,
  menjadi **On-Off Keying / OOK**)
- `bit rate` — kecepatan data (bps)

**Kelebihan & kekurangan:**

| Kelebihan | Kekurangan |
|---|---|
| Implementasi paling sederhana, bandwidth sempit | Paling rentan terhadap noise karena informasi dibawa pada amplitudo |
| Cocok untuk kanal dengan noise rendah (mis. fiber optic jarak dekat) | Efisiensi daya rendah, sulit diandalkan pada kanal yang berisik |

**Aplikasi nyata:** Transmisi sederhana pada fiber optic (on-off keying
LED/laser), RFID pasif jarak dekat, serta remote control inframerah.

---

## 🟪 Frequency Shift Keying (FSK)

**Definisi:** FSK adalah teknik modulasi digital di mana **frekuensi**
sinyal carrier diubah sesuai nilai bit data, sementara amplitudo carrier
dijaga tetap konstan.

**Rumus matematis:**

```
s_FSK(t) = Ac · cos(2π f(b) t)
f(b) = f0 jika b = 0, f1 jika b = 1
```

**Parameter yang mempengaruhi:**

- `Ac` — amplitudo carrier
- `f0`, `f1` — frekuensi carrier untuk bit 0 dan bit 1
- `bit rate` — kecepatan data (bps)

**Kelebihan & kekurangan:**

| Kelebihan | Kekurangan |
|---|---|
| Lebih tahan terhadap noise amplitudo dibanding ASK | Membutuhkan bandwidth lebih lebar (dua frekuensi berbeda) |
| Rangkaian demodulasi relatif sederhana (deteksi energi per frekuensi) | Kecepatan data terbatas dibanding PSK/QAM pada bandwidth yang sama |

**Aplikasi nyata:** Modem telepon lama (dial-up), RFID, pager, serta
beberapa sistem telemetri dan komunikasi radio sederhana.

---

## 🟩 Phase Shift Keying (PSK)

**Definisi:** PSK adalah teknik modulasi digital di mana **fase** sinyal
carrier diubah sesuai nilai bit data, sementara amplitudo dan frekuensi
carrier dijaga tetap konstan.

**Rumus matematis:**

```
s_PSK(t) = Ac · cos(2π fc t + φ(b))
φ(b) = φ0 jika b = 0, φ1 jika b = 1
```

**Parameter yang mempengaruhi:**

- `Ac`, `fc` — amplitudo dan frekuensi carrier
- `φ0`, `φ1` — sudut fase untuk bit 0 dan bit 1 (default 0° dan 180° →
  **Binary PSK / BPSK**)
- `bit rate` — kecepatan data (bps)

**Kelebihan & kekurangan:**

| Kelebihan | Kekurangan |
|---|---|
| Tahan terhadap noise, bandwidth sempit (mirip ASK) | Membutuhkan demodulasi koheren (referensi fase di penerima) |
| Efisiensi daya lebih baik dibanding ASK/FSK | Rentan terhadap pergeseran fase pada kanal (phase ambiguity) |

**Aplikasi nyata:** Wi-Fi (802.11), komunikasi satelit, Bluetooth, serta
sistem GPS.

---

## 🟦 Quadrature Amplitude Modulation (QAM)

**Definisi:** QAM adalah teknik modulasi digital yang menggabungkan
**amplitudo** dan **fase** sekaligus, dengan memodulasi dua carrier
ortogonal (cosinus/In-Phase dan sinus/Quadrature) menggunakan level
amplitudo berbeda. Bit dikelompokkan menjadi **simbol** (2 bit/simbol
untuk 4-QAM, 4 bit/simbol untuk 16-QAM) sehingga setiap simbol dapat
membawa lebih dari satu bit informasi.

**Rumus matematis:**

```
s_QAM(t) = Ac · [ I(t) · cos(2π fc t) − Q(t) · sin(2π fc t) ]
```

di mana `I(t)` dan `Q(t)` adalah level amplitudo In-Phase dan Quadrature
hasil pemetaan (Gray coding) dari setiap simbol.

**Parameter yang mempengaruhi:**

- `Ac`, `fc` — amplitudo maksimum dan frekuensi carrier
- `M` — ukuran QAM (4 atau 16), menentukan jumlah bit per simbol
- `bit rate` — kecepatan data (bps), menentukan symbol rate = bit rate / bit per simbol

**Kelebihan & kekurangan:**

| Kelebihan | Kekurangan |
|---|---|
| Efisiensi spektral/data tertinggi (banyak bit per simbol) | Paling rentan terhadap noise karena titik constellation lebih rapat, terutama pada M besar |
| Bandwidth per bit lebih hemat dibanding ASK/FSK/PSK biner | Membutuhkan demodulasi koheren yang presisi (estimasi I dan Q) |

**Aplikasi nyata:** Modem kabel (DOCSIS), jaringan seluler 4G LTE dan 5G,
serta Wi-Fi modern (802.11ac/ax menggunakan hingga 1024-QAM).

---

## 🎯 Constellation Diagram

**Constellation diagram** adalah plot dua dimensi yang menampilkan setiap
simbol termodulasi sebagai titik pada bidang **In-Phase (I)** vs
**Quadrature (Q)**. Diagram ini sangat berguna untuk skema modulasi yang
melibatkan fase dan/atau amplitudo (**PSK** dan **QAM**), karena:

- Menunjukkan secara visual seberapa jauh titik-titik simbol yang diterima
  bergeser dari posisi idealnya (indikasi noise/distorsi kanal).
- Semakin rapat jarak antar titik constellation (semakin besar `M`),
  semakin tinggi efisiensi data per simbol, namun semakin rentan terhadap
  kesalahan deteksi akibat noise.
- Menjadi alat diagnostik standar pada perangkat penerima nyata (modem,
  radio digital) untuk menilai kualitas sinyal yang diterima.

---

## 📉 Bit Error Rate (BER) dan SNR

**Signal-to-Noise Ratio (SNR)** adalah perbandingan antara daya sinyal
dan daya noise pada suatu kanal, biasanya dinyatakan dalam desibel (dB):

```
SNR(dB) = 10 · log10(P_signal / P_noise)
```

**Bit Error Rate (BER)** adalah rasio jumlah bit yang salah diterima
terhadap jumlah total bit yang dikirim:

```
BER = jumlah bit salah / jumlah bit total
```

Kedua metrik ini penting karena menjadi tolok ukur utama untuk menilai
**performa dan keandalan** suatu skema modulasi pada kanal yang berisik
(noisy channel):

- SNR yang rendah (noise besar) umumnya menyebabkan BER yang lebih tinggi.
- Setiap skema modulasi memiliki ketahanan berbeda terhadap noise pada
  SNR yang sama — inilah yang disimulasikan pada tab **Noise & BER**
  aplikasi ini menggunakan kanal **AWGN (Additive White Gaussian Noise)**.
- Perancang sistem telekomunikasi menggunakan kurva BER vs SNR untuk
  memilih skema modulasi yang sesuai dengan kondisi kanal yang tersedia.

---

## 📊 Tabel Perbandingan ASK vs FSK vs PSK vs QAM

| Aspek | ASK | FSK | PSK | QAM |
|---|---|---|---|---|
| **Bandwidth** | Sempit | Lebar (dua frekuensi) | Sempit, mirip ASK | Sempit, sangat efisien terhadap data yang dibawa |
| **Ketahanan terhadap noise** | Rendah | Sedang | Tinggi | Sedang–tinggi (menurun saat M besar) |
| **Kompleksitas** | Sederhana | Sedang | Sedang (perlu referensi fase) | Tinggi (perlu estimasi I & Q presisi) |
| **Efisiensi data (bit/simbol)** | 1 bit/simbol | 1 bit/simbol | 1 bit/simbol (BPSK) | 2 bit/simbol (4-QAM), 4 bit/simbol (16-QAM), dst. |
| **Aplikasi nyata** | Fiber optic sederhana, RFID, remote inframerah | Modem lama, RFID, pager | Wi-Fi, satelit, Bluetooth, GPS | Modem kabel, 4G/5G, Wi-Fi modern |

---

## 🖱️ Cara Menggunakan Aplikasi

Aplikasi terdiri dari **sidebar parameter** dan **7 tab utama**:

**Sidebar — Parameter Simulasi:**

- **Sumber Bit Stream** — pilih antara input manual (text input, mis.
  `1 0 1 1 0 0 1 0`) atau bit acak (slider jumlah bit + seed).
- **Carrier & Waktu** — `fc` (frekuensi carrier), `Ac` (amplitudo carrier),
  `bit rate` (bps), dan `sample rate` (Hz, mengatur kehalusan grafik).
- **Parameter ASK** — `A0` dan `A1`, amplitudo carrier untuk bit 0 dan 1.
- **Parameter FSK** — `f0` dan `f1`, frekuensi carrier untuk bit 0 dan 1.
- **Parameter PSK** — sudut fase untuk bit 0 dan bit 1 (derajat).
- **Parameter QAM** — ukuran modulasi `M` (4-QAM atau 16-QAM).

**Tab aplikasi:**

1. **🟧 ASK** — grafik bit stream, carrier, dan hasil modulasi ASK, beserta
   penjelasan rumus dan aplikasi nyata.
2. **🟪 FSK** — grafik dan penjelasan FSK.
3. **🟩 PSK** — grafik dan penjelasan PSK.
4. **🟦 QAM** — grafik sinyal QAM beserta **constellation diagram** (I-Q
   plot) dan pengelompokan bit menjadi simbol.
5. **⚖️ Perbandingan** — menampilkan ASK, FSK, PSK sekaligus menggunakan
   bit stream yang sama untuk membandingkan perbedaan bentuk gelombang.
6. **📊 Spektrum Frekuensi** — hasil FFT dari ASK, FSK, PSK, dan QAM untuk
   membandingkan bandwidth masing-masing modulasi.
7. **📶 Noise & BER** — menambahkan AWGN dengan level SNR yang dapat
   diatur, menampilkan sinyal sebelum/sesudah noise, serta menghitung dan
   membandingkan BER keempat modulasi.

Ubah nilai slider di sidebar kapan saja untuk melihat perubahan grafik
secara real-time — cocok untuk demonstrasi dan presentasi di kelas.

---

## 🗂️ Struktur Project

```
MODULASI DIGITAL/
├── app.py              # Aplikasi utama Streamlit (UI & visualisasi)
├── modulation.py         # Modul fungsi-fungsi modulasi (ASK, FSK, PSK, QAM, AWGN, BER, FFT)
├── requirements.txt     # Daftar dependency Python
├── README.md            # Dokumentasi project
├── LICENSE               # Lisensi MIT
├── .gitignore            # Daftar file/folder yang diabaikan Git
└── docs/                 # Kumpulan screenshot aplikasi
```

---

## 📄 Lisensi

Project ini dilisensikan di bawah [MIT License](LICENSE).

---

## 📝 Catatan

Project ini dibuat untuk keperluan tugas mata kuliah **Jaringan
Telekomunikasi** sebagai media simulasi dan pembelajaran konsep modulasi
digital (ASK, FSK, PSK, dan QAM), dan merupakan **lanjutan** dari project
sebelumnya, **Simulasi Modulasi Analog (AM, FM, PM)**, sehingga kedua
project ini disarankan dipelajari secara berurutan sebagai satu rangkaian
pembelajaran modulasi analog → digital.
