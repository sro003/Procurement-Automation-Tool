# utils/sap_vendor.py
# ─────────────────────────────────────────────────────────────
#  Lógica SAP para Vendor Lookup — usada por pages/2_VendorPayT.py
#  Requiere: pip install pywin32
# ─────────────────────────────────────────────────────────────

import os
import win32com.client
import pythoncom          # <-- fix: necesario para COM en hilos secundarios
import time

TRANSACTION    = "/nXK03"
PURCHASING_ORG = os.getenv("PURCHASING_ORG", "0000")


# ── Conexión ─────────────────────────────────────────────────
def get_sap_session(log):
    log("[SAP] Searching for active session...")
    SapGuiAuto  = win32com.client.GetObject("SAPGUI")
    application = SapGuiAuto.GetScriptingEngine
    connection  = application.Children(0)
    session     = connection.Children(0)
    log(f"[OK]  Connected → System: {session.Info.SystemName} | User: {session.Info.User}")
    return session


# ── Buscar Vendor Name recorriendo el árbol de la pantalla ───
def find_vendor_name(session):
    found = ""
    try:
        wnd = session.findById("wnd[0]")
        def walk(node):
            nonlocal found
            if found:
                return
            try:
                nid = node.Id
                if "NAME1" in nid.upper() or ("LFA1" in nid.upper() and "NAME" in nid.upper()):
                    try:
                        val = node.Text.strip()
                        if val:
                            found = val
                            return
                    except Exception:
                        pass
            except Exception:
                pass
            try:
                for i in range(node.Children.Count):
                    walk(node.Children.ElementAt(i))
            except Exception:
                pass
        walk(wnd)
    except Exception:
        pass
    return found


# ── Proceso por vendor ───────────────────────────────────────
def fetch_vendor_data(session, vendor_no, company_code, log):
    result = {"vendor_no": vendor_no, "company_code": company_code,
              "vendor_name": "", "payt_terms": "", "error": ""}
    try:
        log(f"[SAP] → Vendor: {vendor_no} | CompCode: {company_code}")

        session.findById("wnd[0]/tbar[0]/okcd").text = TRANSACTION
        session.findById("wnd[0]").sendVKey(0)
        time.sleep(1.0)

        try:
            log(f"[SAP]  Screen: '{session.findById('wnd[0]').Text}'")
        except Exception:
            pass

        for chk in ["wnd[0]/usr/chkRF02K-D0215",
                    "wnd[0]/usr/chkRF02K-D0220"]:
            try:
                session.findById(chk).selected = True
            except Exception:
                pass

        session.findById("wnd[0]/usr/ctxtRF02K-LIFNR").text = vendor_no.strip()
        session.findById("wnd[0]/usr/ctxtRF02K-BUKRS").text = company_code.strip()
        session.findById("wnd[0]/usr/ctxtRF02K-EKORG").text = PURCHASING_ORG

        session.findById("wnd[0]").sendVKey(0)
        time.sleep(1.5)

        try:
            log(f"[SAP]  Screen: '{session.findById('wnd[0]').Text}'")
        except Exception:
            pass

        result["vendor_name"] = find_vendor_name(session)
        if result["vendor_name"]:
            log(f"[OK]   Vendor Name: '{result['vendor_name']}'")
        else:
            log("[WARN] Vendor Name not found on this screen.")

        for fid in ["wnd[0]/usr/ctxtLFB1-ZTERM",
                    "wnd[0]/usr/txtLFB1-ZTERM"]:
            try:
                session.findById(fid).setFocus()
                result["payt_terms"] = session.findById(fid).text.strip()
                log(f"[OK]   Payment Terms: '{result['payt_terms']}'")
                break
            except Exception:
                pass

        session.findById("wnd[0]/tbar[0]/btn[3]").press()
        time.sleep(0.4)
        session.findById("wnd[0]/tbar[0]/btn[3]").press()
        time.sleep(0.4)

    except Exception as e:
        result["error"] = str(e)
        log(f"[ERROR] {e}")
        try:
            session.findById("wnd[0]/tbar[0]/btn[3]").press()
            time.sleep(0.3)
            session.findById("wnd[0]/tbar[0]/btn[3]").press()
        except Exception:
            pass

    return result


# ── Punto de entrada llamado desde el hilo de Streamlit ──────
def run_vendor_lookup(filas: list, log_callback):
    """
    IMPORTANTE: esta función corre en un threading.Thread secundario.
    pythoncom.CoInitialize() es obligatorio para que win32com funcione
    fuera del hilo principal de Windows (COM STA threading model).
    """
    pythoncom.CoInitialize()          # <-- inicializar COM en este hilo
    try:
        try:
            session = get_sap_session(log_callback)
        except Exception as e:
            log_callback(f"[ERROR] Could not connect to SAP: {e}")
            log_callback(f"[ERROR] Make sure SAP GUI is open and scripting is enabled.")
            log_callback([])
            return

        log_callback(f"[INFO] Processing {len(filas)} vendor(s) — Purchasing Org: {PURCHASING_ORG}")

        resultados = []
        for fila in filas:
            data = fetch_vendor_data(session, fila["vendor_no"], fila["company_code"], log_callback)
            resultados.append(data)

        ok  = sum(1 for r in resultados if not r["error"])
        err = len(resultados) - ok
        log_callback(f"[OK]  Done — ✔ {ok} successful  ✘ {err} errors")
        log_callback(resultados)

    finally:
        pythoncom.CoUninitialize()    # <-- liberar COM al terminar el hilo
