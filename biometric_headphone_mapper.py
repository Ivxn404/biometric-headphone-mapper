# biometric_headphone_mapper.py
# Day 44: Biometric Headphone Sound Mapper

import numpy as np
import matplotlib.pyplot as plt
import sounddevice as sd
import threading
import time

# --- Simulate Biometric Data (Heart Rate) ---
def generate_heart_rate(duration=10, fs=50):
    t = np.linspace(0, duration, int(fs*duration))
    # Simulate heart rate: base + random walk + periodic spikes
    base = 70 + 10*np.sin(0.2*np.pi*t)
    noise = np.cumsum(np.random.randn(len(t)))*0.1
    spikes = 10*np.sin(2*np.pi*1.2*t) * (np.random.rand(len(t)) > 0.95)
    hr = base + noise + spikes
    return t, np.clip(hr, 60, 120)

# --- Audio Callback ---
def audio_callback(outdata, frames, time_info, status):
    global audio_phase, audio_freq, audio_amp
    t = (np.arange(frames) + audio_phase) / audio_fs
    outdata[:, 0] = audio_amp * np.sin(2 * np.pi * audio_freq * t)
    audio_phase += frames

def play_audio_thread():
    global audio_phase, audio_freq, audio_amp, running
    with sd.OutputStream(channels=1, callback=audio_callback, samplerate=audio_fs):
        while running:
            time.sleep(0.1)

# --- Visualization ---
def run_visualization():
    global audio_freq, audio_amp, running
    t, hr = generate_heart_rate(duration=30, fs=20)
    plt.ion()
    fig, ax = plt.subplots(figsize=(8,4))
    bar = ax.bar([0], [audio_amp], color='red')
    ax.set_ylim(0, 1)
    ax.set_xlim(-0.5, 0.5)
    ax.set_xticks([])
    ax.set_yticks([])
    ax.set_title('Biometric Headphone Sound Mapper\n(Heart Rate Modulates Sound & Color)')
    for i in range(len(hr)):
        # Map heart rate to audio frequency and amplitude
        audio_freq = 220 + (hr[i]-60)*2  # 220Hz base, up to ~320Hz
        audio_amp = 0.2 + 0.8*((hr[i]-60)/60)  # 0.2 to 1.0
        # Map heart rate to color
        color = (1.0, 0.2 + 0.8*((hr[i]-60)/60), 0.2)
        bar[0].set_height(audio_amp)
        bar[0].set_color(color)
        fig.canvas.draw()
        fig.canvas.flush_events()
        time.sleep(0.05)
    plt.ioff()
    plt.show()
    global running
    running = False

# --- Main ---
audio_fs = 44100
audio_phase = 0
audio_freq = 220
audio_amp = 0.5
running = True

if __name__ == "__main__":
    try:
        import sounddevice, matplotlib, numpy
    except ImportError:
        print("Please install sounddevice, matplotlib, numpy: pip install sounddevice matplotlib numpy")
        exit(1)
    audio_thread = threading.Thread(target=play_audio_thread)
    audio_thread.start()
    run_visualization()
    audio_thread.join()
