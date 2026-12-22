# automation_tool.spec
# -*- mode: python ; coding: utf-8 -*-
#
# Archivo de configuración de PyInstaller para AutomationTool (Streamlit).
# Colócalo en la RAÍZ del proyecto, al mismo nivel que home.py y launcher.py.
# Para compilar, ejecuta desde esa misma carpeta:
#   pyinstaller automation_tool.spec --clean
# ─────────────────────────────────────────────────────────────────────────────

from PyInstaller.utils.hooks import collect_all, collect_data_files

# ── 1. Recolectar archivos de Streamlit y Altair ─────────────────────────────
st_datas,  st_bins,  st_hidden  = collect_all("streamlit")
alt_datas, alt_bins, alt_hidden = collect_all("altair")

# ── 2. Definir qué archivos/carpetas incluir ──────────────────────────────────
datas = [
    # Archivos propios de la app  (origen, destino dentro del bundle)
    ("home.py",  "."),
    ("pages",    "pages"),
    ("utils",    "utils"),
] + st_datas + alt_datas

binaries = st_bins + alt_bins

# ── 3. Módulos que PyInstaller no detecta automáticamente ────────────────────
hiddenimports = [
    # Streamlit internals
    "streamlit",
    "streamlit.web.cli",
    "streamlit.runtime.scriptrunner.magic_funcs",
    "streamlit.components.v1",
    # SAP GUI scripting (pywin32)
    "win32com",
    "win32com.client",
    "win32com.client.gencache",
    "pythoncom",
    "pywintypes",
    "win32api",
    "win32con",
    # Selenium / webdriver
    "selenium",
    "selenium.webdriver",
    "selenium.webdriver.chrome",
    "selenium.webdriver.chrome.service",
    "selenium.webdriver.chrome.options",
    "selenium.webdriver.common.by",
    "selenium.webdriver.support.ui",
    "selenium.webdriver.support.expected_conditions",
    "selenium.webdriver.common.action_chains",
    "selenium.webdriver.common.keys",
    "selenium.common.exceptions",
    "webdriver_manager",
    "webdriver_manager.chrome",
    # Datos / Excel
    "pandas",
    "openpyxl",
    "openpyxl.workbook",
    "openpyxl.styles",
    # Otros usados por Streamlit
    "packaging",
    "importlib_metadata",
    "click",
    "rich",
    "toml",
    "tomli",
] + st_hidden + alt_hidden

# ── 4. Análisis ───────────────────────────────────────────────────────────────
a = Analysis(
    ["launcher.py"],          # <── punto de entrada que creaste
    pathex=[],
    binaries=binaries,
    datas=datas,
    hiddenimports=hiddenimports,
    hookspath=[],
    hooksconfig={},
    runtime_hooks=[],
    excludes=[
        # Excluir paquetes pesados que no usas (reduce tamaño)
        "matplotlib",
        "scipy",
        "PIL",
        "Pillow",
        "IPython",
        "ipykernel",
        "jupyter",
        "notebook",
        "tensorflow",
        "torch",
        "sklearn",
    ],
    noarchive=False,
)

pyz = PYZ(a.pure)

# ── 5. Crear el ejecutable ────────────────────────────────────────────────────
exe = EXE(
    pyz,
    a.scripts,
    [],
    exclude_binaries=True,
    name="AutomationTool",      # Nombre del .exe resultante
    debug=False,
    bootloader_ignore_signals=False,
    strip=False,
    upx=True,
    console=True,   # True = muestra ventana negra de consola (recomendado
                    #        para ver errores). Pon False solo si todo funciona.
    icon=None,      # Puedes poner ruta a un .ico: icon="assets/icon.ico"
)

# ── 6. Ensamblar la carpeta final de distribución ────────────────────────────
coll = COLLECT(
    exe,
    a.binaries,
    a.zipfiles,
    a.datas,
    strip=False,
    upx=True,
    upx_exclude=[],
    name="AutomationTool",      # Nombre de la carpeta en dist/
)
