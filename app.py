"""
app.py

Aplikasi Streamlit interaktif untuk simulasi dan visualisasi empat jenis
modulasi digital: Amplitude Shift Keying (ASK), Frequency Shift Keying
(FSK), Phase Shift Keying (PSK), dan Quadrature Amplitude Modulation (QAM).

Dibuat untuk keperluan tugas kuliah Jaringan Telekomunikasi, sebagai
lanjutan dari project simulasi Modulasi Analog (AM/FM/PM).
"""

import matplotlib.pyplot as plt
import numpy as np
import streamlit as st

from modulation import (
    add_awgn_noise,
    compute_ber,
    compute_spectrum,
    demod_ask,
    demod_fsk,
    demod_psk,
    demod_qam,
    generate_ask,
    generate_bits,
    generate_carrier,
    generate_fsk,
    generate_psk,
    generate_qam,
    generate_time_array,
    get_qam_reference_constellation,
    parse_bit_string,
)

st.set_page_config(
    page_title="Simulasi Modulasi Digital",
    page_icon="📶",
    layout="wide",
)

# ---------------------------------------------------------------------------
# Sidebar — parameter kontrol
# ---------------------------------------------------------------------------
st.sidebar.title("⚙️ Parameter Simulasi")

st.sidebar.subheader("Sumber Bit Stream")
bit_source = st.sidebar.radio(
    "Sumber data bit", ["Acak (Random)", "Manual"], horizontal=True
)

if bit_source == "Manual":
    bit_text = st.sidebar.text_input(
        "Bit stream (pisahkan dengan spasi)", value="1 0 1 1 0 0 1 0"
    )
    try:
        bits = parse_bit_string(bit_text)
    except ValueError as exc:
        st.sidebar.error(str(exc))
        st.stop()
else:
    n_bits = st.sidebar.slider("Jumlah bit", 4, 32, 8, step=1)
    seed = st.sidebar.number_input(
        "Seed acak (ubah untuk pola bit baru)", min_value=0, max_value=9999, value=42
    )
    bits = generate_bits(n_bits, seed=seed)

st.sidebar.caption(f"Bit stream: `{' '.join(str(b) for b in bits)}` ({len(bits)} bit)")

st.sidebar.subheader("Carrier & Waktu")
fc = st.sidebar.slider("Frekuensi carrier, fc (Hz)", 10, 500, 200, step=5)
Ac = st.sidebar.slider("Amplitudo carrier, Ac (V)", 0.1, 5.0, 1.0, step=0.1)
bit_rate = st.sidebar.slider("Bit rate (bps)", 1, 100, 10, step=1)
sample_rate = st.sidebar.slider("Sample rate (Hz)", 500, 20000, 5000, step=500)

if sample_rate < 10 * fc:
    st.sidebar.warning(
        "⚠️ Sample rate kurang dari 10× fc — grafik sinyal carrier/modulasi "
        "mungkin terlihat kurang halus."
    )

st.sidebar.subheader("Parameter ASK")
A0 = st.sidebar.slider("Amplitudo bit 0, A0 (V)", 0.0, 5.0, 0.0, step=0.1)
A1 = st.sidebar.slider("Amplitudo bit 1, A1 (V)", 0.0, 5.0, 1.0, step=0.1)

st.sidebar.subheader("Parameter FSK")
f0 = st.sidebar.slider("Frekuensi bit 0, f0 (Hz)", 10, 500, 100, step=5)
f1 = st.sidebar.slider("Frekuensi bit 1, f1 (Hz)", 10, 500, 300, step=5)

st.sidebar.subheader("Parameter PSK")
phase0 = st.sidebar.slider("Fase bit 0 (derajat)", 0, 360, 0, step=5)
phase1 = st.sidebar.slider("Fase bit 1 (derajat)", 0, 360, 180, step=5)

st.sidebar.subheader("Parameter QAM")
M = st.sidebar.selectbox("Ukuran QAM", [4, 16], index=0, format_func=lambda m: f"{m}-QAM")

# ---------------------------------------------------------------------------
# Header
# ---------------------------------------------------------------------------
st.title("📶 Simulasi & Visualisasi Modulasi Digital")
st.caption(
    "Simulasi interaktif Amplitude Shift Keying (ASK), Frequency Shift Keying (FSK), "
    "Phase Shift Keying (PSK), dan Quadrature Amplitude Modulation (QAM) — "
    "Tugas Mata Kuliah Jaringan Telekomunikasi"
)

# ---------------------------------------------------------------------------
# Pra-komputasi sinyal (dipakai ulang di beberapa tab)
# ---------------------------------------------------------------------------
samples_per_bit = int(sample_rate / bit_rate)
bit_waveform_main = np.repeat(bits, samples_per_bit)

t_ask, ask_signal = generate_ask(bits, A0, A1, fc, sample_rate, bit_rate)
t_fsk, fsk_signal = generate_fsk(bits, f0, f1, Ac, sample_rate, bit_rate)
t_psk, psk_signal = generate_psk(bits, phase0, phase1, Ac, fc, sample_rate, bit_rate)
t_qam, qam_signal, I_syms, Q_syms, bits_qam = generate_qam(
    bits, M, Ac, fc, sample_rate, bit_rate
)
bit_waveform_qam = np.repeat(bits_qam, samples_per_bit)

carrier_ask = generate_carrier(Ac, fc, t_ask)
carrier_fsk = generate_carrier(Ac, (f0 + f1) / 2, t_fsk)
carrier_psk = generate_carrier(Ac, fc, t_psk)
carrier_qam = generate_carrier(Ac, fc, t_qam)


def plot_digital_signals(
    t: np.ndarray,
    bit_waveform: np.ndarray,
    carrier: np.ndarray,
    modulated: np.ndarray,
    modulated_label: str,
    carrier_label: str = "Sinyal Pembawa (Carrier Signal)",
) -> plt.Figure:
    """Membuat figure 3 subplot vertikal: bit stream, carrier, dan hasil modulasi."""
    fig, axes = plt.subplots(3, 1, figsize=(10, 7), sharex=True)

    axes[0].plot(t, bit_waveform, color="tab:blue", linewidth=1.5)
    axes[0].set_title("Bit Stream Data Digital")
    axes[0].set_ylabel("Bit")
    axes[0].set_yticks([0, 1])
    axes[0].grid(alpha=0.3)

    axes[1].plot(t, carrier, color="gray")
    axes[1].set_title(carrier_label)
    axes[1].set_ylabel("Amplitudo (V)")
    axes[1].grid(alpha=0.3)

    axes[2].plot(t, modulated, color="red", linewidth=1.5)
    axes[2].set_title(modulated_label)
    axes[2].set_ylabel("Amplitudo (V)")
    axes[2].set_xlabel("Waktu (detik)")
    axes[2].grid(alpha=0.3)

    fig.tight_layout()
    return fig


def plot_constellation(I_syms: np.ndarray, Q_syms: np.ndarray, M: int) -> plt.Figure:
    """Membuat constellation diagram (scatter I vs Q) untuk sinyal QAM."""
    I_ref, Q_ref = get_qam_reference_constellation(M)

    fig, ax = plt.subplots(figsize=(5, 5))
    ax.scatter(I_ref, Q_ref, color="lightgray", s=100, zorder=2, label="Titik ideal")
    ax.scatter(I_syms, Q_syms, color="red", s=80, zorder=3, label="Simbol dikirim")
    ax.axhline(0, color="gray", linewidth=0.5)
    ax.axvline(0, color="gray", linewidth=0.5)
    ax.set_xlim(-1.5, 1.5)
    ax.set_ylim(-1.5, 1.5)
    ax.set_xlabel("In-Phase (I)")
    ax.set_ylabel("Quadrature (Q)")
    ax.set_title(f"Constellation Diagram — {M}-QAM")
    ax.set_aspect("equal")
    ax.grid(alpha=0.3)
    ax.legend(loc="upper right", fontsize=8)
    fig.tight_layout()
    return fig


tab_ask, tab_fsk, tab_psk, tab_qam, tab_compare, tab_spectrum, tab_noise = st.tabs(
    [
        "🟧 ASK",
        "🟪 FSK",
        "🟩 PSK",
        "🟦 QAM",
        "⚖️ Perbandingan",
        "📊 Spektrum Frekuensi",
        "📶 Noise & BER",
    ]
)

# ---------------------------------------------------------------------------
# Tab ASK
# ---------------------------------------------------------------------------
with tab_ask:
    st.header("Amplitude Shift Keying (ASK)")

    with st.expander("ℹ️ Penjelasan Amplitude Shift Keying", expanded=False):
        st.markdown("**Rumus matematis:**")
        st.latex(
            r"s_{ASK}(t) = A(b) \cos(2\pi f_c t), \quad "
            r"A(b) = \begin{cases} A_0 & b = 0 \\ A_1 & b = 1 \end{cases}"
        )
        st.markdown(
            """
**Cara kerja:** Amplitudo sinyal carrier diubah sesuai nilai bit data,
sedangkan frekuensi dan fase carrier tetap konstan. Bit 0 direpresentasikan
dengan amplitudo A0 dan bit 1 dengan amplitudo A1. Jika A0 = 0, skema ini
disebut **On-Off Keying (OOK)** — bentuk ASK paling sederhana, carrier
"dimatikan" untuk bit 0 dan "dinyalakan" untuk bit 1.

**Contoh aplikasi nyata:** Transmisi sederhana pada fiber optic (on-off
keying LED/laser), RFID pasif jarak dekat, serta remote control inframerah.
            """
        )

    st.pyplot(
        plot_digital_signals(
            t_ask, bit_waveform_main, carrier_ask, ask_signal, "Sinyal ASK (Modulated)"
        )
    )

# ---------------------------------------------------------------------------
# Tab FSK
# ---------------------------------------------------------------------------
with tab_fsk:
    st.header("Frequency Shift Keying (FSK)")

    with st.expander("ℹ️ Penjelasan Frequency Shift Keying", expanded=False):
        st.markdown("**Rumus matematis:**")
        st.latex(
            r"s_{FSK}(t) = A_c \cos(2\pi f(b) t), \quad "
            r"f(b) = \begin{cases} f_0 & b = 0 \\ f_1 & b = 1 \end{cases}"
        )
        st.markdown(
            """
**Cara kerja:** Frekuensi sinyal carrier diubah sesuai nilai bit data,
sedangkan amplitudo tetap konstan. Bit 0 direpresentasikan dengan frekuensi
f0 dan bit 1 dengan frekuensi f1. Karena FSK tidak memiliki satu frekuensi
carrier tunggal, grafik "sinyal pembawa" di bawah ditampilkan sebagai
referensi pada frekuensi rata-rata (f0 + f1) / 2.

**Contoh aplikasi nyata:** Modem telepon lama (dial-up), RFID, pager, serta
beberapa sistem telemetri dan komunikasi radio sederhana.
            """
        )

    st.pyplot(
        plot_digital_signals(
            t_fsk,
            bit_waveform_main,
            carrier_fsk,
            fsk_signal,
            "Sinyal FSK (Modulated)",
            carrier_label="Sinyal Pembawa (Referensi Frekuensi Rata-rata)",
        )
    )

# ---------------------------------------------------------------------------
# Tab PSK
# ---------------------------------------------------------------------------
with tab_psk:
    st.header("Phase Shift Keying (PSK)")

    with st.expander("ℹ️ Penjelasan Phase Shift Keying", expanded=False):
        st.markdown("**Rumus matematis:**")
        st.latex(
            r"s_{PSK}(t) = A_c \cos(2\pi f_c t + \varphi(b)), \quad "
            r"\varphi(b) = \begin{cases} \varphi_0 & b = 0 \\ \varphi_1 & b = 1 \end{cases}"
        )
        st.markdown(
            """
**Cara kerja:** Fase sinyal carrier diubah sesuai nilai bit data, sedangkan
amplitudo dan frekuensi tetap konstan. Dengan φ0 = 0° dan φ1 = 180°, skema
ini menjadi **Binary PSK (BPSK)** — bit 0 dan bit 1 direpresentasikan oleh
dua sinyal yang berlawanan fase (terbalik 180°).

**Contoh aplikasi nyata:** Wi-Fi (802.11), komunikasi satelit, Bluetooth,
serta sistem GPS.
            """
        )

    st.pyplot(
        plot_digital_signals(
            t_psk, bit_waveform_main, carrier_psk, psk_signal, "Sinyal PSK (Modulated)"
        )
    )

# ---------------------------------------------------------------------------
# Tab QAM
# ---------------------------------------------------------------------------
with tab_qam:
    st.header("Quadrature Amplitude Modulation (QAM)")

    with st.expander("ℹ️ Penjelasan Quadrature Amplitude Modulation", expanded=False):
        st.markdown("**Rumus matematis:**")
        st.latex(
            r"s_{QAM}(t) = A_c \left[ I(t) \cos(2\pi f_c t) - Q(t) \sin(2\pi f_c t) \right]"
        )
        st.markdown(
            """
**Cara kerja:** QAM menggabungkan **amplitudo** dan **fase** sekaligus
dengan memodulasi dua carrier yang saling ortogonal (cosinus sebagai
komponen In-Phase dan sinus sebagai komponen Quadrature) menggunakan level
amplitudo berbeda. Bit dikelompokkan menjadi simbol — 2 bit/simbol untuk
4-QAM, 4 bit/simbol untuk 16-QAM — sehingga QAM dapat mengirim lebih banyak
bit per simbol dibanding ASK/FSK/PSK biner, meningkatkan efisiensi data
pada bandwidth yang sama.

**Contoh aplikasi nyata:** Modem kabel (DOCSIS), jaringan seluler 4G LTE
dan 5G, serta Wi-Fi modern (802.11ac/ax menggunakan hingga 1024-QAM).
            """
        )

    if len(bits_qam) != len(bits):
        st.info(
            f"ℹ️ Jumlah bit ({len(bits)}) tidak habis dibagi jumlah bit/simbol "
            f"{M}-QAM, sehingga ditambahkan padding {len(bits_qam) - len(bits)} "
            f"bit '0' di akhir → total {len(bits_qam)} bit digunakan."
        )

    st.pyplot(
        plot_digital_signals(
            t_qam,
            bit_waveform_qam,
            carrier_qam,
            qam_signal,
            "Sinyal QAM (Modulated)",
            carrier_label="Sinyal Pembawa (Referensi In-Phase)",
        )
    )

    st.subheader("Constellation Diagram (I-Q Plot)")
    col1, col2 = st.columns([1, 1])
    with col1:
        st.pyplot(plot_constellation(I_syms, Q_syms, M))
    with col2:
        st.markdown(
            f"""
Constellation diagram menampilkan setiap simbol sebagai titik pada bidang
I-Q (In-Phase vs Quadrature). Titik **abu-abu** menunjukkan seluruh titik
constellation ideal untuk **{M}-QAM** ({int(np.log2(M))} bit/simbol),
sedangkan titik **merah** menunjukkan simbol yang benar-benar dikirim pada
bit stream saat ini.

Semakin banyak titik constellation (semakin besar M), semakin banyak bit
yang dapat dikirim per simbol, namun jarak antar titik semakin rapat
sehingga QAM orde tinggi lebih rentan terhadap noise.
            """
        )

# ---------------------------------------------------------------------------
# Tab Perbandingan
# ---------------------------------------------------------------------------
with tab_compare:
    st.header("⚖️ Perbandingan ASK vs FSK vs PSK")
    st.markdown(
        "Ketiga sinyal di bawah ini menggunakan **bit stream yang sama** "
        "agar perbedaan bentuk gelombang antar jenis modulasi terlihat jelas."
    )

    fig, axes = plt.subplots(4, 1, figsize=(10, 9), sharex=True)

    axes[0].plot(t_ask, bit_waveform_main, color="tab:blue", linewidth=1.5)
    axes[0].set_title("Bit Stream Data Digital")
    axes[0].set_yticks([0, 1])
    axes[0].grid(alpha=0.3)

    axes[1].plot(t_ask, ask_signal, color="darkorange", linewidth=1.3)
    axes[1].set_title("Amplitude Shift Keying (ASK)")
    axes[1].grid(alpha=0.3)

    axes[2].plot(t_fsk, fsk_signal, color="purple", linewidth=1.3)
    axes[2].set_title("Frequency Shift Keying (FSK)")
    axes[2].grid(alpha=0.3)

    axes[3].plot(t_psk, psk_signal, color="seagreen", linewidth=1.3)
    axes[3].set_title("Phase Shift Keying (PSK)")
    axes[3].set_xlabel("Waktu (detik)")
    axes[3].grid(alpha=0.3)

    for ax in axes:
        ax.set_ylabel("Amplitudo")

    fig.tight_layout()
    st.pyplot(fig)

    with st.expander("ℹ️ Ringkasan Perbedaan"):
        st.markdown(
            """
- **ASK**: perubahan terlihat pada **tinggi/amplitudo** sinyal, frekuensi
  dan fase osilasi tetap.
- **FSK**: perubahan terlihat pada **kerapatan osilasi** (frekuensi),
  amplitudo tetap konstan.
- **PSK**: amplitudo dan frekuensi tetap konstan, namun terjadi **lompatan
  fase** (terlihat sebagai pembalikan gelombang) tepat di batas antar bit
  yang berbeda nilai.
            """
        )

# ---------------------------------------------------------------------------
# Tab Spektrum Frekuensi
# ---------------------------------------------------------------------------
with tab_spectrum:
    st.header("📊 Spektrum Frekuensi (FFT)")
    st.markdown(
        """
Spektrum frekuensi diperoleh menggunakan **Fast Fourier Transform (FFT)**
untuk menunjukkan distribusi energi sinyal termodulasi terhadap frekuensi,
sehingga perbedaan **bandwidth** antara ASK, FSK, PSK, dan QAM dapat
diamati secara visual.
        """
    )

    freq_ask, mag_ask = compute_spectrum(ask_signal, sample_rate)
    freq_fsk, mag_fsk = compute_spectrum(fsk_signal, sample_rate)
    freq_psk, mag_psk = compute_spectrum(psk_signal, sample_rate)
    freq_qam, mag_qam = compute_spectrum(qam_signal, sample_rate)

    max_freq_ref = max(fc, f1, bit_rate)
    freq_span = st.slider(
        "Rentang frekuensi yang ditampilkan (Hz dari 0)",
        min_value=int(max_freq_ref * 0.5),
        max_value=int(sample_rate / 2),
        value=min(int(max_freq_ref * 3), int(sample_rate / 2)),
        step=10,
    )

    fig, axes = plt.subplots(4, 1, figsize=(10, 9), sharex=True)

    axes[0].plot(freq_ask, mag_ask, color="darkorange")
    axes[0].set_title("Spektrum Sinyal ASK")
    axes[0].grid(alpha=0.3)

    axes[1].plot(freq_fsk, mag_fsk, color="purple")
    axes[1].set_title("Spektrum Sinyal FSK")
    axes[1].grid(alpha=0.3)

    axes[2].plot(freq_psk, mag_psk, color="seagreen")
    axes[2].set_title("Spektrum Sinyal PSK")
    axes[2].grid(alpha=0.3)

    axes[3].plot(freq_qam, mag_qam, color="royalblue")
    axes[3].set_title(f"Spektrum Sinyal {M}-QAM")
    axes[3].set_xlabel("Frekuensi (Hz)")
    axes[3].grid(alpha=0.3)

    for ax in axes:
        ax.set_xlim(0, freq_span)
        ax.set_ylabel("Magnitudo")

    fig.tight_layout()
    st.pyplot(fig)

    with st.expander("ℹ️ Penjelasan Bandwidth"):
        st.markdown(
            """
Secara umum, **bandwidth** sinyal digital berbanding lurus dengan bit
rate dan berbanding terbalik dengan jumlah bit yang dikirim per simbol:
            """
        )
        st.latex(r"BW \approx \frac{k \cdot R_b}{\log_2 M_{simbol}}")
        st.markdown(
            """
di mana `Rb` adalah bit rate, `M_simbol` adalah jumlah level per simbol,
dan `k` adalah faktor yang bergantung pada bentuk pulsa (untuk pulsa
persegi sederhana pada simulasi ini, `k ≈ 2`).

- **ASK & PSK** (biner, 1 bit/simbol) memiliki bandwidth yang relatif
  mirip dan lebih sempit dibanding FSK.
- **FSK** cenderung memiliki bandwidth **paling lebar** karena energinya
  terpusat pada dua frekuensi berbeda (f0 dan f1) yang saling berjauhan.
- **QAM** dapat mengirim lebih banyak bit per simbol pada bandwidth yang
  hampir sama dengan PSK biner, sehingga jauh lebih **efisien** dalam
  memanfaatkan bandwidth kanal — inilah alasan QAM banyak dipakai pada
  sistem modern seperti 4G/5G dan Wi-Fi.
            """
        )

# ---------------------------------------------------------------------------
# Tab Noise & BER
# ---------------------------------------------------------------------------
with tab_noise:
    st.header("📶 Simulasi Noise (AWGN) & Bit Error Rate (BER)")

    with st.expander("ℹ️ Penjelasan AWGN, SNR, dan BER", expanded=False):
        st.markdown("**Rumus AWGN (Additive White Gaussian Noise):**")
        st.latex(r"r(t) = s(t) + n(t), \quad n(t) \sim \mathcal{N}(0, \sigma_n^2)")
        st.latex(
            r"\text{SNR}_{dB} = 10 \log_{10}\!\left(\frac{P_{signal}}{P_{noise}}\right)"
        )
        st.markdown("**Rumus Bit Error Rate (BER):**")
        st.latex(r"BER = \frac{\text{jumlah bit salah}}{\text{jumlah bit total}}")
        st.markdown(
            """
**Cara kerja:** AWGN mensimulasikan gangguan acak pada kanal transmisi
(misalnya interferensi termal). Semakin rendah nilai SNR (dB), semakin
besar noise yang ditambahkan relatif terhadap sinyal, sehingga semakin
besar pula peluang penerima salah menebak nilai bit (BER meningkat).
BER dihitung dengan membandingkan bit yang dikirim dengan bit hasil
demodulasi sinyal yang telah terkena noise.

Secara umum, ketahanan terhadap noise (dari yang **paling tahan** ke
**paling rentan**, pada SNR yang sama): **PSK/QAM ≈ FSK > ASK** — karena
ASK membawa informasi pada amplitudo yang paling mudah terganggu noise
aditif.
            """
        )

    snr_db = st.slider("SNR — Signal-to-Noise Ratio (dB)", -30, 10, -18, step=1)
    st.caption(
        "Karena sinyal di-oversample cukup tinggi (banyak sampel per bit), "
        "penerima punya efek *processing gain* yang besar — BER baru mulai "
        "terlihat pada SNR yang sangat rendah (negatif). Coba geser slider "
        "ke arah kanan (SNR lebih tinggi) untuk melihat BER menuju nol."
    )

    st.subheader("Visualisasi Sinyal Sebelum vs Sesudah Noise")
    mod_choice = st.selectbox(
        "Pilih jenis modulasi yang divisualisasikan", ["ASK", "FSK", "PSK", "QAM"]
    )

    signal_map = {
        "ASK": (t_ask, ask_signal),
        "FSK": (t_fsk, fsk_signal),
        "PSK": (t_psk, psk_signal),
        "QAM": (t_qam, qam_signal),
    }
    t_sel, signal_sel = signal_map[mod_choice]
    noisy_sel = add_awgn_noise(signal_sel, snr_db, seed=42)

    fig, axes = plt.subplots(2, 1, figsize=(10, 5.5), sharex=True, sharey=True)
    axes[0].plot(t_sel, signal_sel, color="red", linewidth=1.3)
    axes[0].set_title(f"Sinyal {mod_choice} Sebelum Noise")
    axes[0].set_ylabel("Amplitudo (V)")
    axes[0].grid(alpha=0.3)

    axes[1].plot(t_sel, noisy_sel, color="dimgray", linewidth=1.0)
    axes[1].set_title(f"Sinyal {mod_choice} Sesudah Noise (SNR = {snr_db} dB)")
    axes[1].set_ylabel("Amplitudo (V)")
    axes[1].set_xlabel("Waktu (detik)")
    axes[1].grid(alpha=0.3)

    fig.tight_layout()
    st.pyplot(fig)

    st.subheader("Perbandingan BER Antar Jenis Modulasi")
    st.markdown(
        "Untuk hasil BER yang lebih stabil secara statistik, perhitungan BER "
        "di bawah menggunakan bit stream terpisah dengan jumlah bit yang lebih besar."
    )

    col1, col2 = st.columns(2)
    with col1:
        n_bits_ber = st.slider(
            "Jumlah bit untuk simulasi BER", 100, 5000, 2000, step=4
        )
    with col2:
        seed_ber = st.number_input(
            "Seed simulasi BER", min_value=0, max_value=9999, value=123
        )

    bits_ber = generate_bits(n_bits_ber, seed=seed_ber)

    _, ask_ber_signal = generate_ask(bits_ber, A0, A1, fc, sample_rate, bit_rate)
    _, fsk_ber_signal = generate_fsk(bits_ber, f0, f1, Ac, sample_rate, bit_rate)
    _, psk_ber_signal = generate_psk(
        bits_ber, phase0, phase1, Ac, fc, sample_rate, bit_rate
    )
    _, qam_ber_signal, _, _, bits_ber_qam = generate_qam(
        bits_ber, M, Ac, fc, sample_rate, bit_rate
    )

    noisy_ask_ber = add_awgn_noise(ask_ber_signal, snr_db, seed=seed_ber)
    noisy_fsk_ber = add_awgn_noise(fsk_ber_signal, snr_db, seed=seed_ber + 1)
    noisy_psk_ber = add_awgn_noise(psk_ber_signal, snr_db, seed=seed_ber + 2)
    noisy_qam_ber = add_awgn_noise(qam_ber_signal, snr_db, seed=seed_ber + 3)

    rx_ask = demod_ask(noisy_ask_ber, A0, A1, sample_rate, bit_rate)
    rx_fsk = demod_fsk(noisy_fsk_ber, f0, f1, sample_rate, bit_rate)
    rx_psk = demod_psk(noisy_psk_ber, phase0, phase1, fc, sample_rate, bit_rate)
    rx_qam = demod_qam(noisy_qam_ber, M, Ac, fc, sample_rate, bit_rate)

    ber_values = {
        "ASK": compute_ber(bits_ber, rx_ask),
        "FSK": compute_ber(bits_ber, rx_fsk),
        "PSK": compute_ber(bits_ber, rx_psk),
        f"{M}-QAM": compute_ber(bits_ber_qam, rx_qam),
    }

    col_chart, col_table = st.columns([2, 1])
    with col_chart:
        fig, ax = plt.subplots(figsize=(6, 4))
        colors = ["darkorange", "purple", "seagreen", "royalblue"]
        ax.bar(ber_values.keys(), ber_values.values(), color=colors)
        ax.set_ylabel("Bit Error Rate (BER)")
        ax.set_title(f"BER pada SNR = {snr_db} dB ({n_bits_ber} bit)")
        ax.set_ylim(bottom=0)
        ax.grid(alpha=0.3, axis="y")
        fig.tight_layout()
        st.pyplot(fig)
    with col_table:
        st.table(
            {
                "Modulasi": list(ber_values.keys()),
                "BER": [f"{v:.4f}" for v in ber_values.values()],
            }
        )

st.divider()
st.caption(
    "Dibuat untuk keperluan tugas mata kuliah Jaringan Telekomunikasi — "
    "Simulasi Modulasi Digital (ASK, FSK, PSK, QAM)."
)
