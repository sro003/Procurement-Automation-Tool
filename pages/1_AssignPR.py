import streamlit as st
import threading
import queue as q_module
import re
import base64

# ─── Importar lógica Selenium ─────────────────────────────────────────────────
try:
    from utils.selenium_ariba import run_asignacion
    SELENIUM_DISPONIBLE = True
except ImportError:
    SELENIUM_DISPONIBLE = False


# ─── Estilos ──────────────────────────────────────────────────────────────────
st.markdown("""
<style>
@import url('https://fonts.googleapis.com/css2?family=Inter:wght@300;400;500;600;700&display=swap');

html, body, [class*="css"], .stApp {
    font-family: 'Inter', -apple-system, BlinkMacSystemFont, sans-serif;
}

/* ── Logo header bar ── */
.app-header {
    display: flex;
    align-items: center;
    justify-content: space-between;
    padding: 0.6rem 0 1.2rem 0;
    border-bottom: 2px solid #0000CC;
    margin-bottom: 1.4rem;
}
.app-logo-wrap img {
    height: 36px;
    width: auto;
    display: block;
}
.app-app-label {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #0000CC;
    text-align: right;
}

/* ── Encabezado ── */
.page-eyebrow {
    font-size: 0.7rem;
    font-weight: 700;
    letter-spacing: 2px;
    text-transform: uppercase;
    color: #0000CC;
    margin-bottom: 0.25rem;
}
.page-title {
    font-size: 1.85rem;
    font-weight: 700;
    color: #0F172A;
    margin: 0 0 0.25rem 0;
    line-height: 1.15;
    letter-spacing: -0.02em;
}
.page-subtitle {
    color: #64748B;
    font-size: 0.88rem;
    margin: 0 0 1.6rem 0;
    line-height: 1.55;
}

/* ── Cards ── */
.section-card {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 1.4rem 1.5rem;
    margin-bottom: 1rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
}
.section-label {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #0000CC;
    margin: 0 0 0.85rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #EEF2FF;
}

/* ── Warning ── */
.warning-box {
    background: #FFFBEB;
    border: 1px solid #FDE68A;
    border-left: 3px solid #F59E0B;
    border-radius: 8px;
    padding: 0.65rem 0.9rem;
    font-size: 0.82rem;
    color: #78350F;
    margin-bottom: 0.9rem;
    line-height: 1.5;
}

/* ── Counter badge ── */
.counter-badge {
    display: inline-flex;
    align-items: center;
    gap: 0.35rem;
    background: #EEF2FF;
    border: 1px solid #C7D2FE;
    border-radius: 99px;
    padding: 0.18rem 0.7rem;
    font-size: 0.78rem;
    font-weight: 600;
    color: #0000CC;
    margin-top: 0.45rem;
}
.counter-badge.at-limit {
    background: #FEF3C7;
    border-color: #FCD34D;
    color: #92400E;
}

/* ── Status panel ── */
.status-panel {
    background: white;
    border: 1px solid #E2E8F0;
    border-radius: 14px;
    padding: 1.4rem 1.5rem;
    box-shadow: 0 1px 6px rgba(0,0,0,0.04);
    min-height: 320px;
}
.status-panel-label {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #64748B;
    margin: 0 0 1rem 0;
    padding-bottom: 0.5rem;
    border-bottom: 1px solid #F1F5F9;
}
.status-empty {
    color: #94A3B8;
    font-size: 0.85rem;
    font-style: italic;
    padding: 2rem 0;
    text-align: center;
}

/* ── Status items ── */
.status-item {
    display: flex;
    align-items: flex-start;
    gap: 0.75rem;
    padding: 0.65rem 0.85rem;
    border-radius: 10px;
    margin-bottom: 0.45rem;
    font-size: 0.875rem;
    line-height: 1.4;
}
.status-item.ok      { background: #F0FDF4; color: #14532D; }
.status-item.warn    { background: #FFFBEB; color: #78350F; }
.status-item.error   { background: #FEF2F2; color: #7F1D1D; }
.status-item.info    { background: #EFF6FF; color: #1E3A5F; }
.status-item.running { background: #F5F3FF; color: #2E1065; }

.status-icon {
    font-size: 1rem;
    flex-shrink: 0;
    margin-top: 1px;
}

/* ── Progress bar ── */
.progress-wrap { margin: 0.75rem 0 1rem 0; }
.progress-label {
    font-size: 0.75rem;
    color: #64748B;
    margin-bottom: 0.3rem;
    font-weight: 500;
}
.progress-bar-bg {
    background: #E2E8F0;
    border-radius: 99px;
    height: 6px;
    overflow: hidden;
}
.progress-bar-fill {
    height: 6px;
    border-radius: 99px;
    background: linear-gradient(90deg, #0000CC, #4F46E5);
    transition: width 0.4s ease;
}

/* ── Summary pills ── */
.results-wrap { margin-top: 1.1rem; }
.results-title {
    font-size: 0.68rem;
    font-weight: 700;
    letter-spacing: 1.5px;
    text-transform: uppercase;
    color: #64748B;
    margin-bottom: 0.55rem;
    padding-top: 0.75rem;
    border-top: 1px solid #F1F5F9;
}
.pill {
    display: inline-flex;
    align-items: center;
    gap: 0.3rem;
    border-radius: 8px;
    padding: 0.28rem 0.75rem;
    font-size: 0.78rem;
    font-weight: 600;
    margin: 0.2rem 0.2rem 0.2rem 0;
}
.pill-ok    { background: #DCFCE7; color: #14532D; border: 1px solid #BBF7D0; }
.pill-warn  { background: #FEF3C7; color: #92400E; border: 1px solid #FDE68A; }
.pill-empty { background: #F1F5F9; color: #475569; border: 1px solid #E2E8F0; }
.pill-error { background: #FEE2E2; color: #991B1B; border: 1px solid #FECACA; }

/* ── Steps list ── */
.step-list { list-style: none; padding: 0; margin: 0.5rem 0 0 0; }
.step-list li {
    display: flex; align-items: flex-start;
    gap: 0.6rem; padding: 0.35rem 0;
    font-size: 0.875rem; color: #374151;
    border-bottom: 1px solid #F1F5F9;
}
.step-list li:last-child { border-bottom: none; }
.step-num {
    min-width: 20px; height: 20px;
    background: #0000FF; color: white;
    border-radius: 50%;
    display: flex; align-items: center; justify-content: center;
    font-size: 0.65rem; font-weight: 700;
    flex-shrink: 0; margin-top: 2px;
}
</style>
""", unsafe_allow_html=True)

# ─── Header  ──────────────────────────────────────────────────────
st.markdown(f"""
<div class="app-header">
    <div class="app-app-label">Queue Management Tool</div>
</div>
""", unsafe_allow_html=True)

# ─── Encabezado ───────────────────────────────────────────────────────────────
st.markdown("""
<h1 class="page-title">Massive PRs Assignment</h1>
<p class="page-subtitle">Assign PRs to a buyer in the selected Ariba scope — supports up to 100 tickets per run.</p>
""", unsafe_allow_html=True)

if not SELENIUM_DISPONIBLE:
    st.error("⚠️ `utils/selenium_ariba.py` not found. Check the project structure.", icon="🚫")

# ─── Prerequisito ─────────────────────────────────────────────────────────────
with st.expander("📌  Before you start — open Chrome in debug mode", expanded=False):
    st.markdown("""
    <ul class="step-list">
        <li><span class="step-num">1</span>Run the command below to open Chrome with remote debugging enabled.</li>
        <li><span class="step-num">2</span>Log in manually to your SAP Ariba portal in that Chrome window.</li>
        <li><span class="step-num">3</span>Come back here and run the tool — Selenium will attach to that session.</li>
    </ul>
    """, unsafe_allow_html=True)
    st.code(
        r'Start-Process "C:\Program Files\Google\Chrome\Application\chrome.exe" -ArgumentList "--remote-debugging-port=9222 --user-data-dir=C:\ChromeDebug"',
        language="bash"
    )

st.markdown("<div style='margin-bottom:1rem'></div>", unsafe_allow_html=True)

# ─── Layout principal ─────────────────────────────────────────────────────────
col_left, col_right = st.columns([1, 1.15], gap="large")

# ══════════════════════════════════════════════════════════════════════════════
# COLUMNA IZQUIERDA — Formulario
# ══════════════════════════════════════════════════════════════════════════════
with col_left:

    # ── Scope / Queue ──────────────────────────────────────────────────────────
    st.markdown('<div class="section-card"><p class="section-label">🎯 Scope configuration</p>', unsafe_allow_html=True)
    queue_position = st.number_input(
        "Scope position number",
        min_value=0,
        max_value=199,
        value=0,
        step=1,
        help="Position index (starts at 0) of the queue in the Ariba dropdown."
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── Usuario ────────────────────────────────────────────────────────────────
    st.markdown('<div class="section-card"><p class="section-label">👤 User to assign</p>', unsafe_allow_html=True)
    st.markdown("""
    <div class="warning-box">
        ⚠️ <strong>Warning:</strong> The name you enter will be used <em>exactly as typed</em>
        in the search bar. Please double-check the spelling before running.
    </div>
    """, unsafe_allow_html=True)
    nombre_usuario = st.text_input(
        "Username",
        value="",
        placeholder="ex. Rubio, Smith...",
        label_visibility="collapsed"
    )
    st.markdown("</div>", unsafe_allow_html=True)

    # ── PR Numbers ────────────────────────────────────────────────────────────
    st.markdown('<div class="section-card"><p class="section-label">📦 PR numbers</p>', unsafe_allow_html=True)
    st.caption("Enter up to **100** PR numbers. Separate them with commas, spaces, or line breaks.")

    numeros_raw = st.text_area(
        "PR numbers",
        value="",
        height=200,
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

    # ── Botón ─────────────────────────────────────────────────────────────────
    run_btn = st.button(
        "🚀  Run assignment",
        use_container_width=True,
        type="primary",
        disabled=not SELENIUM_DISPONIBLE
    )

# ══════════════════════════════════════════════════════════════════════════════
# COLUMNA DERECHA — Panel de estado
# ══════════════════════════════════════════════════════════════════════════════
with col_right:
    status_placeholder = st.empty()
    result_placeholder = st.empty()


# ─── Convertir línea de log → mensaje amigable ────────────────────────────────
def parse_line(line: str):
    """Devuelve (tipo, mensaje) o None si la línea es ruido interno."""
    # Conexión
    if "Searching for the Ariba" in line:
        return ("running", "🔄  Connecting to Ariba...")
    if "Tab found" in line or ("✅" in line and "Ariba" in line):
        return ("ok", "✅  Connected to Ariba successfully")
    # Navegación
    if "FASE 1" in line or ("Manage" in line and "Queues" in line):
        return ("info", "🔄  Navigating to Queue Management...")
    if "Manage → Queues clickeado" in line or "Manage → Queues clicked" in line:
        return ("ok", "✅  Queue Management opened")
    # Scope
    if "FASE 2" in line or "Selecting position" in line:
        return ("info", "🔄  Opening scope dropdown...")
    if "Queue selected" in line or "Queue seleccionada" in line:
        name = ""
        m = re.search(r"['\"](.+?)['\"]", line)
        if m:
            name = m.group(1)
        return ("ok", f"✅  Scope selected: '{name}'")
    # Processing
    if "Processing:" in line or "🔢" in line:
        pr = line.split("Processing:")[-1].strip() if "Processing:" in line else line.replace("🔢","").strip()
        return ("running", f"🔄  Processing {pr}...")
    if "Search clicked" in line or "Enter" in line:
        return None
    if "result(s) found" in line:
        return None
    if "Actions clicked" in line:
        return None
    if "Assign clicked" in line:
        return ("info", "🔄  Assign clicked, opening user search...")
    if "typed" in line and "Name" in line:
        name = re.search(r"['\"](.+?)['\"]", line)
        n = name.group(1) if name else ""
        return ("info", f"🔄  Searching for user '{n}'...")
    if "Popup search clicked" in line or "Enter (popup" in line:
        return ("info", "🔄  Waiting for user results...")
    # Resultados por PR
    if "🎯" in line or "Assigned!" in line:
        parts = line.replace("🎯","").replace("Assigned!","").strip()
        return ("ok", f"✅  Assigned: {parts}")
    if "Already assigned" in line or "ya_asignado" in line.lower():
        pr = re.search(r'PR\w+', line)
        label = pr.group(0) if pr else "PR"
        return ("warn", f"⚠️  {label} already assigned to another user")
    if "No results" in line or "sin_fila" in line.lower():
        pr = re.search(r'PR\w+', line)
        label = pr.group(0) if pr else "PR"
        return ("warn", f"⚠️  {label} not found in this queue")
    # Errores
    if "❌" in line:
        clean = line.replace("❌","").strip()
        return ("error", f"❌  {clean}")
    # Fin
    if "PROCESS COMPLETED" in line or "PROCESO COMPLETADO" in line:
        return ("ok", "🏁  Process completed")
    return None


# ─── Render panel de estado ───────────────────────────────────────────────────
# se usa join sin indentación para que Markdown no interprete el HTML
# como bloque de código (markdown convierte líneas con 4+ espacios a <pre>)
def render_status(items, total_prs=0, done_prs=0):
    if not items:
        return (
            '<div class="status-panel">'
            '<p class="status-panel-label">📡  Live status</p>'
            '<div class="status-empty">Waiting for execution…</div>'
            '</div>'
        )

    pct  = int((done_prs / total_prs) * 100) if total_prs else 0
    prog = ""
    if total_prs:
        prog = (
            '<div class="progress-wrap">'
            f'<div class="progress-label">{done_prs} of {total_prs} PRs processed</div>'
            '<div class="progress-bar-bg">'
            f'<div class="progress-bar-fill" style="width:{pct}%"></div>'
            '</div>'
            '</div>'
        )

    body = ""
    for tipo, msg in items:
        safe = msg.replace("&","&amp;").replace("<","&lt;").replace(">","&gt;")
        body += f'<div class="status-item {tipo}"><span class="status-icon"></span>{safe}</div>'

    return (
        '<div class="status-panel">'
        '<p class="status-panel-label">📡  Live status</p>'
        + prog
        + body
        + '</div>'
    )


def render_results(res):
    if not res:
        return ""
    html = '<div class="results-wrap"><p class="results-title">📊 Summary</p>'
    for n in res.get("ok", []):
        html += f'<span class="pill pill-ok">✅ {n}</span>'
    for n in res.get("ya_asignado", []):
        html += f'<span class="pill pill-warn">⚠️ {n} — already assigned</span>'
    for n in res.get("sin_fila", []):
        html += f'<span class="pill pill-empty">🔍 {n} — no results</span>'
    for n in res.get("error", []):
        html += f'<span class="pill pill-error">❌ {n} — check manually</span>'
    html += '</div>'
    return html


# ─── Session state ────────────────────────────────────────────────────────────
if "status_items" not in st.session_state:
    st.session_state.status_items = []
if "resultados" not in st.session_state:
    st.session_state.resultados = None
if "total_prs" not in st.session_state:
    st.session_state.total_prs = 0
if "done_prs" not in st.session_state:
    st.session_state.done_prs = 0

# Render previo
status_placeholder.markdown(
    render_status(st.session_state.status_items,
                  st.session_state.total_prs,
                  st.session_state.done_prs),
    unsafe_allow_html=True
)
if st.session_state.resultados:
    result_placeholder.markdown(
        render_results(st.session_state.resultados),
        unsafe_allow_html=True
    )


# ─── Validaciones y ejecución ─────────────────────────────────────────────────
if run_btn:
    errors = []
    if not nombre_usuario.strip():
        errors.append("Username cannot be empty.")
    if not numeros_parsed:
        errors.append("Enter at least one PR number.")

    if errors:
        for e in errors:
            st.error(e, icon="🚫")
    else:
        st.session_state.status_items = []
        st.session_state.resultados   = None
        st.session_state.total_prs    = len(numeros_parsed)
        st.session_state.done_prs     = 0

        log_q = q_module.Queue()

        def ejecutar():
            run_asignacion(
                queue_position=int(queue_position),
                nombre_usuario=nombre_usuario.strip(),
                numeros=numeros_parsed,
                log_callback=log_q.put
            )
            log_q.put("__DONE__")

        hilo = threading.Thread(target=ejecutar, daemon=True)
        hilo.start()

        with st.spinner("Running on Chrome…"):
            while True:
                try:
                    msg = log_q.get(timeout=0.3)

                    if msg == "__DONE__":
                        break

                    if isinstance(msg, dict):
                        st.session_state.resultados = msg
                        continue

                    parsed = parse_line(str(msg))
                    if parsed:
                        tipo, texto = parsed

                        if tipo == "ok" and ("Assigned:" in texto or "already assigned" in texto or "not found" in texto):
                            st.session_state.done_prs = min(
                                st.session_state.done_prs + 1,
                                st.session_state.total_prs
                            )

                        if st.session_state.status_items:
                            last_tipo, last_txt = st.session_state.status_items[-1]
                            if last_tipo == "running" and tipo == "running":
                                st.session_state.status_items[-1] = (tipo, texto)
                            else:
                                st.session_state.status_items.append((tipo, texto))
                        else:
                            st.session_state.status_items.append((tipo, texto))

                        status_placeholder.markdown(
                            render_status(
                                st.session_state.status_items,
                                st.session_state.total_prs,
                                st.session_state.done_prs
                            ),
                            unsafe_allow_html=True
                        )

                except q_module.Empty:
                    continue

        status_placeholder.markdown(
            render_status(
                st.session_state.status_items,
                st.session_state.total_prs,
                st.session_state.done_prs
            ),
            unsafe_allow_html=True
        )
        result_placeholder.markdown(
            render_results(st.session_state.resultados),
            unsafe_allow_html=True
        )

        if st.session_state.resultados:
            ok_count  = len(st.session_state.resultados.get("ok", []))
            err_count = len(st.session_state.resultados.get("error", []))
            if ok_count and not err_count:
                st.success(f"✅ All {ok_count} ticket(s) assigned successfully.")
            elif ok_count:
                st.warning(f"⚠️ {ok_count} assigned, {err_count} with errors. Check the summary.")
            else:
                st.error("❌ No tickets were assigned. Check the status panel for details.")