import sounddevice as sd

SAMPLE_RATE = 48000
BLOCK_SIZE = 1024

def audio_stream(callback):
    with sd.InputStream(
        samplerate=SAMPLE_RATE,
        blocksize=BLOCK_SIZE,
        channels=1,
        dtype='float32',
        callback=callback
    ):
        sd.sleep(10_000_000)
