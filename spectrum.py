import sounddevice as sd
import numpy as np
import matplotlib.pyplot as plt
from scipy.signal import butter, lfilter

# =================== CONFIG ===================
SAMPLE_RATE = 48000
BLOCK_SIZE = 4096
UPDATE_EVERY = 2  # aggiorna spettro ogni N callback

MARK_FREQ = 1200
SPACE_FREQ = 1800
BW = 100  # larghezza banda in Hz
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

    def audio_callback(indata, frames, time, status):
        nonlocal update_counter
        if status:
            print("Status:", status)

        # Gestione mono
        samples = indata[:, 0] if indata.ndim > 1 else indata
        samples = samples * np.hanning(len(samples))

        # Filtri passa-banda BIIS
        mark_filtered = bandpass_filter(samples, MARK_FREQ-BW, MARK_FREQ+BW, SAMPLE_RATE)
        space_filtered = bandpass_filter(samples, SPACE_FREQ-BW, SPACE_FREQ+BW, SAMPLE_RATE)

        # FFT per spettro completo
        fft = np.abs(np.fft.rfft(samples))
        freqs = np.fft.rfftfreq(len(samples), 1 / SAMPLE_RATE)

        # Ampiezza filtrata per debug
        mark_amp = np.max(np.abs(mark_filtered))
        space_amp = np.max(np.abs(space_filtered))

        # Aggiorna grafico ogni UPDATE_EVERY callback
        update_counter += 1
        if update_counter % UPDATE_EVERY == 0:
            line.set_data(freqs, fft)
            ax.set_title(f"Mark: {mark_amp:.2f} | Space: {space_amp:.2f}")
            fig.canvas.draw()
            fig.canvas.flush_events()

        # Diagnostica callback
        print(f"Callback frames: {frames}")

    # ===== STREAM AUDIO =====
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        channels=1,         # mono
        dtype='float32',
        callback=audio_callback
    ):
        print("\nSpettro attivo — trasmetti BIIS sulla radio\n")
        plt.show(block=True)

if __name__ == "__main__":
    main()
