import customtkinter as ctk
import psutil
import threading
import time
from datetime import datetime
import socket
import random

class JarvisGUI(ctk.CTk):
    def __init__(self, command_callback=None):
        super().__init__()

        self.title("JARVIS - MK VII")
        self.geometry("1100x750")
        ctk.set_appearance_mode("dark")

        self.command_callback = command_callback

        self.grid_columnconfigure(1, weight=1)
        self.grid_rowconfigure(0, weight=1)

        # Sidebar
        self.sidebar = ctk.CTkFrame(self, width=220, corner_radius=0, fg_color="#0a0a0a")
        self.sidebar.grid(row=0, column=0, sticky="nsew", rowspan=2)

        self.logo = ctk.CTkLabel(self.sidebar, text="JARVIS", font=("Orbitron", 36, "bold"), text_color="#00fbff")
        self.logo.pack(pady=50)

        # Visualizer Placeholder
        self.viz_frame = ctk.CTkFrame(self.sidebar, height=100, fg_color="#111111", corner_radius=10)
        self.viz_frame.pack(fill="x", padx=10, pady=20)
        self.viz_canvas = ctk.CTkCanvas(self.viz_frame, height=80, bg="#111111", highlightthickness=0)
        self.viz_canvas.pack(fill="both", expand=True, padx=5, pady=5)
        self.bars = []
        for i in range(15):
            bar = self.viz_canvas.create_rectangle(i*12+5, 40, i*12+15, 45, fill="#00fbff", outline="")
            self.bars.append(bar)

        self.stats_frame = ctk.CTkFrame(self.sidebar, fg_color="transparent")
        self.stats_frame.pack(fill="x", padx=20, pady=20)

        self.cpu_label = self._create_stat("CPU", "0%")
        self.ram_label = self._create_stat("RAM", "0%")
        self.net_label = self._create_stat("NET", "Online")
        self.batt_label = self._create_stat("BAT", "100%")

        # Chat
        self.main_container = ctk.CTkFrame(self, fg_color="#050505", corner_radius=0)
        self.main_container.grid(row=0, column=1, sticky="nsew", padx=0, pady=0)
        self.main_container.grid_columnconfigure(0, weight=1)
        self.main_container.grid_rowconfigure(0, weight=1)

        self.chat_display = ctk.CTkTextbox(self.main_container, state="disabled", font=("Consolas", 15), text_color="#00fbff", fg_color="transparent", border_width=0)
        self.chat_display.grid(row=0, column=0, sticky="nsew", padx=30, pady=30)

        # Input
        self.input_area = ctk.CTkFrame(self, height=100, fg_color="transparent")
        self.input_area.grid(row=1, column=1, sticky="ew", padx=30, pady=(0, 30))
        self.input_area.grid_columnconfigure(0, weight=1)

        self.entry = ctk.CTkEntry(self.input_area, placeholder_text="Enter command...", height=55, font=("Consolas", 18), border_color="#00fbff", fg_color="#111111")
        self.entry.grid(row=0, column=0, sticky="ew", padx=(0, 15))
        self.entry.bind("<Return>", self._on_enter)

        self.btn = ctk.CTkButton(self.input_area, text="RUN", command=self._on_enter, width=120, height=55, fg_color="#00fbff", text_color="black", font=("Orbitron", 14, "bold"), hover_color="#00c8cc")
        self.btn.grid(row=0, column=1)

        threading.Thread(target=self._update_stats, daemon=True).start()
        threading.Thread(target=self._animate_viz, daemon=True).start()

    def _create_stat(self, name, val):
        f = ctk.CTkFrame(self.stats_frame, fg_color="transparent")
        f.pack(fill="x", pady=8)
        ctk.CTkLabel(f, text=name, font=("Orbitron", 12), text_color="#666666").pack(side="left")
        lbl = ctk.CTkLabel(f, text=val, font=("Orbitron", 13, "bold"), text_color="#00fbff")
        lbl.pack(side="right")
        return lbl

    def _animate_viz(self):
        while True:
            for bar in self.bars:
                h = random.randint(5, 35)
                self.viz_canvas.coords(bar, self.viz_canvas.coords(bar)[0], 40-h, self.viz_canvas.coords(bar)[2], 40+h)
            time.sleep(0.1)

    def _update_stats(self):
        while True:
            self.cpu_label.configure(text=f"{psutil.cpu_percent()}%")
            self.ram_label.configure(text=f"{psutil.virtual_memory().percent}%")
            batt = psutil.sensors_battery()
            if batt: self.batt_label.configure(text=f"{batt.percent}%")
            try:
                socket.create_connection(("8.8.8.8", 53), timeout=1)
                self.net_label.configure(text="Online", text_color="#00ff88")
            except:
                self.net_label.configure(text="Offline", text_color="#ff4444")
            time.sleep(2)

    def append_chat(self, sender, msg):
        self.chat_display.configure(state="normal")
        t = datetime.now().strftime("%H:%M")
        prefix = f"[{t}] JARVIS: " if sender == "JARVIS" else f"[{t}] USER:   "
        self.chat_display.insert("end", prefix + str(msg) + "\n\n")
        self.chat_display.configure(state="disabled")
        self.chat_display.see("end")

    def _on_enter(self, event=None):
        msg = self.entry.get()
        if msg:
            self.append_chat("USER", msg)
            self.entry.delete(0, "end")
            if self.command_callback:
                threading.Thread(target=self.command_callback, args=(msg,), daemon=True).start()
