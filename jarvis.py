import threading
import sys
from gui.main_window import JarvisGUI
from core.engine import JarvisCore

def main():
    core = JarvisCore()

    def gui_handler(command):
        core.process_command(command)

    app = JarvisGUI(command_callback=gui_handler)
    core.gui = app

    threading.Thread(target=core.start_voice_loop, daemon=True).start()

    app.append_chat("System", "All systems nominal.")
    core.respond("Good day, Sir.")

    try:
        app.mainloop()
    except:
        core.shutdown()

if __name__ == "__main__":
    main()
