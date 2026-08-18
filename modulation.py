"""
modulation.py

Modul berisi fungsi-fungsi untuk membangkitkan bit stream, sinyal carrier,
dan empat jenis sinyal modulasi digital: Amplitude Shift Keying (ASK),
Frequency Shift Keying (FSK), Phase Shift Keying (PSK), dan Quadrature
Amplitude Modulation (QAM). Modul ini juga menyediakan fungsi pendukung
untuk simulasi kanal AWGN, demodulasi sederhana, perhitungan Bit Error
Rate (BER), dan analisis spektrum frekuensi (FFT).

Semua fungsi bekerja pada domain waktu diskrit (array numpy) dan
mengembalikan array numpy.
"""

import numpy as np

# ---------------------------------------------------------------------------
# Bit stream & waktu
# ---------------------------------------------------------------------------


def generate_bits(n_bits: int, seed: int | None = None) -> np.ndarray:
    """
    Membangkitkan bit stream acak berisi 0 dan 1.

    Parameters
    ----------
    n_bits : int
        Jumlah bit yang dibangkitkan.
    seed : int | None, optional
        Seed generator angka acak agar hasil dapat direproduksi.
        Jika None, hasil akan berbeda setiap kali dipanggil.

    Returns
    -------
    np.ndarray
        Array bit (dtype int) berisi 0 dan 1 dengan panjang `n_bits`.
    """
    rng = np.random.default_rng(seed)
    return rng.integers(0, 2, size=n_bits)


def parse_bit_string(text: str) -> np.ndarray:
    """
    Mengonversi input bit stream manual (string) menjadi array bit.

    Karakter selain '0' dan '1' (spasi, koma, dsb.) akan diabaikan,
    sehingga format seperti "1 0 1 1 0 0 1 0" maupun "10110010" sama-sama
    valid.

    Parameters
    ----------
    text : str
        String input bit stream dari pengguna.

    Returns
    -------
    np.ndarray
        Array bit (dtype int) berisi 0 dan 1.

    Raises
    ------
    ValueError
        Jika tidak ditemukan karakter '0' atau '1' pada input.
    """
    cleaned = [c for c in text if c in "01"]
    if not cleaned:
        raise ValueError(
            "Input bit stream tidak valid: tidak ditemukan karakter '0' atau '1'."
        )
    return np.array([int(c) for c in cleaned], dtype=int)


def generate_time_array(n_samples: int, sample_rate: float) -> np.ndarray:
    """
    Membangkitkan array waktu diskrit untuk simulasi.

    Parameters
    ----------
    n_samples : int
        Jumlah sampel yang dibangkitkan.
    sample_rate : float
        Jumlah sampel per detik (Hz).

    Returns
    -------
    np.ndarray
        Array waktu dari 0 hingga `n_samples / sample_rate` (tidak termasuk
        titik akhir) dengan interval 1/sample_rate.
    """
    return np.arange(n_samples) / sample_rate


def generate_carrier(Ac: float, fc: float, t: np.ndarray) -> np.ndarray:
    """
    Membangkitkan sinyal pembawa (carrier signal) berbentuk sinusoidal.

    Rumus:
        c(t) = Ac * cos(2 * pi * fc * t)

    Parameters
    ----------
    Ac : float
        Amplitudo sinyal carrier (volt).
    fc : float
        Frekuensi sinyal carrier (Hz).
    t : np.ndarray
        Array waktu (detik).

    Returns
    -------
    np.ndarray
        Sinyal carrier c(t).
    """
    return Ac * np.cos(2 * np.pi * fc * t)


# ---------------------------------------------------------------------------
# ASK — Amplitude Shift Keying
# ---------------------------------------------------------------------------


def generate_ask(
    bits: np.ndarray,
    A0: float,
    A1: float,
    fc: float,
    sample_rate: float,
    bit_rate: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Membangkitkan sinyal termodulasi Amplitude Shift Keying (ASK).

    Amplitudo sinyal carrier diubah sesuai nilai bit: A0 untuk bit 0 dan
    A1 untuk bit 1. Jika A0 = 0, skema ini disebut On-Off Keying (OOK).

    Rumus:
        s_ASK(t) = A(bit) * cos(2 * pi * fc * t),
        A(bit) = A0 jika bit = 0, A1 jika bit = 1

    Parameters
    ----------
    bits : np.ndarray
        Array bit (0/1) yang akan dimodulasi.
    A0 : float
        Amplitudo carrier untuk bit 0 (volt).
    A1 : float
        Amplitudo carrier untuk bit 1 (volt).
    fc : float
        Frekuensi carrier (Hz).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bit per second / bps).

    Returns
    -------
    tuple[np.ndarray, np.ndarray]
        (t, s_ASK) — array waktu dan sinyal hasil modulasi ASK.
    """
    samples_per_bit = int(sample_rate / bit_rate)
    n_samples = len(bits) * samples_per_bit
    t = generate_time_array(n_samples, sample_rate)

    amplitude = np.repeat(np.where(bits == 1, A1, A0), samples_per_bit)
    signal = amplitude * np.cos(2 * np.pi * fc * t)
    return t, signal


def demod_ask(
    received: np.ndarray, A0: float, A1: float, sample_rate: float, bit_rate: float
) -> np.ndarray:
    """
    Mendemodulasi sinyal ASK menggunakan deteksi energi (amplitudo RMS)
    per periode bit, lalu membandingkannya dengan ambang batas (threshold).

    Rumus estimasi amplitudo per bit:
        A_est = sqrt(2 * mean(s(t)^2)), untuk t pada satu periode bit
        threshold = (A0 + A1) / 2

    Parameters
    ----------
    received : np.ndarray
        Sinyal ASK yang diterima (boleh mengandung noise).
    A0 : float
        Amplitudo carrier acuan untuk bit 0 (volt).
    A1 : float
        Amplitudo carrier acuan untuk bit 1 (volt).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    np.ndarray
        Estimasi bit hasil demodulasi.
    """
    samples_per_bit = int(sample_rate / bit_rate)
    n_bits = len(received) // samples_per_bit
    threshold = (A0 + A1) / 2.0

    bits_hat = np.zeros(n_bits, dtype=int)
    for i in range(n_bits):
        segment = received[i * samples_per_bit : (i + 1) * samples_per_bit]
        amplitude_est = np.sqrt(2 * np.mean(segment**2))
        bits_hat[i] = 1 if amplitude_est > threshold else 0
    return bits_hat


# ---------------------------------------------------------------------------
# FSK — Frequency Shift Keying
# ---------------------------------------------------------------------------


def generate_fsk(
    bits: np.ndarray,
    f0: float,
    f1: float,
    Ac: float,
    sample_rate: float,
    bit_rate: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Membangkitkan sinyal termodulasi Frequency Shift Keying (FSK).

    Frekuensi sinyal carrier diubah sesuai nilai bit: f0 untuk bit 0 dan
    f1 untuk bit 1, sedangkan amplitudo tetap konstan.

    Rumus:
        s_FSK(t) = Ac * cos(2 * pi * f(bit) * t),
        f(bit) = f0 jika bit = 0, f1 jika bit = 1

    Parameters
    ----------
    bits : np.ndarray
        Array bit (0/1) yang akan dimodulasi.
    f0 : float
        Frekuensi carrier untuk bit 0 (Hz).
    f1 : float
        Frekuensi carrier untuk bit 1 (Hz).
    Ac : float
        Amplitudo carrier (volt).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    tuple[np.ndarray, np.ndarray]
        (t, s_FSK) — array waktu dan sinyal hasil modulasi FSK.
    """
    samples_per_bit = int(sample_rate / bit_rate)
    n_samples = len(bits) * samples_per_bit
    t = generate_time_array(n_samples, sample_rate)

    freq = np.repeat(np.where(bits == 1, f1, f0), samples_per_bit)
    signal = Ac * np.cos(2 * np.pi * freq * t)
    return t, signal


def demod_fsk(
    received: np.ndarray, f0: float, f1: float, sample_rate: float, bit_rate: float
) -> np.ndarray:
    """
    Mendemodulasi sinyal FSK menggunakan deteksi energi non-koheren:
    korelasi sinyal dengan referensi f0 dan f1 pada masing-masing periode
    bit, bit ditentukan oleh frekuensi dengan energi korelasi terbesar.

    Rumus energi korelasi pada frekuensi f, untuk segmen sinyal s(t):
        E(f) = (sum(s(t) * cos(2*pi*f*t)))^2 + (sum(s(t) * sin(2*pi*f*t)))^2

    Parameters
    ----------
    received : np.ndarray
        Sinyal FSK yang diterima (boleh mengandung noise).
    f0 : float
        Frekuensi acuan untuk bit 0 (Hz).
    f1 : float
        Frekuensi acuan untuk bit 1 (Hz).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    np.ndarray
        Estimasi bit hasil demodulasi.
    """
    samples_per_bit = int(sample_rate / bit_rate)
    n_bits = len(received) // samples_per_bit
    t = generate_time_array(len(received), sample_rate)

    bits_hat = np.zeros(n_bits, dtype=int)
    for i in range(n_bits):
        sl = slice(i * samples_per_bit, (i + 1) * samples_per_bit)
        segment, t_seg = received[sl], t[sl]

        e0 = np.sum(segment * np.cos(2 * np.pi * f0 * t_seg)) ** 2 + np.sum(
            segment * np.sin(2 * np.pi * f0 * t_seg)
        ) ** 2
        e1 = np.sum(segment * np.cos(2 * np.pi * f1 * t_seg)) ** 2 + np.sum(
            segment * np.sin(2 * np.pi * f1 * t_seg)
        ) ** 2
        bits_hat[i] = 1 if e1 > e0 else 0
    return bits_hat


# ---------------------------------------------------------------------------
# PSK — Phase Shift Keying
# ---------------------------------------------------------------------------


def generate_psk(
    bits: np.ndarray,
    phase0_deg: float,
    phase1_deg: float,
    Ac: float,
    fc: float,
    sample_rate: float,
    bit_rate: float,
) -> tuple[np.ndarray, np.ndarray]:
    """
    Membangkitkan sinyal termodulasi Phase Shift Keying (PSK).

    Fase sinyal carrier diubah sesuai nilai bit: phase0 untuk bit 0 dan
    phase1 untuk bit 1, sedangkan amplitudo dan frekuensi tetap konstan.
    Dengan phase0 = 0 derajat dan phase1 = 180 derajat, skema ini menjadi
    Binary PSK (BPSK).

    Rumus:
        s_PSK(t) = Ac * cos(2 * pi * fc * t + phi(bit)),
        phi(bit) = phase0 jika bit = 0, phase1 jika bit = 1

    Parameters
    ----------
    bits : np.ndarray
        Array bit (0/1) yang akan dimodulasi.
    phase0_deg : float
        Sudut fase untuk bit 0 (derajat).
    phase1_deg : float
        Sudut fase untuk bit 1 (derajat).
    Ac : float
        Amplitudo carrier (volt).
    fc : float
        Frekuensi carrier (Hz).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    tuple[np.ndarray, np.ndarray]
        (t, s_PSK) — array waktu dan sinyal hasil modulasi PSK.
    """
    samples_per_bit = int(sample_rate / bit_rate)
    n_samples = len(bits) * samples_per_bit
    t = generate_time_array(n_samples, sample_rate)

    phase = np.repeat(
        np.where(bits == 1, np.deg2rad(phase1_deg), np.deg2rad(phase0_deg)),
        samples_per_bit,
    )
    signal = Ac * np.cos(2 * np.pi * fc * t + phase)
    return t, signal


def demod_psk(
    received: np.ndarray,
    phase0_deg: float,
    phase1_deg: float,
    fc: float,
    sample_rate: float,
    bit_rate: float,
) -> np.ndarray:
    """
    Mendemodulasi sinyal PSK menggunakan deteksi koheren: korelasi sinyal
    dengan dua sinyal referensi ber-fase phase0 dan phase1, bit ditentukan
    oleh referensi dengan korelasi terbesar.

    Rumus korelasi pada segmen bit ke-i:
        corr(phi) = sum(s(t) * cos(2*pi*fc*t + phi))

    Parameters
    ----------
    received : np.ndarray
        Sinyal PSK yang diterima (boleh mengandung noise).
    phase0_deg : float
        Sudut fase acuan untuk bit 0 (derajat).
    phase1_deg : float
        Sudut fase acuan untuk bit 1 (derajat).
    fc : float
        Frekuensi carrier (Hz).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    np.ndarray
        Estimasi bit hasil demodulasi.
    """
    samples_per_bit = int(sample_rate / bit_rate)
    n_bits = len(received) // samples_per_bit
    t = generate_time_array(len(received), sample_rate)

    ref0 = np.cos(2 * np.pi * fc * t + np.deg2rad(phase0_deg))
    ref1 = np.cos(2 * np.pi * fc * t + np.deg2rad(phase1_deg))

    bits_hat = np.zeros(n_bits, dtype=int)
    for i in range(n_bits):
        sl = slice(i * samples_per_bit, (i + 1) * samples_per_bit)
        corr0 = np.sum(received[sl] * ref0[sl])
        corr1 = np.sum(received[sl] * ref1[sl])
        bits_hat[i] = 1 if corr1 > corr0 else 0
    return bits_hat


# ---------------------------------------------------------------------------
# QAM — Quadrature Amplitude Modulation
# ---------------------------------------------------------------------------


def _pam_levels(n_axis_bits: int) -> np.ndarray:
    """Level amplitudo PAM simetris untuk satu sumbu (I atau Q) M-QAM."""
    L = 2**n_axis_bits
    return np.arange(-(L - 1), L, 2)


def _gray_to_binary(gray: int) -> int:
    """Konversi nilai gray code menjadi nilai biner natural (indeks level)."""
    mask = gray
    while mask:
        mask >>= 1
        gray ^= mask
    return gray


def _binary_to_gray(n: int) -> int:
    """Konversi indeks level (biner natural) menjadi gray code."""
    return n ^ (n >> 1)


def _bits_to_int(bits: np.ndarray) -> int:
    """Konversi array bit (MSB di depan) menjadi bilangan bulat."""
    value = 0
    for b in bits:
        value = (value << 1) | int(b)
    return value


def get_qam_reference_constellation(M: int) -> tuple[np.ndarray, np.ndarray]:
    """
    Menghasilkan seluruh titik constellation ideal (ternormalisasi) untuk
    M-QAM persegi, digunakan sebagai referensi visual pada constellation
    diagram.

    Parameters
    ----------
    M : int
        Ukuran modulasi QAM (4 atau 16).

    Returns
    -------
    tuple[np.ndarray, np.ndarray]
        (I_all, Q_all) — koordinat I dan Q seluruh titik constellation,
        ternormalisasi pada rentang [-1, 1].
    """
    bits_per_symbol = int(np.log2(M))
    axis_bits = bits_per_symbol // 2
    levels = _pam_levels(axis_bits)
    max_level = levels.max()
    I_all, Q_all = np.meshgrid(levels / max_level, levels / max_level)
    return I_all.flatten(), Q_all.flatten()


def _bits_to_qam_symbols(bits: np.ndarray, M: int) -> tuple[np.ndarray, np.ndarray]:
    """Memetakan array bit menjadi simbol I/Q ternormalisasi (Gray-coded)."""
    bits_per_symbol = int(np.log2(M))
    axis_bits = bits_per_symbol // 2
    levels = _pam_levels(axis_bits)
    max_level = levels.max()

    n_symbols = len(bits) // bits_per_symbol
    I_syms = np.zeros(n_symbols)
    Q_syms = np.zeros(n_symbols)
    for i in range(n_symbols):
        group = bits[i * bits_per_symbol : (i + 1) * bits_per_symbol]
        i_val = _bits_to_int(group[:axis_bits])
        q_val = _bits_to_int(group[axis_bits:])
        I_syms[i] = levels[_gray_to_binary(i_val)] / max_level
        Q_syms[i] = levels[_gray_to_binary(q_val)] / max_level
    return I_syms, Q_syms


def _qam_symbol_to_bits(I_est: float, Q_est: float, M: int) -> np.ndarray:
    """Memetakan estimasi simbol I/Q ternormalisasi kembali menjadi bit."""
    bits_per_symbol = int(np.log2(M))
    axis_bits = bits_per_symbol // 2
    levels = _pam_levels(axis_bits)
    max_level = levels.max()

    i_idx = int(np.argmin(np.abs(levels - I_est * max_level)))
    q_idx = int(np.argmin(np.abs(levels - Q_est * max_level)))
    i_gray = _binary_to_gray(i_idx)
    q_gray = _binary_to_gray(q_idx)

    i_bits = [int(c) for c in format(i_gray, f"0{axis_bits}b")]
    q_bits = [int(c) for c in format(q_gray, f"0{axis_bits}b")]
    return np.array(i_bits + q_bits)


def generate_qam(
    bits: np.ndarray,
    M: int,
    Ac: float,
    fc: float,
    sample_rate: float,
    bit_rate: float,
) -> tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]:
    """
    Membangkitkan sinyal termodulasi Quadrature Amplitude Modulation (QAM).

    Bit dikelompokkan menjadi simbol (2 bit/simbol untuk 4-QAM, 4 bit/simbol
    untuk 16-QAM), setiap simbol dipetakan menjadi pasangan amplitudo
    In-Phase (I) dan Quadrature (Q) menggunakan Gray coding, lalu
    dikombinasikan menjadi satu sinyal termodulasi.

    Rumus:
        s_QAM(t) = Ac * [ I(t) * cos(2*pi*fc*t) - Q(t) * sin(2*pi*fc*t) ]

    Jika jumlah bit tidak habis dibagi jumlah bit per simbol, bit akan
    ditambahkan (padding) dengan nilai 0 di akhir.

    Parameters
    ----------
    bits : np.ndarray
        Array bit (0/1) yang akan dimodulasi.
    M : int
        Ukuran modulasi QAM (4 atau 16).
    Ac : float
        Amplitudo maksimum carrier (volt).
    fc : float
        Frekuensi carrier (Hz).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    tuple[np.ndarray, np.ndarray, np.ndarray, np.ndarray, np.ndarray]
        (t, s_QAM, I_syms, Q_syms, bits_used) — array waktu, sinyal hasil
        modulasi QAM, simbol I dan Q ternormalisasi per simbol (untuk
        constellation diagram), dan bit yang benar-benar digunakan
        (setelah padding bila ada).
    """
    bits_per_symbol = int(np.log2(M))
    pad_len = (-len(bits)) % bits_per_symbol
    if pad_len:
        bits = np.concatenate([bits, np.zeros(pad_len, dtype=int)])

    I_syms, Q_syms = _bits_to_qam_symbols(bits, M)

    symbol_rate = bit_rate / bits_per_symbol
    samples_per_symbol = int(sample_rate / symbol_rate)
    n_samples = len(I_syms) * samples_per_symbol
    t = generate_time_array(n_samples, sample_rate)

    I_wave = np.repeat(I_syms, samples_per_symbol)
    Q_wave = np.repeat(Q_syms, samples_per_symbol)
    signal = Ac * (I_wave * np.cos(2 * np.pi * fc * t) - Q_wave * np.sin(2 * np.pi * fc * t))
    return t, signal, I_syms, Q_syms, bits


def demod_qam(
    received: np.ndarray,
    M: int,
    Ac: float,
    fc: float,
    sample_rate: float,
    bit_rate: float,
) -> np.ndarray:
    """
    Mendemodulasi sinyal QAM menggunakan deteksi koheren: korelasi sinyal
    dengan referensi cos dan sin pada tiap periode simbol untuk mengestimasi
    I dan Q, lalu dipetakan ke titik constellation terdekat.

    Rumus estimasi per simbol:
        I_est = (2 / Ac) * mean(s(t) * cos(2*pi*fc*t))
        Q_est = -(2 / Ac) * mean(s(t) * sin(2*pi*fc*t))

    Parameters
    ----------
    received : np.ndarray
        Sinyal QAM yang diterima (boleh mengandung noise).
    M : int
        Ukuran modulasi QAM (4 atau 16).
    Ac : float
        Amplitudo maksimum carrier acuan (volt).
    fc : float
        Frekuensi carrier (Hz).
    sample_rate : float
        Sample rate sinyal (Hz).
    bit_rate : float
        Kecepatan bit (bps).

    Returns
    -------
    np.ndarray
        Estimasi bit hasil demodulasi.
    """
    bits_per_symbol = int(np.log2(M))
    symbol_rate = bit_rate / bits_per_symbol
    samples_per_symbol = int(sample_rate / symbol_rate)
    n_symbols = len(received) // samples_per_symbol
    t = generate_time_array(len(received), sample_rate)

    cos_ref = np.cos(2 * np.pi * fc * t)
    sin_ref = np.sin(2 * np.pi * fc * t)

    bits_hat = []
    for i in range(n_symbols):
        sl = slice(i * samples_per_symbol, (i + 1) * samples_per_symbol)
        I_est = (2.0 / Ac) * np.mean(received[sl] * cos_ref[sl])
        Q_est = -(2.0 / Ac) * np.mean(received[sl] * sin_ref[sl])
        bits_hat.extend(_qam_symbol_to_bits(I_est, Q_est, M))
    return np.array(bits_hat)


# ---------------------------------------------------------------------------
# Kanal AWGN, BER, dan spektrum frekuensi
# ---------------------------------------------------------------------------


def add_awgn_noise(
    signal: np.ndarray, snr_db: float, seed: int | None = None
) -> np.ndarray:
    """
    Menambahkan Additive White Gaussian Noise (AWGN) pada sinyal sesuai
    target Signal-to-Noise Ratio (SNR) yang ditentukan.

    Rumus:
        P_signal   = mean(s(t)^2)
        SNR_linear = 10^(SNR_dB / 10)
        P_noise    = P_signal / SNR_linear
        n(t)       ~ N(0, P_noise)
        r(t)       = s(t) + n(t)

    Parameters
    ----------
    signal : np.ndarray
        Sinyal domain waktu sebelum noise.
    snr_db : float
        Target Signal-to-Noise Ratio dalam desibel (dB).
    seed : int | None, optional
        Seed generator angka acak agar hasil dapat direproduksi.

    Returns
    -------
    np.ndarray
        Sinyal setelah ditambahkan noise, r(t) = s(t) + n(t).
    """
    rng = np.random.default_rng(seed)
    signal_power = np.mean(signal**2)
    snr_linear = 10 ** (snr_db / 10)
    noise_power = signal_power / snr_linear
    noise = rng.normal(0.0, np.sqrt(noise_power), size=signal.shape)
    return signal + noise


def compute_ber(bits_tx: np.ndarray, bits_rx: np.ndarray) -> float:
    """
    Menghitung Bit Error Rate (BER) antara bit yang dikirim dan bit hasil
    demodulasi.

    Rumus:
        BER = (jumlah bit salah) / (jumlah bit total)

    Parameters
    ----------
    bits_tx : np.ndarray
        Bit asli yang dikirim (transmitted).
    bits_rx : np.ndarray
        Bit hasil demodulasi (received).

    Returns
    -------
    float
        Nilai BER, dari 0.0 (tidak ada error) hingga 1.0 (semua bit salah).
        Jika panjang kedua array berbeda, perbandingan dilakukan hanya pada
        bit yang tumpang tindih (panjang minimum).
    """
    n = min(len(bits_tx), len(bits_rx))
    if n == 0:
        return 0.0
    errors = np.sum(bits_tx[:n] != bits_rx[:n])
    return float(errors) / n


def compute_spectrum(
    signal: np.ndarray, sample_rate: float
) -> tuple[np.ndarray, np.ndarray]:
    """
    Menghitung spektrum frekuensi (magnitude) dari sebuah sinyal
    menggunakan Fast Fourier Transform (FFT).

    Parameters
    ----------
    signal : np.ndarray
        Sinyal domain waktu.
    sample_rate : float
        Sample rate sinyal (Hz).

    Returns
    -------
    tuple[np.ndarray, np.ndarray]
        (freqs, magnitude) — hanya komponen frekuensi positif,
        magnitude dinormalisasi terhadap jumlah sampel.
    """
    n = len(signal)
    fft_vals = np.fft.fft(signal)
    freqs = np.fft.fftfreq(n, d=1.0 / sample_rate)

    positive_mask = freqs >= 0
    freqs = freqs[positive_mask]
    magnitude = np.abs(fft_vals[positive_mask]) / n

    return freqs, magnitude
