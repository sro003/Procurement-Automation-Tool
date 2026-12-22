# launcher.py
import sys
import os
import threading
import webbrowser
import time

if getattr(sys, "frozen", False):
    BASE_DIR = sys._MEIPASS
else:
    BASE_DIR = os.path.dirname(os.path.abspath(__file__))

sys.path.insert(0, BASE_DIR)

# ── Fix: desactivar developmentMode antes de importar Streamlit ──
os.environ["STREAMLIT_SERVER_PORT"]                  = "8501"
os.environ["STREAMLIT_SERVER_HEADLESS"]              = "true"
os.environ["STREAMLIT_BROWSER_GATHER_USAGE_STATS"]   = "false"
os.environ["STREAMLIT_GLOBAL_DEVELOPMENT_MODE"]      = "false"


def open_browser():
    time.sleep(5)
    webbrowser.open("http://localhost:8501")


if __name__ == "__main__":
    threading.Thread(target=open_browser, daemon=True).start()

    home_path = os.path.join(BASE_DIR, "home.py")

    from streamlit.web import cli as stcli

    sys.argv = [
        "streamlit",
        "run",
        home_path,
        "--global.developmentMode=false",  # <── la línea clave
        "--server.port=8501",
        "--server.headless=true",
        "--browser.gatherUsageStats=false",
    ]
    sys.exit(stcli.main())