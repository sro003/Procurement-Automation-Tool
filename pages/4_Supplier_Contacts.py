"""
pages/4_Supplier_Contacts.py  —  Supplier Contact Finder

"""

import streamlit as st
import threading
import queue as q_module
import traceback
import time

try:
    from utils.selenium_suppliers import run_asl_search_batch, run_asl_extract_emails_batch
    SELENIUM_OK = True
    SELENIUM_ERR = ""
except Exception as _e:
    SELENIUM_OK = False
    SELENIUM_ERR = str(_e)

MAX_ROWS = 50

st.set_page_config(page_title="Mail Contacts", page_icon="📧", layout="wide")

st.markdown("""
<style>
:root{--blue-dark:#1E3A5F;--blue-mid:#2563EB;--blue-light:#EFF6FF;
  --green-bg:#F0FDF4;--green-txt:#14532D;--green-bdr:#BBF7D0;
  --red-bg:#FEF2F2;--red-txt:#991B1B;--red-bdr:#FECACA;
  --warn-bg:#FFFBEB;--warn-txt:#92400E;--warn-bdr:#FDE68A;
  --gray-bdr:#E2E8F0;--gray-txt:#64748B;--radius:10px;}
html,body,[class*="css"]{font-family:'Segoe UI',sans-serif;}
.asl-header{background:linear-gradient(135deg,#1E3A5F,#2E5090);border-radius:var(--radius);
  padding:1.1rem 1.4rem;display:flex;align-items:center;gap:1rem;margin-bottom:1.2rem;
  box-shadow:0 4px 12px rgba(30,58,95,.25);}
.asl-header-icon{font-size:2rem;}
.asl-header-title{color:white;font-size:1.3rem;font-weight:700;margin:0;}
.asl-header-sub{color:#93C5FD;font-size:0.82rem;margin:0;}
.counter-badge{display:inline-flex;align-items:center;gap:.4rem;background:#EFF6FF;
  border:1px solid #BFDBFE;color:#1E40AF;border-radius:999px;padding:.25rem .85rem;
  font-size:.8rem;font-weight:600;margin-bottom:.6rem;}
.row-container{display:flex;align-items:center;gap:.5rem;margin-bottom:.4rem;}
.res-table{width:100%;border-collapse:collapse;font-size:.81rem;border-radius:var(--radius);
  overflow:hidden;box-shadow:0 1px 4px rgba(0,0,0,.06);}
.res-table th{background:var(--blue-dark);color:white;padding:.48rem .65rem;
  font-size:.69rem;letter-spacing:.7px;text-transform:uppercase;}
.res-table td{padding:.48rem .65rem;border-bottom:1px solid var(--gray-bdr);color:#1E293B;}
.res-table tr:nth-child(even) td{background:var(--blue-light);}
.res-table tr:last-child td{border-bottom:none;}
.pill-active{display:inline-block;background:var(--green-bg);color:var(--green-txt);
  border:1px solid var(--green-bdr);border-radius:999px;padding:.1rem .55rem;
  font-size:.69rem;font-weight:700;}
.pill-inactive{display:inline-block;background:var(--red-bg);color:var(--red-txt);
  border:1px solid var(--red-bdr);border-radius:999px;padding:.1rem .55rem;
  font-size:.69rem;font-weight:700;}
.pill-unknown{display:inline-block;background:var(--warn-bg);color:var(--warn-txt);
  border:1px solid var(--warn-bdr);border-radius:999px;padding:.1rem .55rem;
  font-size:.69rem;font-weight:700;}
.status-found{color:#14532D;font-weight:700;}
.status-multiple{color:#92400E;font-weight:700;}
.status-not_found{color:#991B1B;font-weight:700;}
.status-error{color:#6B21A8;font-weight:700;}
.supplier-email-block{background:white;border:1px solid var(--gray-bdr);
  border-radius:var(--radius);padding:.85rem 1rem;margin-bottom:.7rem;
  box-shadow:0 1px 3px rgba(0,0,0,.04);}
.supplier-email-title{font-weight:700;color:var(--blue-dark);font-size:.9rem;margin-bottom:.45rem;}
/* Sin emoji en email pill — el texto copiado queda limpio */
.email-pill{display:inline-block;background:#EFF6FF;border:1px solid #BFDBFE;
  color:#1D4ED8;border-radius:8px;padding:.25rem .75rem;font-size:.81rem;font-weight:600;
  margin:.2rem .2rem .2rem 0;font-family:'Courier New',monospace;}
.no-email{color:#94A3B8;font-size:.82rem;font-style:italic;}
.log-box{background:#0F172A;border-radius:var(--radius);padding:.7rem 1rem;
  max-height:180px;overflow-y:auto;font-family:'Courier New',monospace;
  font-size:.72rem;border:1px solid #1E293B;}
.log-ok{color:#4ADE80;}.log-err{color:#F87171;}
.log-info{color:#60A5FA;}.log-warn{color:#FBBF24;}.log-plain{color:#94A3B8;}
.log-live{background:#0F172A;border-radius:var(--radius);padding:.45rem .9rem;
  font-family:'Courier New',monospace;font-size:.72rem;border:1px solid #1E293B;
  color:#60A5FA;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;}
.step-list{list-style:none;padding:0;margin:.5rem 0 0;}
.step-list li{display:flex;align-items:flex-start;gap:.6rem;padding:.35rem 0;
  font-size:.875rem;color:#374151;border-bottom:1px solid #F1F5F9;}
.step-list li:last-child{border-bottom:none;}
.step-num{min-width:20px;height:20px;background:var(--blue-mid);color:white;
  border-radius:50%;display:flex;align-items:center;justify-content:center;
  font-size:.65rem;font-weight:700;flex-shrink:0;margin-top:2px;}
</style>
""", unsafe_allow_html=True)

st.markdown("""
<div class="asl-header">
  <span class="asl-header-icon">📧</span>
  <div>
    <p class="asl-header-title">Supplier Contact Finder</p>
    <p class="asl-header-sub">Add up to 50 suppliers and extract all contact emails in one run</p>
  </div>
</div>
""", unsafe_allow_html=True)

if not SELENIUM_OK:
    st.error(f"Could not import utils/selenium_suppliers.py: {SELENIUM_ERR}")

with st.expander("📌  Prerequisites — Chrome in debug mode", expanded=False):
    st.markdown("""
    <ul class="step-list">
      <li><span class="step-num">1</span>Run the PowerShell command below (same Chrome as Ariba — only once).</li>
      <li><span class="step-num">2</span>Log into internal platform in that Chrome window.</li>
      <li><span class="step-num">3</span>Come back here — Selenium auto-detects the platform tab.</li>
    </ul>""", unsafe_allow_html=True)
    st.code(
        r'Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" '
        r'-ArgumentList "--remote-debugging-port=9222","--user-data-dir=C:\ChromeDebug"',
        language="powershell"
    )

st.markdown("<div style='margin-bottom:1rem'></div>", unsafe_allow_html=True)

# ── Session state ─────────────────────────────────────────────────────────────
_DEFAULTS = {
    "asl_phase":         "idle",
    "asl_batch_results": [],
    "asl_email_results": [],
    "asl_logs_search":   [],
    "asl_logs_extract":  [],
    "asl_error":         "",
}
for k, v in _DEFAULTS.items():
    if k not in st.session_state:
        st.session_state[k] = v

# Número de filas en el formulario de entrada
if "asl_num_rows" not in st.session_state:
    st.session_state.asl_num_rows = 1

# ── Helpers ───────────────────────────────────────────────────────────────────
def _log_cls(l):
    if any(x in l for x in ("✅","🎯")): return "log-ok"
    if "❌" in l:                         return "log-err"
    if any(x in l for x in ("⚠️","📸")): return "log-warn"
    if any(x in l for x in ("🔄","🔍","📧","🔗","🔁","⏳")):
        return "log-info"
    return "log-plain"

def render_log(lines):
    body = "".join(f'<div class="{_log_cls(l)}">{l}</div>' for l in lines) \
           if lines else '<div class="log-plain">(empty)</div>'
    return f'<div class="log-box">{body}</div>'

def active_pill(txt):
    if txt == "Active":                           return '<span class="pill-active">✅ Active</span>'
    if txt in ("InActive","Inactive","INACTIVE"): return '<span class="pill-inactive">❌ InActive</span>'
    return f'<span class="pill-unknown">❓ {txt}</span>'

def status_label(s):
    icons = {"found":"✅ Found","multiple":"⚠️ Multiple",
             "not_found":"❌ Not found","error":"🔴 Error"}
    css   = {"found":"status-found","multiple":"status-multiple",
             "not_found":"status-not_found","error":"status-error"}
    return f'<span class="{css.get(s,"")}"> {icons.get(s,s)}</span>'

def render_batch_table(batch):
    rows = ""
    for br in batch:
        sel = br.get("selected") or {}
        rows += (
            f"<tr><td>{br['input_type']}</td>"
            f"<td><strong>{br['input_value']}</strong></td>"
            f"<td>{status_label(br['status'])}</td>"
            f"<td>{sel.get('name','—')}</td>"
            f"<td>{sel.get('asl_num','—')}</td>"
            f"<td>{sel.get('city','—')}</td>"
            f"<td>{sel.get('country','—')}</td>"
            f"<td>{sel.get('category','—')}</td>"
            f"<td>{active_pill(sel.get('active','Unknown')) if sel else '—'}</td></tr>"
        )
    return (
        '<table class="res-table"><thead><tr>'
        '<th>Type</th><th>Input</th><th>Status</th>'
        '<th>Name</th><th>Supplier#</th><th>City</th><th>Country</th>'
        '<th>Category</th><th>Active</th>'
        f'</tr></thead><tbody>{rows}</tbody></table>'
    )

def render_email_results(email_results):
    """Sin emoji ✉️ en las pills — el texto copiado queda limpio."""
    html = ""
    for er in email_results:
        emails = er.get("emails", [])
        # Email pills sin emoji para que el copy/paste sea limpio
        pills = "".join(
            f'<span class="email-pill">{e}</span>'
            for e in emails
        ) if emails else '<span class="no-email">No emails found</span>'
        html += (
            f'<div class="supplier-email-block">'
            f'<div class="supplier-email-title">🏢 {er["name"]}'
            f' &nbsp;·&nbsp; <span style="font-weight:400;color:#64748B;font-size:.8rem;">'
            f'Supplier# {er["asl_num"]}</span></div>{pills}</div>'
        )
    return html


def _drain(q, logs, holder):
    while not q.empty():
        try:
            msg = q.get_nowait()
            if isinstance(msg, dict): holder.update(msg)
            elif isinstance(msg, str): logs.append(msg)
        except Exception: break


def _run_in_thread(fn, live_ph, status_ph, status_text):
    """fn(cb) — cb NO debe acceder a session_state."""
    q = q_module.Queue(); logs = []; result = {}

    def _safe():
        try:
            fn(q.put)
        except Exception as exc:
            q.put(f"❌ Thread error: {exc}")
            q.put(f"❌ {traceback.format_exc()}")
            q.put({"error": f"Unexpected error: {exc}"})

    t = threading.Thread(target=_safe, daemon=True)
    t.start()
    with status_ph.container():
        st.info(status_text)
    while t.is_alive():
        _drain(q, logs, result)
        if logs:
            live_ph.markdown(
                f'<div class="log-live">🔄 {logs[-1]}</div>',
                unsafe_allow_html=True
            )
        time.sleep(0.25)
    t.join(); time.sleep(0.15); _drain(q, logs, result)
    live_ph.empty()
    return logs, result


def _get_entries():
    """
    Lee los valores actuales del formulario desde session_state.
    Cada fila tiene keys: asl_type_{i} y asl_val_{i}
    """
    entries = []
    for i in range(st.session_state.asl_num_rows):
        stype = st.session_state.get(f"asl_type_{i}", "ERP#")
        sval  = st.session_state.get(f"asl_val_{i}", "").strip()
        if sval:
            entries.append({"type": stype, "value": sval})
    return entries


def _delete_row(idx):
    """Elimina la fila idx desplazando las siguientes."""
    n = st.session_state.asl_num_rows
    for i in range(idx, n - 1):
        st.session_state[f"asl_type_{i}"] = st.session_state.get(f"asl_type_{i+1}", "ERP#")
        st.session_state[f"asl_val_{i}"]  = st.session_state.get(f"asl_val_{i+1}", "")
    # Limpiar la última fila
    st.session_state.pop(f"asl_type_{n-1}", None)
    st.session_state.pop(f"asl_val_{n-1}", None)
    st.session_state.asl_num_rows -= 1


# ══════════════════════════════════════════════════════════════════════════════
# IDLE — formulario de entrada
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.asl_phase == "idle":

    n = st.session_state.asl_num_rows

    # Cabecera de columnas
    h1, h2, h3 = st.columns([1, 3, 0.4])
    h1.markdown("<p style='font-size:.75rem;font-weight:700;color:#64748B;margin:0;text-transform:uppercase;letter-spacing:.8px;'>Search Type</p>", unsafe_allow_html=True)
    h2.markdown("<p style='font-size:.75rem;font-weight:700;color:#64748B;margin:0;text-transform:uppercase;letter-spacing:.8px;'>Value (ERP# or Supplier Name)</p>", unsafe_allow_html=True)

    # Filas de entrada
    # FIX: se usa solo key= en selectbox y text_input, SIN value=
    # Streamlit trackea el estado por key internamente — no hay bug de doble entrada
    for i in range(n):
        c1, c2, c3 = st.columns([1, 3, 0.4])
        with c1:
            # Inicializar key si no existe
            if f"asl_type_{i}" not in st.session_state:
                st.session_state[f"asl_type_{i}"] = "ERP#"
            st.selectbox(
                f"type_{i}", ["ERP#", "Name"],
                key=f"asl_type_{i}",
                label_visibility="collapsed"
            )
        with c2:
            if f"asl_val_{i}" not in st.session_state:
                st.session_state[f"asl_val_{i}"] = ""
            st.text_input(
                f"val_{i}",
                key=f"asl_val_{i}",
                label_visibility="collapsed",
                placeholder="e.g. 1000000001  or  SRO SUPPLIES"
            )
        with c3:
            if n > 1:
                if st.button("✕", key=f"del_{i}", help="Remove this row"):
                    _delete_row(i)
                    st.rerun()

    st.markdown("<div style='margin:.4rem 0'></div>", unsafe_allow_html=True)

    # Botones de control
    ca, cb, cc = st.columns([1, 1, 2])
    with ca:
        if st.button("＋  Add row", use_container_width=True,
                     disabled=n >= MAX_ROWS):
            st.session_state.asl_num_rows += 1
            st.rerun()
    with cb:
        if st.button("Clear all", use_container_width=True):
            for i in range(n):
                st.session_state.pop(f"asl_type_{i}", None)
                st.session_state.pop(f"asl_val_{i}", None)
            st.session_state.asl_num_rows = 1
            st.rerun()

    # Contador
    valid = len(_get_entries())
    st.markdown(
        f'<span class="counter-badge">◉ {valid} valid · {n}/{MAX_ROWS} rows</span>',
        unsafe_allow_html=True
    )
    if n >= MAX_ROWS:
        st.warning(f"Maximum of {MAX_ROWS} rows reached.")

    # Botón Run
    if st.button(
        f"▶  Run search  ({valid} entries)",
        use_container_width=True, type="primary",
        disabled=not SELENIUM_OK or valid == 0,
    ):
        st.session_state._asl_entries_to_run = _get_entries()
        st.session_state.asl_phase = "searching"
        st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# SEARCHING
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.asl_phase == "searching":
    status_ph = st.empty(); live_ph = st.empty()
    _entries  = st.session_state._asl_entries_to_run

    def _search_fn(cb):
        run_asl_search_batch(_entries, log_callback=cb)

    logs, result = _run_in_thread(
        _search_fn, live_ph, status_ph,
        f"Searching platform for {len(_entries)} entries..."
    )
    st.session_state.asl_logs_search = logs

    if "error" in result:
        st.session_state.asl_error = result["error"]
        st.session_state.asl_phase = "idle"
    else:
        st.session_state.asl_batch_results = result.get("batch_results", [])
        st.session_state.asl_phase = "results"
    st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# RESULTS
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.asl_phase == "results":
    batch = st.session_state.asl_batch_results

    if st.session_state.asl_error:
        st.error(f"❌ {st.session_state.asl_error}")
    else:
        found_n     = sum(1 for b in batch if b["status"] == "found")
        multiple_n  = sum(1 for b in batch if b["status"] == "multiple")
        not_found_n = sum(1 for b in batch if b["status"] == "not_found")

        c1, c2, c3 = st.columns(3)
        c1.metric("✅ Found (auto)", found_n)
        c2.metric("⚠️ Multiple matches", multiple_n)
        c3.metric("❌ Not found", not_found_n)

        st.markdown(render_batch_table(batch), unsafe_allow_html=True)
        st.markdown("<div style='margin:.5rem 0'></div>", unsafe_allow_html=True)

        for br in batch:
            if br["status"] == "multiple":
                st.warning(
                    f"⚠️ **{br['input_value']}** returned {len(br['results'])} results — "
                    "search manually in platform to confirm the correct supplier."
                )

        confirmed = [b for b in batch if b["status"] == "found"]
        if confirmed:
            if st.button(
                f"📧  Extract emails from {len(confirmed)} confirmed supplier(s)",
                use_container_width=True, type="primary", key="btn_extract_batch"
            ):
                st.session_state._asl_suppliers_to_extract = [
                    {
                        "asl_num":      b["selected"]["asl_num"],
                        "name":         b["selected"]["name"],
                        "search_type":  b["input_type"],
                        "search_value": b["input_value"],
                    }
                    for b in confirmed
                ]
                st.session_state.asl_phase = "extracting"
                st.rerun()
        else:
            st.info("No confirmed suppliers to extract emails from.")

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔄  New search", use_container_width=True):
            for k, v in _DEFAULTS.items():
                st.session_state[k] = v
            st.rerun()
    with col_b:
        with st.expander("📋 Search log", expanded=False):
            st.markdown(render_log(st.session_state.asl_logs_search), unsafe_allow_html=True)

# ══════════════════════════════════════════════════════════════════════════════
# EXTRACTING
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.asl_phase == "extracting":
    status_ph2 = st.empty(); live_ph2 = st.empty()
    _suppliers  = st.session_state._asl_suppliers_to_extract

    def _extract_fn(cb):
        run_asl_extract_emails_batch(_suppliers, log_callback=cb)

    logs2, result2 = _run_in_thread(
        _extract_fn, live_ph2, status_ph2,
        f"Extracting emails from {len(_suppliers)} supplier(s)..."
    )
    st.session_state.asl_logs_extract = logs2

    if "error" in result2:
        st.session_state.asl_error = result2["error"]
        st.session_state.asl_phase = "results"
    else:
        st.session_state.asl_email_results = result2.get("email_results", [])
        st.session_state.asl_phase = "emails"
    st.rerun()

# ══════════════════════════════════════════════════════════════════════════════
# EMAILS
# ══════════════════════════════════════════════════════════════════════════════
if st.session_state.asl_phase == "emails":
    email_results = st.session_state.asl_email_results
    total_emails  = sum(len(er.get("emails",[])) for er in email_results)

    st.success(f"✅ {total_emails} email(s) extracted from {len(email_results)} supplier(s)")
    st.markdown(render_email_results(email_results), unsafe_allow_html=True)

    all_emails = sorted({e for er in email_results for e in er.get("emails",[])})
    if all_emails:
        st.markdown("**📋 All emails — copy ready:**")
        st.text_area(
            "", value="\n".join(all_emails),
            height=min(150, 28*len(all_emails)+20),
            label_visibility="collapsed",
            help="Ctrl+A then Ctrl+C "
        )

    col_a, col_b = st.columns(2)
    with col_a:
        if st.button("🔄  New search", use_container_width=True):
            for k, v in _DEFAULTS.items():
                st.session_state[k] = v
            st.rerun()
    with col_b:
        with st.expander("📋 Extraction log", expanded=False):
            st.markdown(render_log(st.session_state.asl_logs_extract), unsafe_allow_html=True)