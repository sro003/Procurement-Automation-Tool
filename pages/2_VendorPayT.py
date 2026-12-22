import streamlit as st
import threading
import queue as q_module

try:
    from utils.sap_vendor import run_vendor_lookup
    SAP_DISPONIBLE = True
except ImportError:
    SAP_DISPONIBLE = False


# ─── Estilos ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Outfit:wght@300;400;500;600;700;800&display=swap');

html, body, [class*="css"] {
    font-family: 'Outfit', sans-serif;
}

/* ── Logo corner ── */
.app-logo-corner {
    position: fixed;
    top: 14px;
    right: 18px;
    z-index: 9999;
    background: white;
    border-radius: 8px;
    padding: 5px 10px;
    box-shadow: 0 2px 12px rgba(0,0,255,0.12);
    border: 1px solid rgba(0,0,255,0.08);
}
.app-logo-corner img { height: 28px; display: block; }

/* ── Hero ── */
.vpt-hero {
    background: #0000FF;
    border-radius: 14px;
    padding: 2.4rem 2.6rem 2.1rem;
    margin-bottom: 2rem;
    position: relative;
    overflow: hidden;
}
.vpt-hero::before {
    content: '';
    position: absolute; right: -40px; top: -40px;
    width: 220px; height: 220px; border-radius: 50%;
    background: rgba(255,255,255,0.04);
}
.vpt-hero::after {
    content: 'ME2L';
    position: absolute; right: 2.2rem; bottom: 1rem;
    font-family: 'Outfit', sans-serif;
    font-size: 4.5rem; font-weight: 800;
    color: rgba(255,255,255,0.07);
    letter-spacing: 2px; pointer-events: none; user-select: none;
}
.vpt-tag {
    display: inline-block;
    background: rgba(255,255,255,0.15);
    border: 1px solid rgba(255,255,255,0.3);
    border-radius: 4px;
    padding: 0.18rem 0.7rem;
    font-size: 0.75rem; font-weight: 500;
    letter-spacing: 0.3px;
    color: rgba(255,255,255,0.85); margin-bottom: 0.8rem;
}
.vpt-title {
    font-family: 'Outfit', sans-serif;
    font-size: 2rem; font-weight: 700;
    color: #fff; margin: 0 0 0.3rem;
    letter-spacing: -0.5px;
}
.vpt-sub {
    font-size: 0.9rem; color: rgba(255,255,255,0.65);
    margin: 0; font-weight: 300;
}

/* ── Form card ── */
.form-card {
    background: #fff;
    border: 1px solid #E8E8F0;
    border-radius: 12px;
    padding: 1.6rem 1.8rem 1.4rem;
    box-shadow: 0 2px 16px rgba(0,0,255,0.05);
}
.form-card-title {
    font-family: 'Outfit', sans-serif;
    font-size: 1rem; font-weight: 600;
    color: #111; margin: 0 0 1.2rem;
    padding-bottom: 0.7rem;
    border-bottom: 2px solid #0000FF;
    display: inline-block;
}

/* ── Org chip ── */
.org-chip {
    display: inline-flex; align-items: center; gap: 0.5rem;
    background: #F0F0FF; border-left: 3px solid #0000FF;
    border-radius: 0 6px 6px 0;
    padding: 0.45rem 1rem;
    font-size: 0.82rem; color: #222;
    margin-bottom: 1.3rem;
}
.org-chip strong { font-weight: 700; color: #0000FF; }
.org-chip span   { color: #9CA3AF; font-size: 0.76rem; }

/* ── Row badge ── */
.row-badge {
    display: inline-flex; align-items: center; gap: 0.35rem;
    border-radius: 4px; padding: 0.2rem 0.65rem;
    font-size: 0.74rem; font-weight: 600;
    letter-spacing: 0.3px;
}
.row-badge.normal { background: #F0F0FF; color: #0000CC; }
.row-badge.limit  { background: #FEF3C7; color: #92400E; }

/* ── Results card ── */
.res-card {
    background: #fff;
    border: 1px solid #E8E8F0;
    border-radius: 12px;
    overflow: hidden;
    box-shadow: 0 2px 16px rgba(0,0,255,0.05);
    animation: fadeUp 0.35s ease both;
}
@keyframes fadeUp {
    from { opacity:0; transform:translateY(10px); }
    to   { opacity:1; transform:translateY(0); }
}
.res-header {
    background: #0000FF; color: #fff;
    padding: 0.75rem 1.4rem;
    display: flex; align-items: center; justify-content: space-between;
}
.res-header-title {
    font-family: 'Outfit', sans-serif;
    font-size: 0.88rem; font-weight: 600;
    letter-spacing: 0.2px;
}
.res-header-count {
    font-size: 0.74rem;
    background: rgba(255,255,255,0.2);
    border-radius: 4px; padding: 0.12rem 0.65rem; font-weight: 500;
}
.res-table { width:100%; border-collapse:collapse; font-size:0.84rem; }
.res-table th {
    background: #F8F8FC; color: #6B7280;
    padding: 0.6rem 1rem; font-size: 0.75rem; font-weight: 600;
    letter-spacing: 0.2px; text-align: left;
    border-bottom: 1px solid #EBEBF5;
    font-family: 'Outfit', sans-serif;
}
.res-table td {
    padding: 0.75rem 1rem; color: #374151;
    border-bottom: 1px solid #F5F5FB; vertical-align: middle;
}
.res-table tr:last-child td { border-bottom:none; }
.res-table tbody tr:hover td { background: #F8F8FF; }
.res-table td.num   { color: #D1D5DB; font-size: 0.7rem; font-weight: 600; width: 28px; }
.res-table td.vndr  { font-weight: 600; color: #111; font-family: 'Outfit', sans-serif; font-size: 0.88rem; }
.res-table td.terms { font-family: 'Outfit', monospace; color: #0000FF; font-weight: 700; font-size: 0.92rem; }

.pill-ok   { display:inline-block;background:#ECFDF5;color:#065F46;border-radius:4px;padding:0.15rem 0.6rem;font-size:0.7rem;font-weight:700;letter-spacing:0.5px; }
.pill-err  { display:inline-block;background:#FEF2F2;color:#991B1B;border-radius:4px;padding:0.15rem 0.6rem;font-size:0.7rem;font-weight:700;letter-spacing:0.5px; }
.pill-warn { display:inline-block;background:#FFFBEB;color:#92400E;border-radius:4px;padding:0.15rem 0.6rem;font-size:0.7rem;font-weight:700;letter-spacing:0.5px; }

/* ── Summary bar ── */
.summary-bar {
    display: flex; border-top: 1px solid #EBEBF5;
}
.summary-item {
    flex: 1; padding: 0.7rem 1rem; text-align: center;
    background: #FAFAFD; border-right: 1px solid #EBEBF5;
}
.summary-item:last-child { border-right: none; }
.summary-item .s-num {
    font-family: 'Outfit', sans-serif;
    font-size: 1.3rem; font-weight: 700; display: block; letter-spacing: -0.5px;
}
.summary-item .s-lbl {
    color: #9CA3AF; font-size: 0.7rem;
    letter-spacing: 0.3px; font-weight: 400;
}
.summary-item.ok  .s-num { color: #059669; }
.summary-item.err .s-num { color: #DC2626; }
.summary-item.tot .s-num { color: #0000FF; }

/* ── Inputs ── */
div[data-testid="stTextInput"] input {
    border-radius: 8px !important;
    border-color: #E0E0EE !important;
    font-family: 'Outfit', sans-serif !important;
    font-size: 0.9rem !important;
    transition: border-color 0.15s, box-shadow 0.15s !important;
}
div[data-testid="stTextInput"] input:focus {
    border-color: #0000FF !important;
    box-shadow: 0 0 0 3px rgba(0,0,255,0.1) !important;
}
div[data-testid="stTextInput"] label {
    font-family: 'Outfit', sans-serif !important;
    font-size: 0.8rem !important; font-weight: 500 !important;
    letter-spacing: 0.1px !important;
    color: #6B7280 !important;
}

/* ── Run button override ── */
.stButton > button[kind="primary"] {
    font-family: 'Outfit', sans-serif !important;
    letter-spacing: 0.3px !important;
    font-size: 0.92rem !important;
    font-weight: 600 !important;
    border-radius: 8px !important;
}
</style>
""", unsafe_allow_html=True)


# ─── Logo en esquina superior derecha ─────────────────────────────────────────
st.markdown(
    f'''''',
    unsafe_allow_html=True
)


# ─── Helper: tabla de resultados ──────────────────────────────────────────────
def build_results_html(resultados):
    rows = ""
    ok_n = err_n = warn_n = 0
    for idx, r in enumerate(resultados, 1):
        if r.get("error"):
            err_n += 1
            pill   = '<span class="pill-err">&#x2715; ERROR</span>'
            nombre = f'<span style="color:#9CA3AF;font-size:0.78rem">{r["error"][:42]}…</span>'
            terms  = "—"
        elif not r.get("vendor_name"):
            warn_n += 1
            pill   = '<span class="pill-warn">&#x26A0; PARTIAL</span>'
            nombre = '<span style="color:#9CA3AF;font-style:italic">not found</span>'
            terms  = r.get("payt_terms") or "—"
        else:
            ok_n  += 1
            pill   = '<span class="pill-ok">&#x2713; OK</span>'
            nombre = r.get("vendor_name", "")
            terms  = r.get("payt_terms") or "—"

        rows += (
            f'<tr>'
            f'<td class="num">{idx}</td>'
            f'<td class="vndr">{r["vendor_no"]}</td>'
            f'<td>{r["company_code"]}</td>'
            f'<td>{nombre}</td>'
            f'<td class="terms">{terms}</td>'
            f'<td>{pill}</td>'
            f'</tr>'
        )

    total = len(resultados)
    return (
        '<div class="res-card">'
        '<div class="res-header">'
        f'<span class="res-header-title">Results</span>'
        f'<span class="res-header-count">{total} vendor{"s" if total != 1 else ""}</span>'
        '</div>'
        '<table class="res-table"><thead><tr>'
        '<th>#</th><th>Vendor No</th><th>Comp.</th>'
        '<th>Vendor Name</th><th>Payt Terms</th><th>Status</th>'
        f'</tr></thead><tbody>{rows}</tbody></table>'
        '<div class="summary-bar">'
        f'<div class="summary-item tot"><span class="s-num">{total}</span><span class="s-lbl">Total</span></div>'
        f'<div class="summary-item ok"><span class="s-num">{ok_n}</span><span class="s-lbl">OK</span></div>'
        f'<div class="summary-item err"><span class="s-num">{err_n + warn_n}</span><span class="s-lbl">Issues</span></div>'
        '</div>'
        '</div>'
    )


# ─── Hero ─────────────────────────────────────────────────────────────────────
st.markdown("""
<div class="vpt-hero">
<div class="vpt-tag">SAP &nbsp;·&nbsp; ME2L</div>
<div class="vpt-title">Vendor Payment Terms</div>
<p class="vpt-sub">Retrieve vendor name &amp; payment terms directly from SAP — up to 10 vendors per run.</p>
</div>
""", unsafe_allow_html=True)

if not SAP_DISPONIBLE:
    st.error("⚠️ `utils/sap_vendor.py` not found. Check the project folder structure.", icon="🚫")

# ─── Session state ────────────────────────────────────────────────────────────
if "vendor_rows"    not in st.session_state:
    st.session_state.vendor_rows    = [{"vendor_no": "", "company_code": ""}]
if "sap_resultados" not in st.session_state:
    st.session_state.sap_resultados = None

def add_row():
    if len(st.session_state.vendor_rows) < 10:
        st.session_state.vendor_rows.append({"vendor_no": "", "company_code": ""})

def remove_row(idx):
    if len(st.session_state.vendor_rows) > 1:
        st.session_state.vendor_rows.pop(idx)

# ─── Layout ───────────────────────────────────────────────────────────────────
col_form, col_res = st.columns([1, 1.3], gap="large")

# ── Formulario ────────────────────────────────────────────────────────────────
with col_form:
    st.markdown('<div class="form-card">', unsafe_allow_html=True)
    st.markdown('<div class="form-card-title">Search vendors</div>', unsafe_allow_html=True)
    st.markdown('<div class="org-chip">Purchasing Org &nbsp;<strong>0000</strong>&nbsp;<span>fixed</span></div>', unsafe_allow_html=True)

    filas_validas = []
    for i, row in enumerate(st.session_state.vendor_rows):
        ca, cb, cc = st.columns([2.3, 1.8, 0.45])
        with ca:
            vno = st.text_input(
                "Vendor No", value=row["vendor_no"], key=f"vno_{i}",
                placeholder="1000000002",
                label_visibility="visible" if i == 0 else "collapsed"
            )
        with cb:
            ccode = st.text_input(
                "Company Code", value=row["company_code"], key=f"ccode_{i}",
                placeholder="CO01",
                label_visibility="visible" if i == 0 else "collapsed"
            )
        with cc:
            if i == 0:
                st.markdown("<div style='height:1.75rem'></div>", unsafe_allow_html=True)
            if st.button("✕", key=f"del_{i}", use_container_width=True, help="Remove row"):
                remove_row(i)
                st.rerun()

        st.session_state.vendor_rows[i]["vendor_no"]    = vno
        st.session_state.vendor_rows[i]["company_code"] = ccode
        if vno.strip() and ccode.strip():
            filas_validas.append({"vendor_no": vno.strip(), "company_code": ccode.strip()})

    n_rows  = len(st.session_state.vendor_rows)
    bdg_cls = "row-badge limit" if n_rows >= 10 else "row-badge normal"
    bdg_ico = "⚠️" if n_rows >= 10 else ("✅" if filas_validas else "○")
    st.markdown(f'<div class="{bdg_cls}">{bdg_ico} {len(filas_validas)} valid · {n_rows}/10 rows</div>', unsafe_allow_html=True)
    st.markdown("<div style='height:0.6rem'></div>", unsafe_allow_html=True)

    if n_rows < 10:
        st.button("＋  Add vendor", on_click=add_row)

    st.markdown("</div>", unsafe_allow_html=True)
    st.markdown("<div style='height:0.8rem'></div>", unsafe_allow_html=True)

    run_btn = st.button("▶  Run lookup", use_container_width=True,
                        type="primary", disabled=not SAP_DISPONIBLE)

# ── Resultados ────────────────────────────────────────────────────────────────
with col_res:
    result_ph = st.empty()
    if st.session_state.sap_resultados:
        result_ph.markdown(build_results_html(st.session_state.sap_resultados), unsafe_allow_html=True)

# ─── Ejecución ────────────────────────────────────────────────────────────────
if run_btn:
    if not filas_validas:
        st.toast("Add at least one complete vendor row first.", icon="⚠️")
    else:
        st.session_state.sap_resultados = None
        result_ph.empty()

        log_q = q_module.Queue()

        def ejecutar():
            run_vendor_lookup(filas=filas_validas, log_callback=log_q.put)
            log_q.put("__DONE__")

        threading.Thread(target=ejecutar, daemon=True).start()

        sap_connected      = False
        resultados_finales = None
        vendors_done       = set()

        with st.status("Connecting to SAP…", expanded=False) as status_box:
            while True:
                try:
                    msg = log_q.get(timeout=0.4)
                    if msg == "__DONE__":
                        break
                    if isinstance(msg, list):
                        resultados_finales = msg
                        continue
                    msg_str = str(msg)

                    if not sap_connected and any(k in msg_str for k in ["Connected", "Conectado"]):
                        sap_connected = True
                        st.toast("Connected to SAP", icon="🔗")
                        status_box.update(label=f"Processing {len(filas_validas)} vendor(s)…")

                    if any(k in msg_str for k in ["Payment Terms", "Vendor Name"]):
                        for fila in filas_validas:
                            vn = fila["vendor_no"]
                            if vn in msg_str and vn not in vendors_done:
                                vendors_done.add(vn)
                                st.toast(f"Vendor {vn} done", icon="📋")

                    if "[ERROR]" in msg_str:
                        st.toast(msg_str[:55], icon="❌")

                except q_module.Empty:
                    continue

            status_box.update(label="Done ✓", state="complete")

        if resultados_finales is not None:
            st.session_state.sap_resultados = resultados_finales
            ok_c  = sum(1 for r in resultados_finales if not r.get("error") and r.get("vendor_name"))
            err_c = len(resultados_finales) - ok_c

            result_ph.markdown(build_results_html(resultados_finales), unsafe_allow_html=True)

            if err_c == 0:
                st.toast(f"{ok_c} vendor(s) retrieved successfully!", icon="🎉")
            else:
                st.toast(f"{ok_c} OK · {err_c} with issues. Check the table.", icon="⚠️")
        else:
            st.toast("No results returned. Is SAP open and scripting enabled?", icon="❌")