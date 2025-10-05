import tkinter as tk
from tkinter import messagebox, ttk
import threading
import time
import psutil
import subprocess
import os

# Funktion zum Abrufen der Programme in der Taskleiste
def get_running_programs():
    import ctypes
    from ctypes import wintypes
    
    programs = []
    user32 = ctypes.windll.user32
    
    # Funktion um zu prüfen ob ein Fenster in der Taskleiste angezeigt wird
    def is_taskbar_window(hwnd):
        # Fenster muss sichtbar sein
        if not user32.IsWindowVisible(hwnd):
            return False
        
        # Fenster darf nicht minimiert sein (optional)
        # if user32.IsIconic(hwnd):
        #     return False
        
        # Fenster muss einen Titel haben
        length = user32.GetWindowTextLengthW(hwnd)
        if length == 0:
            return False
        
        # Hole Fenster-Styles
        style = user32.GetWindowLongW(hwnd, -16)  # GWL_STYLE
        ex_style = user32.GetWindowLongW(hwnd, -20)  # GWL_EXSTYLE
        
        # Überprüfe ob es ein normales Fenster ist
        WS_VISIBLE = 0x10000000
        WS_DISABLED = 0x08000000
        WS_EX_TOOLWINDOW = 0x00000080
        WS_EX_APPWINDOW = 0x00040000
        
        # Fenster sollte nicht als Tool-Window markiert sein (außer es hat WS_EX_APPWINDOW)
        if (ex_style & WS_EX_TOOLWINDOW) and not (ex_style & WS_EX_APPWINDOW):
            return False
        
        # Fenster sollte nicht deaktiviert sein
        if style & WS_DISABLED:
            return False
        
        return True
    
    # Callback-Funktion für EnumWindows
    def enum_windows_proc(hwnd, lParam):
        if is_taskbar_window(hwnd):
            # Hole die Prozess-ID
            process_id = wintypes.DWORD()
            user32.GetWindowThreadProcessId(hwnd, ctypes.byref(process_id))
            
            # Hole den Fenstertitel
            length = user32.GetWindowTextLengthW(hwnd)
            if length > 0:
                buffer = ctypes.create_unicode_buffer(length + 1)
                user32.GetWindowTextW(hwnd, buffer, length + 1)
                window_title = buffer.value
                
                try:
                    # Hole Prozessinformationen
                    proc = psutil.Process(process_id.value)
                    program_name = proc.name()
                    
                    # Verwende den Fenstertitel wenn verfügbar, sonst den Prozessnamen
                    display_name = window_title if window_title else program_name
                    
                    # Prüfe ob bereits in der Liste (vermeidet Duplikate)
                    existing = next((p for p in programs if p['pid'] == process_id.value), None)
                    if not existing:
                        programs.append({
                            'name': program_name,
                            'title': window_title,
                            'display_name': display_name,
                            'pid': process_id.value,
                            'exe': proc.exe() if proc.exe() else ''
                        })
                
                except (psutil.NoSuchProcess, psutil.AccessDenied, psutil.ZombieProcess):
                    pass
        
        return True
    
    # Enum alle Fenster
    EnumWindowsProc = ctypes.WINFUNCTYPE(ctypes.c_bool, wintypes.HWND, wintypes.LPARAM)
    user32.EnumWindows(EnumWindowsProc(enum_windows_proc), 0)
    
    # Sortiere die Programme alphabetisch nach Display-Namen
    programs.sort(key=lambda x: x['display_name'].lower())
    return programs

# Funktion zum Fokussieren eines Programms
def focus_program(program_info):
    if program_info and 'hwnd' in program_info:
        try:
            import ctypes
            from ctypes import wintypes
            
            user32 = ctypes.windll.user32
            
            # Bringe das Fenster in den Vordergrund
            hwnd = program_info['hwnd']
            
            # Stelle sicher, dass das Fenster nicht minimiert ist
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            
            # Aktiviere das Fenster
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            
            print(f"Programm {program_info['title']} wurde fokussiert")
        except Exception as e:
            print(f"Fehler beim Fokussieren des Programms: {e}")

# Funktion zum Fokussieren eines Programms hinter dem Nachrichtenfenster
def focus_program_behind_message(program_info, msg_window):
    if program_info and 'hwnd' in program_info:
        try:
            import ctypes
            from ctypes import wintypes
            
            user32 = ctypes.windll.user32
            hwnd = program_info['hwnd']
            
            # Aktiviere das Programm-Fenster
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            
            # Bringe das Nachrichtenfenster wieder nach vorne, aber ohne topmost
            msg_window.lift()
            
        except Exception as e:
            print(f"Fehler beim Positionieren des Programms: {e}")

# Funktion um sicherzustellen, dass das Programm sichtbar ist
def ensure_program_visible(program_info):
    if program_info and 'hwnd' in program_info:
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = program_info['hwnd']
            
            # Stelle das Fenster wieder her falls minimiert
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            
            # Mache das Fenster sichtbar (aber nicht im Vordergrund)  
            user32.ShowWindow(hwnd, 4)  # SW_SHOWNOACTIVATE
            
        except Exception as e:
            print(f"Fehler beim Sichtbarmachen des Programms: {e}")

# Funktion zum Fokussieren eines Programms hinter dem kleinen Nachrichtenfenster
def focus_program_behind_small_window(program_info):
    if program_info and 'hwnd' in program_info:
        try:
            import ctypes
            user32 = ctypes.windll.user32
            hwnd = program_info['hwnd']
            
            # Stelle das Fenster wieder her falls minimiert
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            
            # Maximiere das Programm-Fenster oder stelle es wieder her
            user32.ShowWindow(hwnd, 3)  # SW_MAXIMIZE
            
            # Bringe es in den Vordergrund
            user32.SetForegroundWindow(hwnd)
            user32.BringWindowToTop(hwnd)
            
            print(f"Programm {program_info['title']} wurde maximiert und ist jetzt sichtbar")
            
        except Exception as e:
            print(f"Fehler beim Positionieren des Programms: {e}")

# Funktion zum Aktivieren eines Programms im Hintergrund (ohne es in den Vordergrund zu bringen)
def activate_program_in_background(program_info, msg_window):
    if program_info and 'hwnd' in program_info:
        try:
            import ctypes
            from ctypes import wintypes
            user32 = ctypes.windll.user32
            hwnd = program_info['hwnd']
            
            # Sichere das Handle des Nachrichtenfensters
            msg_hwnd = int(msg_window.winfo_id())
            
            # Stelle das Programm-Fenster wieder her falls minimiert
            if user32.IsIconic(hwnd):
                user32.ShowWindow(hwnd, 9)  # SW_RESTORE
            
            # Zeige das Programm ohne es zu aktivieren (im Hintergrund)
            user32.ShowWindow(hwnd, 8)  # SW_SHOWNA - zeige ohne zu aktivieren
            
            # Stelle sicher, dass das Nachrichtenfenster darüber bleibt
            user32.SetWindowPos(msg_hwnd, -1, 0, 0, 0, 0, 0x0003)  # HWND_TOP, SWP_NOMOVE | SWP_NOSIZE
            
            print(f"Programm {program_info['title']} wurde im Hintergrund aktiviert")
            
        except Exception as e:
            print(f"Fehler beim Aktivieren des Programms im Hintergrund: {e}")

# Globale Variablen für Nachricht und Zeit
default_message = "Zeit abgelaufen"
default_delay = 0
selected_program = None
# Funktion zur Anzeige der Nachricht in einem neuen Fenster
def show_message():
    global selected_program  # WICHTIG: Globale Variable verwenden
    
    # DEBUGGING: Aktiviere das ausgewählte Programm mit detaillierter Ausgabe
    if selected_program and 'hwnd' in selected_program:
        try:
            import ctypes
            user32 = ctypes.windll.user32
            target_hwnd = selected_program['hwnd']
            
            print(f"🔍 DEBUG: Versuche Programm zu aktivieren...")
            print(f"   - Programm: {selected_program['title']}")
            print(f"   - HWND: {target_hwnd}")
            print(f"   - PID: {selected_program['pid']}")
            
            # Prüfe ob das Fenster noch existiert
            if not user32.IsWindow(target_hwnd):
                print("❌ FEHLER: Fenster existiert nicht mehr!")
                selected_program = None
            else:
                print("✓ Fenster existiert noch")
                
                # Prüfe ob minimiert
                if user32.IsIconic(target_hwnd):
                    print("📄 Fenster ist minimiert, stelle wieder her...")
                    user32.ShowWindow(target_hwnd, 9)  # SW_RESTORE
                    time.sleep(0.3)
                
                # Aktiviere das Fenster
                print("🎯 Aktiviere Fenster...")
                result = user32.SetForegroundWindow(target_hwnd)
                print(f"   SetForegroundWindow Ergebnis: {result}")
                
                # Maximiere das Fenster
                print("📏 Maximiere Fenster...")
                user32.ShowWindow(target_hwnd, 3)  # SW_MAXIMIZE
                
                print("✅ Programm-Aktivierung abgeschlossen!")
                print("⏳ Warte 2 Sekunden...")
                time.sleep(2.0)
            
        except Exception as e:
            print(f"❌ KRITISCHER FEHLER beim Aktivieren: {e}")
            import traceback
            traceback.print_exc()
    
    # Erstelle ein KLEINES Nachrichtenfenster mit Debug-Info
    print("🔍 DEBUG: Erstelle Nachrichtenfenster...")
    msg_window = tk.Toplevel()
    
    # Kleine Box oben rechts im Bildschirm
    width = 450
    height = 250
    screen_width = msg_window.winfo_screenwidth()
    screen_height = msg_window.winfo_screenheight()
    x = screen_width - width - 50  # 50px vom rechten Rand
    y = 50  # 50px vom oberen Rand
    
    print(f"   - Bildschirmgröße: {screen_width}x{screen_height}")
    print(f"   - Nachrichtenfenster: {width}x{height}")
    print(f"   - Position: x={x}, y={y}")
    print(f"   - Verdeckter Bereich: {(width*height)}/{(screen_width*screen_height)*100:.1f}% des Bildschirms")
    
    msg_window.geometry(f"{width}x{height}+{x}+{y}")
    msg_window.configure(bg='yellow')
    msg_window.title("⏰ DEBUG Timer")
    msg_window.attributes("-topmost", True)  # Immer sichtbar
    msg_window.resizable(False, False)
    
    print("✅ Nachrichtenfenster erstellt!")
    
    # Große, auffällige Nachricht
    msg_label = tk.Label(msg_window, text=f"⏰ {default_message}", font=("Arial", 14, "bold"), 
                        bg='yellow', fg='red', wraplength=400)
    msg_label.pack(pady=5, padx=10)
    
    # Status-Info über das Programm im Hintergrund
    if selected_program:
        info_label = tk.Label(msg_window, text=f"✅ AKTIVIERT: {selected_program['title'][:35]}", 
                             font=("Arial", 10, "bold"), bg='yellow', fg='darkgreen', wraplength=400)
        info_label.pack(pady=2)
        
        detail_label = tk.Label(msg_window, text=f"PID: {selected_program['pid']} | HWND: {selected_program['hwnd']}", 
                               font=("Arial", 8), bg='yellow', fg='darkblue')
        detail_label.pack(pady=1)
    else:
        info_label = tk.Label(msg_window, text="❌ KEIN PROGRAMM AUSGEWÄHLT", 
                             font=("Arial", 10, "bold"), bg='yellow', fg='red')
        info_label.pack(pady=2)
    
    # Große Statusmeldung
    status_label = tk.Label(msg_window, text="Das Programm sollte JETZT im Hintergrund sichtbar sein!", 
                           font=("Arial", 9), bg='yellow', fg='purple', wraplength=400)
    status_label.pack(pady=3)
    
    # Buttons horizontal angeordnet
    button_frame = tk.Frame(msg_window, bg='yellow')
    button_frame.pack(pady=10)
    
    restart_btn = tk.Button(button_frame, text="Neu starten", font=("Arial", 11), 
                           command=lambda: restart_timer(msg_window), bg='lightgreen')
    restart_btn.pack(side=tk.LEFT, padx=5)
    
    stop_btn = tk.Button(button_frame, text="Stop", font=("Arial", 11), 
                        command=stop_program, bg='lightcoral')
    stop_btn.pack(side=tk.LEFT, padx=5)
    
    close_btn = tk.Button(button_frame, text="OK", font=("Arial", 11), 
                         command=msg_window.destroy, bg='lightblue')
    close_btn.pack(side=tk.LEFT, padx=5)
    
    # Auto-close nach 10 Sekunden
    msg_window.after(10000, msg_window.destroy)
    
    msg_window.mainloop()
# Funktion zur Verarbeitung des Timers
def start_timer():
    global default_message, default_delay, selected_program
    try:
        default_delay = int(entry_time.get())
        default_message = entry_message.get()
        
        # Hole das ausgewählte Programm
        selection = program_listbox.curselection()
        if selection:
            selected_program = running_programs[selection[0]]
        else:
            selected_program = None
            
        threading.Thread(target=delayed_message).start()
    except ValueError:
        messagebox.showerror("Fehler", "Bitte eine gültige Zahl für die Zeit eingeben.")
# Funktion, die nach einer Verzögerung die Nachricht anzeigt
def delayed_message():
    time.sleep(default_delay)
    show_message()
# Funktion zum Neustart des Timers
def restart_timer(window):
    global selected_program  # Globale Variable verwenden
    window.destroy()
    threading.Thread(target=delayed_message).start()
# Funktion zum Beenden des Programms
def stop_program():
    root.destroy()
    exit()
# Funktion zum Aktualisieren der Programmliste
def refresh_program_list():
    global running_programs
    program_listbox.delete(0, tk.END)
    running_programs = get_running_programs()
    # Programme sind bereits in get_running_programs() sortiert
    for prog in running_programs:
        # Zeige Fenstertitel wenn verfügbar, sonst Prozessname
        display_text = prog['display_name'] if prog['display_name'] else prog['name']
        program_listbox.insert(tk.END, f"{display_text}")
    # Aktualisiere das Label für das ausgewählte Programm
    update_selected_program_label()

# Funktion zur Aktualisierung des Labels für das ausgewählte Programm
def update_selected_program_label():
    selection = program_listbox.curselection()
    if selection and len(running_programs) > selection[0]:
        selected_prog = running_programs[selection[0]]
        display_name = selected_prog['display_name'] if selected_prog['display_name'] else selected_prog['name']
        selected_label.config(text=f"Ausgewählt: {display_name}", fg="green")
    else:
        selected_label.config(text="Kein Programm ausgewählt", fg="red")

# Funktion die bei Auswahl eines Programms aufgerufen wird
def on_program_select(event):
    update_selected_program_label()

# Haupt-GUI zur Eingabe von Zeit und Nachricht
root = tk.Tk()
root.title("Nachrichten-Timer")
root.geometry("600x500")

tk.Label(root, text="Zeit in Sekunden:", font=("Arial", 12)).grid(row=0, column=0, padx=10, pady=10, sticky="w")
entry_time = tk.Entry(root, font=("Arial", 12))
entry_time.grid(row=0, column=1, padx=10, pady=10, sticky="ew")

tk.Label(root, text="Nachricht:", font=("Arial", 12)).grid(row=1, column=0, padx=10, pady=10, sticky="w")
entry_message = tk.Entry(root, font=("Arial", 12))
entry_message.grid(row=1, column=1, padx=10, pady=10, sticky="ew")

# Liste der geöffneten Programme
tk.Label(root, text="Geöffnete Programme (klicken zum Auswählen):", font=("Arial", 12)).grid(row=2, column=0, columnspan=2, padx=10, pady=10, sticky="w")

# Frame für die Listbox und Scrollbar
list_frame = tk.Frame(root)
list_frame.grid(row=3, column=0, columnspan=2, padx=10, pady=10, sticky="nsew")

# Scrollbar für die Listbox
scrollbar = tk.Scrollbar(list_frame)
scrollbar.pack(side=tk.RIGHT, fill=tk.Y)

# Listbox für Programme mit verbesserter Darstellung
program_listbox = tk.Listbox(list_frame, yscrollcommand=scrollbar.set, font=("Arial", 10), 
                            selectmode=tk.SINGLE, activestyle='dotbox',
                            selectbackground='lightblue', selectforeground='black')
program_listbox.pack(side=tk.LEFT, fill=tk.BOTH, expand=True)
scrollbar.config(command=program_listbox.yview)

# Verbinde die Listbox mit der Auswahl-Funktion
program_listbox.bind('<<ListboxSelect>>', on_program_select)

# Lade geöffnete Programme
running_programs = get_running_programs()
for prog in running_programs:
    # Zeige Fenstertitel wenn verfügbar, sonst Prozessname
    display_text = prog['display_name'] if prog['display_name'] else prog['name']
    program_listbox.insert(tk.END, f"{display_text}")

# Label für das ausgewählte Programm
selected_label = tk.Label(root, text="Kein Programm ausgewählt", font=("Arial", 11), fg="red")
selected_label.grid(row=4, column=0, columnspan=2, padx=10, pady=5)

# Button zum Aktualisieren der Programmliste
refresh_button = tk.Button(root, text="Liste aktualisieren", command=refresh_program_list, font=("Arial", 10))
refresh_button.grid(row=5, column=0, columnspan=2, pady=5)

start_button = tk.Button(root, text="Start", command=start_timer, font=("Arial", 12))
start_button.grid(row=6, column=0, columnspan=2, pady=20)

# Grid-Konfiguration für responsives Design
root.grid_columnconfigure(1, weight=1)
root.grid_rowconfigure(3, weight=1)

root.mainloop()