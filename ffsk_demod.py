import sounddevice as sd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter

# =================== CONFIG ===================
SAMPLE_RATE = 48000
BLOCK_SIZE = 4096
UPDATE_EVERY = 2  # aggiorna spettro ogni N callback

MARK_FREQ = 1800.0
SPACE_FREQ = 1200.0
BW = 100  # larghezza banda in Hz
BITRATE = 1200
SAMPLES_PER_BIT = int(SAMPLE_RATE / BITRATE)
BIT_BUFFER_SIZE = 16
# ==============================================

# ======= FUNZIONI FILTRO =======
def butter_bandpass(lowcut, highcut, fs, order=4):
    nyq = 0.5 * fs
    low = lowcut / nyq
    high = highcut / nyq
    b, a = butter(order, [low, high], btype='band')
    return b, a

def bandpass_filter(data, lowcut, highcut, fs, order=4):
    b, a = butter_bandpass(lowcut, highcut, fs, order=order)
    y = lfilter(b, a, data)
    return y

# ======= FUNZIONI FFSK =======
def goertzel(samples, freq):
    k = int(0.5 + (len(samples) * freq) / SAMPLE_RATE)
    w = (2.0 * np.pi / len(samples)) * k
    cosine = np.cos(w)
    sine = np.sin(w)
    coeff = 2.0 * cosine

    q0 = q1 = q2 = 0.0
    for sample in samples:
        q0 = coeff * q1 - q2 + sample
        q2 = q1
        q1 = q0

    real = q1 - q2 * cosine
    imag = q2 * sine
    return real * real + imag * imag

def demodulate(block):
    bits = []
    for i in range(0, len(block) - SAMPLES_PER_BIT, SAMPLES_PER_BIT):
        chunk = block[i:i + SAMPLES_PER_BIT]
        mark = goertzel(chunk, MARK_FREQ)
        space = goertzel(chunk, SPACE_FREQ)
        bits.append(1 if mark > space else 0)
    return bits

# ======= FUNZIONI AUDIO =======
def list_audio_devices():
    print("\nDispositivi audio disponibili:\n")
    devices = sd.query_devices()
    for idx, dev in enumerate(devices):
        if dev['max_input_channels'] > 0:
            print(f"[{idx}] {dev['name']} (inputs: {dev['max_input_channels']})")
    print()

def choose_device():
    while True:
        try:
            return int(input("Seleziona ID dispositivo input: "))
        except ValueError:
            print("ID non valido.")

# ======= MAIN =======
def main():
    list_audio_devices()
    device_id = choose_device()
    sd.default.device = (device_id, None)

    plt.ion()
    fig, ax = plt.subplots()
    line, = ax.plot([], [])
    ax.set_xlim(0, 3000)
    ax.set_ylim(0, 50)
    ax.set_xlabel("Frequenza (Hz)")
    ax.set_ylabel("Ampiezza")
    ax.set_title("Spettro audio in tempo reale")

    update_counter = 0
    bit_buffer = []

    def audio_callback(indata, frames, time, status):
        nonlocal update_counter, bit_buffer
        if status:
            print("Status:", status)

        # Mono
        samples = indata[:, 0] if indata.ndim > 1 else indata
        samples = samples * np.hanning(len(samples))

        # Filtri passa-banda BIIS
        mark_filtered = bandpass_filter(samples, MARK_FREQ-BW, MARK_FREQ+BW, SAMPLE_RATE)
        space_filtered = bandpass_filter(samples, SPACE_FREQ-BW, SPACE_FREQ+BW, SAMPLE_RATE)

        # Ampiezze filtrate
        mark_amp = np.max(np.abs(mark_filtered))
        space_amp = np.max(np.abs(space_filtered))

        # Demodulazione bit FFSK
        bits = demodulate(samples)
        bit_buffer.extend(bits)

        if len(bit_buffer) >= BIT_BUFFER_SIZE:
            print("Bits:", bit_buffer[:BIT_BUFFER_SIZE])
            bit_buffer = bit_buffer[BIT_BUFFER_SIZE:]

        # FFT per spettro
        fft = np.abs(np.fft.rfft(samples))
        freqs = np.fft.rfftfreq(len(samples), 1 / SAMPLE_RATE)

        update_counter += 1
        if update_counter % UPDATE_EVERY == 0:
            line.set_data(freqs, fft)
            ax.set_title(f"Mark: {mark_amp:.2f} | Space: {space_amp:.2f}")
            fig.canvas.draw()
            fig.canvas.flush_events()

    # ===== STREAM AUDIO =====
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        channels=1,         # mono
        dtype='float32',
        callback=audio_callback
    ):
        print("\nSpettro e demodulazione BIIS attivi — trasmetti sulla radio\n")
        plt.show(block=True)

if __name__ == "__main__":
    main()
