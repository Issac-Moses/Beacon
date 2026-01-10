import os
import base64
import json
import requests
import mss
import subprocess
import wave
import pyaudio
import vosk
import threading
import sys
import platform
from pystray import Icon, MenuItem, Menu
from PIL import Image, ImageDraw
import time


with open("gemini_key.txt", "r") as f:
    API_KEY = f.read().strip()

API_URL = f"https://generativelanguage.googleapis.com/v1beta/models/gemini-1.5-flash:generateContent?key={API_KEY}"

SAMPLE_RATE = 16000
CHANNELS = 1
FORMAT = pyaudio.paInt16
CHUNK = 512


TTS_RATE = 1          # Speed multiplier (Windows/Linux). macOS uses system default.
TTS_VOLUME = 100      # 0–100 (Windows/Linux)
TTS_GENDER = "Female" # "Male" or "Female" (Windows/Linux)

WHISPER_PATH = r"G:\Assistant\whisper.cpp\build\bin\Release\whisper-cli.exe"
MODEL_PATH = r"G:\Assistant\models\ggml-tiny.en-q5_1.bin"


VOSK_MODEL_PATH = r"models\vosk-model-small-en-us-0.15"


CONSTANT_TEXT = "Give in 3 lines."


history = []
MAX_MEMORY = 5   


def speak(text: str):
    system = platform.system()
    print("🔊 Speaking...")

    if system == "Windows":
      
        safe_text = text.replace("'", "''").replace("\r", " ").replace("\n", " ")

        
        ps_script = (
            "Add-Type -AssemblyName System.Speech;"
            "$speak = New-Object System.Speech.Synthesis.SpeechSynthesizer;"
            f"$speak.Volume = {TTS_VOLUME};"
            f"$speak.Rate = {TTS_RATE};"
            
            f"$v = ($speak.GetInstalledVoices() | Where-Object {{ $_.VoiceInfo.Gender -eq '{TTS_GENDER}' }} | Select-Object -First 1);"
            "if ($v) { $speak.SelectVoice($v.VoiceInfo.Name) };"
            f"$speak.Speak('{safe_text}');"
        )
        subprocess.run(
            ["powershell", "-NoProfile", "-Command", ps_script],
            check=False
        )

    elif system == "Darwin":  # macOS
        
        subprocess.run(["say", text], check=False)

    elif system == "Linux":
        
        gender_flag = "en+m1" if TTS_GENDER.lower() == "male" else "en+f1"
        subprocess.run(["espeak", "-v", gender_flag, "-s", str(int(150 * TTS_RATE)), text], check=False)

    else:
        print(f"(TTS not supported on {system})")
        print("Reply:", text)



def beep(freq=1000, duration_ms=200):
   
    system = platform.system()
    try:
        if system == "Windows":
            import winsound
            winsound.Beep(int(freq), int(duration_ms))
        else:
            
            sys.stdout.write("\a")
            sys.stdout.flush()
    except Exception:
        
        pass



def take_screenshot():
    with mss.mss() as sct:
        filename = sct.shot(output="screen.png")
    print("📸 Screenshot taken:", filename)
    return filename


def record_audio(output_file="command.wav", record_seconds=3):
    p = pyaudio.PyAudio()
    stream = p.open(format=FORMAT, channels=CHANNELS,
                    rate=SAMPLE_RATE, input=True,
                    frames_per_buffer=CHUNK)

    print("🎤 Recording... Speak your command!")
    frames = []
    for _ in range(0, int(SAMPLE_RATE / CHUNK * record_seconds)):
        data = stream.read(CHUNK, exception_on_overflow=False)
        frames.append(data)

    print("✅ Done recording.")
    stream.stop_stream()
    stream.close()
    p.terminate()

    wf = wave.open(output_file, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(p.get_sample_size(FORMAT))
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(b''.join(frames))
    wf.close()

    
    beep(1200, 180)

    return output_file



def transcribe_audio(audio_file):
    print("📝 Running Whisper.cpp...")
    subprocess.run(
        [WHISPER_PATH,
         "-m", MODEL_PATH,
         "-f", audio_file,
         "--output-txt",
         "--threads", str(os.cpu_count())],
        capture_output=True,
        text=True,
        check=False
    )
    txt_file = audio_file + ".txt"
    if os.path.exists(txt_file):
        with open(txt_file, "r", encoding="utf-8", errors="ignore") as f:
            transcription = f.read().strip()
            print("📖 You said:", transcription)
            return transcription
    else:
        print("⚠️ Whisper failed (no .txt produced).")
        return None



def ask_gemini(user_text, screenshot_path):
    with open(screenshot_path, "rb") as f:
        img_bytes = f.read()
    img_b64 = base64.b64encode(img_bytes).decode("utf-8")

    history.append({
        "role": "user",
        "parts": [
            {"text": user_text},
            {
                "inline_data": {
                    "mime_type": "image/png",
                    "data": img_b64
                }
            }
        ]
    })

    if len(history) > MAX_MEMORY * 2:  # user + assistant pairs
        del history[0:2]

    payload = {"contents": history}
    headers = {"Content-Type": "application/json"}
    response = requests.post(API_URL, headers=headers, json=payload)
    data = response.json()
    try:
        reply = data["candidates"][0]["content"]["parts"][0]["text"]
        history.append({"role": "model", "parts": [{"text": reply}]})
        print("🤖 Gemini:", reply)
        return reply
    except Exception:
        return f"Error: {json.dumps(data, indent=2)}"



def listen_for_wake_word():
    print("👂 Say 'hey beacon' to activate...")

    if not os.path.exists(VOSK_MODEL_PATH):
        print("⚠️ Vosk model not found! Please download and place in:", VOSK_MODEL_PATH)
        sys.exit(1)

    model = vosk.Model(VOSK_MODEL_PATH)
    pa = pyaudio.PyAudio()
    stream = pa.open(rate=16000, channels=1, format=pyaudio.paInt16,
                     input=True, frames_per_buffer=4000)
    stream.start_stream()

    rec = vosk.KaldiRecognizer(model, 16000, '["hey beacon"]')

    while True:
        data = stream.read(4000, exception_on_overflow=False)
        if rec.AcceptWaveform(data):
            result = json.loads(rec.Result())
            text = result.get("text", "").lower()
            if "hey beacon" in text:
                print("✅ Wake word detected!")
                # 🔔 Beep AFTER detection (cue to user)
                beep(900, 150)
                return True


def record_and_stream_transcribe(record_seconds=3, output_file="command.wav"):

    print("🎤 (stream) Recording + streaming transcription starting...")


    screenshot_result = {"path": None}

    def _take_screenshot_and_store():
        try:
            screenshot_result["path"] = take_screenshot()
        except Exception as e:
            print("⚠️ Screenshot thread error:", e)
            screenshot_result["path"] = None

    screenshot_thread = threading.Thread(target=_take_screenshot_and_store, daemon=True)


    pa = pyaudio.PyAudio()
    stream = pa.open(format=FORMAT, channels=CHANNELS,
                     rate=SAMPLE_RATE, input=True,
                     frames_per_buffer=CHUNK)
    frames = []

    vosk_available = os.path.exists(VOSK_MODEL_PATH)
    recognizer = None
    model = None
    if vosk_available:
        try:
            model = vosk.Model(VOSK_MODEL_PATH)
            recognizer = vosk.KaldiRecognizer(model, SAMPLE_RATE)
            print("🟢 Vosk streaming recognizer initialized.")
        except Exception as e:
            print("⚠️ Failed to initialize Vosk recognizer:", e)
            recognizer = None


    screenshot_thread.start()


    start_time = time.time()
    final_text = ""
    try:
        for _ in range(0, int(SAMPLE_RATE / CHUNK * record_seconds)):
            data = stream.read(CHUNK, exception_on_overflow=False)
            frames.append(data)

            if recognizer:
                try:
                    if recognizer.AcceptWaveform(data):
                        res = json.loads(recognizer.Result())
                        part = res.get("text", "").strip()
                        if part:
                            
                            final_text += (" " + part) if final_text else part
                            
                            print("🟡 Partial:", part)
                    else:
                        
                        pass
                except Exception as e:
                    
                    print("⚠️ Vosk streaming error:", e)
                    recognizer = None

        
        print("✅ Done recording (stream).")
    finally:
        stream.stop_stream()
        stream.close()
        pa.terminate()

    
    wf = wave.open(output_file, 'wb')
    wf.setnchannels(CHANNELS)
    wf.setsampwidth(pyaudio.PyAudio().get_sample_size(FORMAT))
    wf.setframerate(SAMPLE_RATE)
    wf.writeframes(b''.join(frames))
    wf.close()

    
    beep(1200, 180)

    
    screenshot_thread.join(timeout=2.0)

    
    transcription = final_text.strip() if final_text.strip() else None

    if transcription:
        print("📖 Streamed transcription (Vosk):", transcription)
        return output_file, transcription, screenshot_result["path"] or "screen.png"
    else:
        print("ℹ️ No streaming transcript from Vosk — falling back to Whisper transcription.")
        # Use your existing transcribe_audio (Whisper) on the saved wav
        whisper_text = transcribe_audio(output_file)
        return output_file, whisper_text, screenshot_result["path"] or "screen.png"



def assistant_loop():
    while True:
        if listen_for_wake_word():
            
            audio_file, text, screenshot = record_and_stream_transcribe(record_seconds=3)

            if not text:
                print("⚠️ No transcription obtained — skipping this cycle.")
                continue

            combined_text = f"{text}. {CONSTANT_TEXT}"
            print("📝 Final user input:", combined_text)

           
            if not screenshot or not os.path.exists(screenshot):
                try:
                    screenshot = take_screenshot()
                except Exception:
                    screenshot = "screen.png"  # best-effort fallback

            reply = ask_gemini(combined_text, screenshot)
            speak(reply)



def create_icon():
    image = Image.new('RGB', (64, 64), (0, 0, 0))
    d = ImageDraw.Draw(image)
    d.ellipse((8, 8, 56, 56), fill=(0, 200, 0))
    return image


def on_quit(icon, item):
    print("👋 Assistant stopped.")
    icon.stop()
    sys.exit(0)


def run_tray():
    icon = Icon("Assistant",
                create_icon(),
                menu=Menu(MenuItem("Quit", on_quit)))
    icon.run()



if __name__ == "__main__":
    t = threading.Thread(target=assistant_loop, daemon=True)
    t.start()
    run_tray()
