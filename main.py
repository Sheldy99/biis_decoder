import sounddevice as sd
import numpy as np

from ffsk_demod import demodulate
from biis_parser import parse
from audio_input import audio_stream

def list_audio_devices():
    print("\nDispositivi audio disponibili:\n")
    devices = sd.query_devices()
    for idx, dev in enumerate(devices):
        if dev['max_input_channels'] > 0:
            print(f"[{idx}] {dev['name']} "
                  f"(inputs: {dev['max_input_channels']})")
    print()

def choose_device():
    while True:
        try:
            device_id = int(input("Seleziona ID dispositivo input: "))
            return device_id
        except ValueError:
            print("ID non valido.")

buffer = np.array([], dtype=np.float32)

def audio_callback(indata, frames, time, status):
    global buffer
    if status:
        print(status)
    buffer = np.concatenate((buffer, indata[:, 0]))
    if len(buffer) >= 48000:
        bits = demodulate(buffer)
        parse(bits)
        buffer = np.array([], dtype=np.float32)

if __name__ == "__main__":
    list_audio_devices()
    device_id = choose_device()
    print(f"\nUsando dispositivo input ID {device_id}\n")

    sd.default.device = (device_id, None)

    audio_stream(audio_callback)
