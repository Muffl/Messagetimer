import tkinter as tk
from tkinter import messagebox
import threading
import time
# Globale Variablen für Nachricht und Zeit
default_message = "Zeit abgelaufen"
default_delay = 0
# Funktion zur Anzeige der Nachricht in einem neuen Fenster
def show_message():
    msg_window = tk.Toplevel()
    msg_window.attributes('-topmost', True)
    msg_window.attributes('-fullscreen', True)
    msg_window.attributes("-alpha", 0.5)
    msg_window.configure(bg='white')
    msg_label = tk.Label(msg_window, text=default_message, font=("Arial", 24), bg='white', fg='black')
    msg_label.pack(expand=True)
    ok_button = tk.Button(msg_window, text="Neu starten?", font=("Arial", 16), command=lambda: restart_timer(msg_window))
    ok_button.pack(pady=20)
    stop_button = tk.Button(msg_window, text="Stop", font=("Arial", 16), command=stop_program)
    stop_button.pack(pady=20)
    msg_window.focus_force()
    msg_window.mainloop()
# Funktion zur Verarbeitung des Timers
def start_timer():
    global default_message, default_delay
    try:
        default_delay = int(entry_time.get())
        default_message = entry_message.get()
        threading.Thread(target=delayed_message).start()
    except ValueError:
        messagebox.showerror("Fehler", "Bitte eine gültige Zahl für die Zeit eingeben.")
# Funktion, die nach einer Verzögerung die Nachricht anzeigt
def delayed_message():
    time.sleep(default_delay)
    show_message()
# Funktion zum Neustart des Timers
def restart_timer(window):
    window.destroy()
    threading.Thread(target=delayed_message).start()
# Funktion zum Beenden des Programms
def stop_program():
    root.destroy()
    exit()
# Haupt-GUI zur Eingabe von Zeit und Nachricht
root = tk.Tk()
root.title("Nachrichten-Timer")
tk.Label(root, text="Zeit in Sekunden:", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10)
entry_time = tk.Entry(root, font=("Arial", 12))
entry_time.grid(row=0, column=1, padx=10, pady=10)
tk.Label(root, text="Nachricht:", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=10)
entry_message = tk.Entry(root, font=("Arial", 12))
entry_message.grid(row=1, column=1, padx=10, pady=10)
start_button = tk.Button(root, text="Start", command=start_timer, font=("Arial", 12))
start_button.grid(row=2, column=0, columnspan=2, pady=20)
root.mainloop()