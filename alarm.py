import serial
import pygame
import time
import tkinter as tk
from PIL import Image, ImageTk
import threading

# ⚠️ Update your port!
SERIAL_PORT = '/dev/cu.usbmodem1201'
BAUD_RATE = 9600
AUDIO_FILE = '/Users/oluwatonidisu/Desktop/IC FemHack/Kawaii Brain/Arduino_Light_up/alarm.mp3'
GIF_FILE = '/Users/oluwatonidisu/Desktop/IC FemHack/Kawaii Brain/Arduino_Light_up/tumblr_oq91siQsuu1wq3wtao1_500.gif'
GIF2_FILE = '/Users/oluwatonidisu/Desktop/IC FemHack/Kawaii Brain/Arduino_Light_up/gif2.gif'

pygame.mixer.init()
alarm = pygame.mixer.Sound(AUDIO_FILE)

alarm_playing = False
alarm_start_time = 0
alarm_triggered = False

# --- POPUP WINDOW (runs on main thread) ---
root = tk.Tk()
root.withdraw()  # hidden until triggered

gif_frames1 = []
gif_frames2 = []
gif_label1 = None
gif_label2 = None
frame_index1 = 0
frame_index2 = 0
popup = None

def animate_gif1():
    global frame_index1
    if popup and popup.winfo_exists():
        gif_label1.config(image=gif_frames1[frame_index1])
        frame_index1 = (frame_index1 + 1) % len(gif_frames1)
        popup.after(50, animate_gif1)

def animate_gif2():
    global frame_index2
    if popup and popup.winfo_exists():
        gif_label2.config(image=gif_frames2[frame_index2])
        frame_index2 = (frame_index2 + 1) % len(gif_frames2)
        popup.after(50, animate_gif2)

def show_popup():
    global popup, gif_label1, gif_label2, gif_frames1, gif_frames2, frame_index1, frame_index2

    print(">>> show_popup called")

    if popup and popup.winfo_exists():
        print(">>> popup already showing")
        return  # already showing

    popup = tk.Toplevel(root)
    popup.attributes('-fullscreen', True)
    popup.attributes('-topmost', True)   # force to front on macOS
    popup.lift()
    popup.focus_force()
    popup.configure(bg='pink')
    print(">>> popup window created")

    # Load gif1 frames
    gif = Image.open(GIF_FILE)
    gif_frames1 = []
    try:
        while True:
            frame = gif.copy().resize((300, 300))
            gif_frames1.append(ImageTk.PhotoImage(frame))
            gif.seek(gif.tell() + 1)
    except EOFError:
        pass

    frame_index1 = 0

    # Load gif2 frames
    gif = Image.open(GIF2_FILE)
    gif_frames2 = []
    try:
        while True:
            frame = gif.copy().resize((300, 300))
            gif_frames2.append(ImageTk.PhotoImage(frame))
            gif.seek(gif.tell() + 1)
    except EOFError:
        pass

    frame_index2 = 0

    tk.Label(
        popup,
        text="⚠️ ARE YOU SURE YOU WANT TO DO THIS? ⚠️",
        font=("Helvetica", 48, "bold"),
        bg='pink',
        fg='#2d0050'
    ).pack(pady=60)

    gif_frame = tk.Frame(popup, bg='pink')
    gif_frame.pack()

    gif_label1 = tk.Label(gif_frame, bg='pink')
    gif_label1.pack(side='left', padx=20)

    gif_label2 = tk.Label(gif_frame, bg='pink')
    gif_label2.pack(side='left', padx=20)

    animate_gif1()
    animate_gif2()

    tk.Label(
        popup,
        text="LOCK IN FAM",
        font=("Helvetica", 24),
        bg='pink',
        fg='#2d0050'
    ).pack(pady=30)

    tk.Label(
        popup,
        text="#welovethetechbros hehe",
        font=("Helvetica", 24),
        bg='pink',
        fg='#2d0050'
    ).pack(pady=30)

def close_popup():
    global popup
    if popup and popup.winfo_exists():
        popup.destroy()
        popup = None

# --- SERIAL READER (background thread) ---
serial_event = threading.Event()
serial_line = ""
serial_lock = threading.Lock()

def read_serial():
    global serial_line
    ser = serial.Serial(SERIAL_PORT, BAUD_RATE)
    print("Listening to Arduino...")
    while True:
        line = ser.readline().decode('utf-8').strip()
        print(line)
        with serial_lock:
            serial_line = line
        serial_event.set()

threading.Thread(target=read_serial, daemon=True).start()

# --- MAIN LOOP (tkinter main thread) ---
def main_loop():
    global alarm_playing, alarm_start_time, alarm_triggered, serial_line

    # Check for new serial data
    if serial_event.is_set():
        serial_event.clear()
        with serial_lock:
            line = serial_line

        if line == "CLOSE" and not alarm_triggered:
            print("🚨 TOO CLOSE!")
            try:
                alarm.play(-1)
                print(">>> alarm playing")
            except Exception as e:
                print(f">>> alarm ERROR: {e}")
            alarm_playing = True
            alarm_triggered = True
            alarm_start_time = time.time()
            print(">>> calling show_popup now")
            try:
                show_popup()
            except Exception as e:
                print(f">>> show_popup ERROR: {e}")

        if line == "FAR":
            alarm_triggered = False
            if alarm_playing:
                alarm.stop()
                alarm_playing = False
            close_popup()

    # Stop after 5 seconds
    if alarm_playing and time.time() - alarm_start_time > 5:
        print("⏱️ Stopping alarm")
        alarm.stop()
        alarm_playing = False
        close_popup()

    root.after(100, main_loop)  # check every 100ms

root.after(100, main_loop)
root.mainloop()
