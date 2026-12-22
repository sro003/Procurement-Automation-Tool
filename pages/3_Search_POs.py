import streamlit as st
import threading
import queue as q_module
import re
import pandas as pd
import io

try:
    from utils.selenium_lookup import run_lookup
    SELENIUM_DISPONIBLE = True
except ImportError:
    SELENIUM_DISPONIBLE = False

# ─── Estilos ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
.page-eyebrow { font-size:0.72rem; font-weight:700; letter-spacing:1.5px; text-transform:uppercase; color:#0000CC; margin-bottom:0.3rem; }
.page-title { font-size:1.9rem; font-weight:700; color:#111827; margin:0 0 0.3rem 0; line-height:1.15; }
.page-subtitle { color:#6B7280; font-size:0.9rem; margin:0 0 1.8rem 0; line-height:1.5; }
.section-card { background:white; border:1px solid rgba(0,0,255,0.11); border-radius:12px; padding:1.5rem 1.6rem; margin-bottom:1.2rem; box-shadow:0 1px 8px rgba(0,0,255,0.04); }
.section-label { font-size:0.72rem; font-weight:700; letter-spacing:1.2px; text-transform:uppercase; color:#0000CC; margin:0 0 0.9rem 0; padding-bottom:0.55rem; border-bottom:1px solid rgba(0,0,255,0.08); }
.counter-badge { display:inline-flex; align-items:center; gap:0.4rem; background:rgba(0,0,255,0.06); border:1px solid rgba(0,0,255,0.15); border-radius:99px; padding:0.2rem 0.75rem; font-size:0.8rem; font-weight:600; color:#0000CC; margin-top:0.5rem; }
.counter-badge.at-limit { background:#FEF3C7; border-color:#FCD34D; color:#92400E; }
.log-label { font-size:0.72rem; font-weight:700; letter-spacing:1.2px; text-transform:uppercase; color:#6B7280; margin-bottom:0.5rem; }
.log-box { background:#080B1A; border-radius:10px; padding:1.1rem 1.3rem; font-family:'Courier New',Consolas,monospace; font-size:0.815rem; color:#A8B4D8; min-height:260px; max-height:340px; overflow-y:auto; line-height:1.65; border:1px solid rgba(0,0,255,0.18); }
.log-box .l-ok { color:#4ADE80; }
.log-box .l-warn { color:#FCD34D; }
.log-box .l-error { color:#F87171; }
.log-box .l-info { color:#60A5FA; }
.log-box .l-base { color:#A8B4D8; }
.log-empty { color:#3D4166; font-style:italic; font-size:0.8rem; }
.step-list { list-style:none; padding:0; margin:0.5rem 0 0 0; }
.step-list li { display:flex; align-items:flex-start; gap:0.6rem; padding:0.35rem 0; font-size:0.875rem; color:#374151; border-bottom:1px solid rgba(0,0,255,0.05); }
.step-list li:last-child { border-bottom:none; }
.step-num { min-width:22px; height:22px; background:#0000FF; color:white; border-radius:50%; display:flex; align-items:center; justify-content:center; font-size:0.7rem; font-weight:700; flex-shrink:0; margin-top:1px; }
</style>
""", unsafe_allow_html=True)

# ─── Encabezado ───────────────────────────────────────────────────────────────
st.markdown(
    '<div class="page-eyebrow">Procurement Intelligence</div>'
    '<h1 class="page-title">Search POs</h1>'
    '<p class="page-subtitle">Search PRs in Ariba and extract the associated PO number and creation date — supports up to 100 tickets per run.</p>',
    unsafe_allow_html=True
)

if not SELENIUM_DISPONIBLE:
    st.error("⚠️ `utils/selenium_lookup.py` not found. Check the project structure.", icon="🚫")

# ─── Prerequisito ─────────────────────────────────────────────────────────────
with st.expander("📌  Before you start — read this", expanded=False):
    st.markdown(
        '<ul class="step-list">'
        '<li><span class="step-num">1</span>Open Windows PowerShell and run the command below to launch Chrome with remote debugging enabled.</li>'
        '<li><span class="step-num">2</span>In the Chrome window that opens, log in to your SAP Ariba portal and navigate to the PR search page (ID field).</li>'
        '<li><span class="step-num">3</span>Come back here, <strong>paste your PR numbers</strong> in the box and click <em>Run lookup</em>.</li>'
        '</ul>',
        unsafe_allow_html=True
    )
    st.code(
        r'Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList "--remote-debugging-port=9222 --user-data-dir=C:\ChromeDebug"',
        language="powershell"
    )

st.markdown("<div style='margin-bottom:1rem'></div>", unsafe_allow_html=True)

# ─── Layout ───────────────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1.15], gap="large")

with col_left:
    st.markdown('<div class="section-card"><p class="section-label">📦 PR numbers</p>', unsafe_allow_html=True)
    st.caption("Paste up to **100** PR numbers. Separate them with commas, spaces, or line breaks.")

    numeros_raw = st.text_area(
        "PR numbers",
        value="",
        height=260,
        placeholder="PR0000001\nPR0000002\nPR0000003",
        label_visibility="collapsed"
    )

    tokens = re.split(r'[\s,;\t]+', numeros_raw.strip())
    numeros_parsed = [t.strip() for t in tokens if t.strip()]

    truncated = False
    if len(numeros_parsed) > 100:
        numeros_parsed = numeros_parsed[:100]
        truncated = True

    badge_class = "counter-badge at-limit" if len(numeros_parsed) >= 100 else "counter-badge"
    badge_icon  = "⚠️" if len(numeros_parsed) >= 100 else "✅" if numeros_parsed else "○"
    st.markdown(
        f'<div class="{badge_class}">{badge_icon} {len(numeros_parsed)} / 100 tickets detected</div>',
        unsafe_allow_html=True
    )
    if truncated:
        st.warning("Only the first 100 numbers will be processed.", icon="⚠️")

    st.markdown("</div>", unsafe_allow_html=True)

    run_btn = st.button(
        "🔍  Run lookup",
        use_container_width=True,
        type="primary",
        disabled=not SELENIUM_DISPONIBLE
    )

with col_right:
    st.markdown('<p class="log-label">📡  Execution console</p>', unsafe_allow_html=True)
    log_placeholder = st.empty()

# ─── Área de resultados (debajo de las columnas) ──────────────────────────────
result_placeholder = st.empty()


# ─── Helpers ──────────────────────────────────────────────────────────────────
def render_log(lines):
    if not lines:
        return '<div class="log-box"><span class="log-empty">Waiting for execution…</span></div>'
    html = '<div class="log-box">'
    for line in lines:
        if "✅" in line or "Processed" in line:
            css = "l-ok"
        elif "⚠️" in line or "not found" in line.lower():
            css = "l-warn"
        elif "❌" in line or "error" in line.lower():
            css = "l-error"
        elif any(k in line for k in ["📋","🔄","🔢","Orders","PO:"]):
            css = "l-info"
        else:
            css = "l-base"
        safe = line.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        html += f'<div class="{css}">{safe}</div>'
    html += '</div>'
    return html


def build_dataframe(res):
    datos  = res.get("datos", {})
    ok     = res.get("ok", [])
    errors = res.get("error", [])
    rows   = []
    for pr in ok:
        d = datos.get(pr, {"po": "—", "date": "—"})
        rows.append({"PR Number": pr, "PO Number": d["po"], "Date Created": d["date"]})
    for pr in errors:
        rows.append({"PR Number": pr, "PO Number": "ERROR", "Date Created": "—"})
    return pd.DataFrame(rows)


def render_results(res, placeholder):
    """Renderiza la tabla de resultados en el placeholder dado.
    Durante la ejecución (partial=True) muestra solo la tabla.
    Al finalizar (partial=False) añade los botones de descarga."""
    if not res:
        return
    df = build_dataframe(res)
    if df.empty:
        return

    is_partial = res.get("_partial", False)
    label = "📊 Extracted data — updating in real time…" if is_partial \
            else "📊 Extracted data — select cells to copy, or download as CSV/Excel"

    with placeholder.container():
        st.markdown("---")
        st.markdown(f"**{label}**")
        st.dataframe(df, use_container_width=True, hide_index=True)

        if not is_partial:
            col_csv, col_xlsx, _ = st.columns([1, 1, 2])
            with col_csv:
                st.download_button(
                    "⬇️ Download CSV",
                    data=df.to_csv(index=False).encode("utf-8"),
                    file_name="po_lookup.csv",
                    mime="text/csv",
                    use_container_width=True
                )
            with col_xlsx:
                buf = io.BytesIO()
                with pd.ExcelWriter(buf, engine="openpyxl") as writer:
                    df.to_excel(writer, index=False, sheet_name="PO Lookup")
                st.download_button(
                    "⬇️ Download Excel",
                    data=buf.getvalue(),
                    file_name="po_lookup.xlsx",
                    mime="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    use_container_width=True
                )


# ─── Session state ────────────────────────────────────────────────────────────
if "lk_log_lines" not in st.session_state:
    st.session_state.lk_log_lines = []
if "lk_resultados" not in st.session_state:
    st.session_state.lk_resultados = None

log_placeholder.markdown(render_log(st.session_state.lk_log_lines), unsafe_allow_html=True)

# Mostrar resultados persistidos entre reruns
if st.session_state.lk_resultados:
    render_results(st.session_state.lk_resultados, result_placeholder)


# ─── Ejecución ────────────────────────────────────────────────────────────────
if run_btn:
    if not numeros_parsed:
        st.error("Enter at least one PR number.", icon="🚫")
    else:
        st.session_state.lk_log_lines  = []
        st.session_state.lk_resultados = None
        log_placeholder.markdown(render_log([]), unsafe_allow_html=True)
        result_placeholder.empty()

        log_q = q_module.Queue()

        def ejecutar():
            run_lookup(numeros=numeros_parsed, log_callback=log_q.put)
            log_q.put("__DONE__")

        threading.Thread(target=ejecutar, daemon=True).start()

        with st.spinner("Running on Chrome…"):
            while True:
                try:
                    msg = log_q.get(timeout=0.3)
                    if msg == "__DONE__":
                        break
                    if isinstance(msg, dict):
                        # Actualizar tabla en tiempo real con cada PR completado
                        st.session_state.lk_resultados = msg
                        render_results(msg, result_placeholder)
                    else:
                        st.session_state.lk_log_lines.append(str(msg))
                        log_placeholder.markdown(
                            render_log(st.session_state.lk_log_lines),
                            unsafe_allow_html=True
                        )
                except q_module.Empty:
                    continue

        log_placeholder.markdown(render_log(st.session_state.lk_log_lines), unsafe_allow_html=True)

        if st.session_state.lk_resultados:
            ok_count  = len(st.session_state.lk_resultados.get("ok", []))
            err_count = len(st.session_state.lk_resultados.get("error", []))
            if ok_count and not err_count:
                st.success(f"✅ Lookup completed — {ok_count} PR(s) processed.")
            elif ok_count:
                st.warning(f"⚠️ {ok_count} processed, {err_count} with errors.")
            else:
                st.error("❌ No PRs were processed. Check the console for details.")

