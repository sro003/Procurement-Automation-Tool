"""
utils/selenium_lookup.py
================================
Lógica Selenium para consultar PRs y extraer datos de la pestaña Orders.
Flujo: ID field → Enter → Date Created = No Choice → Search → Click PR link
       → Click Orders tab → Extraer PO number + fecha → Click logo (home) → repetir
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from selenium.common.exceptions import StaleElementReferenceException
from webdriver_manager.chrome import ChromeDriverManager
from datetime import datetime
import re
import time


MESES = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun',
         'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec']


def _es_fecha(texto):
    return (
        any(m in texto for m in MESES) and
        bool(re.search(r'\b20\d{2}\b', texto))
    )


def _format_date(date_str):
    if not date_str or date_str == "—":
        return date_str
    for fmt in ("%a, %d %b, %Y", "%d %b, %Y", "%a, %d %b %Y", "%d %b %Y"):
        try:
            return datetime.strptime(date_str.strip(), fmt).strftime("%m/%d/%Y")
        except ValueError:
            continue
    return date_str


def run_lookup(numeros: list, log_callback=print):
    """
    Consulta en Ariba cada PR y extrae Order ID y fecha desde la pestaña Orders.
    Emite un update parcial después de cada PR procesado (con '_partial': True)
    y el update final al terminar (sin '_partial').
    """
    log = log_callback

    options = Options()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    actions = ActionChains(driver)

    log("🔄 Searching for Ariba tab...")
    ariba_found = False
    for handle in driver.window_handles:
        driver.switch_to.window(handle)
        if "ariba.com" in driver.current_url:
            log("  ✅ Tab found")
            ariba_found = True
            break
    if not ariba_found:
        log("❌ No open Ariba tab found")
        log_callback({"ok": [], "error": list(numeros), "datos": {}})
        return

    search_page_url = driver.current_url
    log("  📍 Search page URL saved")

    resultados_ok    = []
    resultados_error = []
    datos            = {}

    # ── Helper: emitir estado actual (parcial o final) ────────────────────────
    def _emit(partial=True):
        log_callback({
            "ok":      resultados_ok[:],
            "error":   resultados_error[:],
            "datos":   {k: v for k, v in datos.items()},
            "_partial": partial,
        })

    # ── Helper: campo ID ──────────────────────────────────────────────────────
    def _get_id_field():
        for xp in [
            "//th[normalize-space(text())='ID']/following::input[@type='text'][1]",
            "//td[normalize-space(text())='ID']/following::input[@type='text'][1]",
            "//label[normalize-space(text())='ID' or normalize-space(text())='ID:']/following::input[@type='text'][1]",
        ]:
            for el in driver.find_elements(By.XPATH, xp):
                if el.is_displayed():
                    return el
        visibles = [e for e in driver.find_elements(By.XPATH, '//input[@type="text"]') if e.is_displayed()]
        return visibles[1] if len(visibles) >= 2 else (visibles[0] if visibles else None)

    # ── Helper: volver a la página de búsqueda ────────────────────────────────
    def _back_to_search():
        logo_clicked = False
        for css in ["img.a-cmdbar-prod-logo", "img.aw7_a-cmdbar-prod-logo",
                    "img[class*='cmdbar-prod-logo']", "img[aria-label='Company Logo']"]:
            try:
                el = driver.find_element(By.CSS_SELECTOR, css)
                if el.is_displayed():
                    actions.move_to_element(el).click().perform()
                    log("  ✅ Logo clicked — returning home")
                    logo_clicked = True
                    break
            except Exception:
                continue
        if not logo_clicked:
            log("  ⚠️ Logo not found — using browser back (x2)")
            driver.back(); time.sleep(2.5)
            driver.back(); time.sleep(2.5)
        else:
            time.sleep(3)

        for _ in range(3):
            if _get_id_field():
                time.sleep(0.8)
                return
            time.sleep(1.5)

        log("  ⚠️ ID field not found after home nav — navigating directly to search page")
        driver.get(search_page_url)
        time.sleep(4)
        try:
            WebDriverWait(driver, 10).until(lambda d: _get_id_field() is not None)
            time.sleep(0.8)
        except Exception:
            time.sleep(3)

    # ── Helper: escribir PR con retry anti-stale ──────────────────────────────
    def _enter_pr(numero, max_retries=4):
        for attempt in range(max_retries):
            try:
                campo = _get_id_field()
                if not campo:
                    time.sleep(2)
                    continue
                actions.move_to_element(campo).click().perform()
                time.sleep(0.3)
                campo.clear()
                campo.send_keys(numero)
                campo.send_keys(Keys.RETURN)
                return True
            except StaleElementReferenceException:
                log(f"  ⚠️ Stale element on ID field (attempt {attempt+1}/{max_retries}) — retrying")
                time.sleep(1.5)
        return False

    # ── LOOP PRINCIPAL ────────────────────────────────────────────────────────
    total = len(numeros)
    for idx, numero in enumerate(numeros, start=1):
        numero = numero.strip()
        if not numero:
            continue

        log(f"🔢 [{idx}/{total}] Processing: {numero}")

        try:
            # PASO 1 — campo ID
            ok = _enter_pr(numero)
            if not ok:
                log("  ❌ Could not interact with ID field")
                resultados_error.append(numero)
                _emit(partial=True)          # ← update parcial
                _back_to_search()
                continue
            log(f"  ✅ '{numero}' entered + Enter")
            time.sleep(2.5)

            # PASO 2 — Date Created → No Choice
            date_dropdown = None
            for xp in ["//div[@aria-label='Date Created:']",
                        "//div[contains(@aria-label,'Date Created')]",
                        "//label[contains(text(),'Date Created')]/following::div[@role='combobox'][1]",
                        "//label[contains(text(),'Date Created')]/following::div[contains(@class,'w-dropdown')][1]"]:
                for el in driver.find_elements(By.XPATH, xp):
                    if el.is_displayed():
                        date_dropdown = el
                        break
                if date_dropdown:
                    break

            if date_dropdown:
                actions.move_to_element(date_dropdown).click().perform()
                time.sleep(1)
                no_choice = None
                for xp in ["//a[normalize-space(text())='No Choice']",
                            "//li[normalize-space(text())='No Choice']",
                            "//*[@role='option' and normalize-space(text())='No Choice']",
                            "//*[normalize-space(text())='No Choice']"]:
                    for el in driver.find_elements(By.XPATH, xp):
                        if el.is_displayed():
                            no_choice = el
                            break
                    if no_choice:
                        break
                if no_choice:
                    actions.move_to_element(no_choice).click().perform()
                    log("  ✅ Date Created → 'No Choice'")
                    time.sleep(0.5)
                else:
                    log("  ⚠️ 'No Choice' not found — proceeding")
                    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            else:
                log("  ⚠️ Date Created dropdown not found — proceeding")

            # PASO 3 — Search
            search_btn = None
            for xp in ["//button[normalize-space(text())='Search']",
                        "//button[@aria-label='Search']"]:
                for el in driver.find_elements(By.XPATH, xp):
                    if el.is_displayed():
                        search_btn = el
                        break
                if search_btn:
                    break
            if search_btn:
                actions.move_to_element(search_btn).click().perform()
                log("  ✅ Search clicked")
            else:
                campo_fb = _get_id_field()
                if campo_fb:
                    campo_fb.send_keys(Keys.RETURN)
                log("  ✅ Enter (fallback)")
            time.sleep(3.5)

            # PASO 4 — Click link PR
            pr_link = None
            for xp in [f"//a[normalize-space(text())='{numero}']",
                        f"//a[contains(text(),'{numero}')]"]:
                for el in driver.find_elements(By.XPATH, xp):
                    if el.is_displayed():
                        pr_link = el
                        break
                if pr_link:
                    break
            if not pr_link:
                log(f"  ❌ Link for '{numero}' not found in results")
                resultados_error.append(numero)
                _emit(partial=True)          # ← update parcial
                _back_to_search()
                continue
            actions.move_to_element(pr_link).click().perform()
            log(f"  ✅ Clicked PR link: {numero}")
            time.sleep(3.5)

            # PASO 5 — Click Orders tab
            orders_tab = None
            for xp in ["//a[@role='tab' and normalize-space(text())='Orders']",
                        "//*[normalize-space(text())='Orders' and @role='tab']",
                        "//a[normalize-space(text())='Orders']"]:
                try:
                    el = WebDriverWait(driver, 10).until(EC.element_to_be_clickable((By.XPATH, xp)))
                    orders_tab = el
                    break
                except Exception:
                    continue
            if not orders_tab:
                log(f"  ❌ Orders tab not found for {numero}")
                resultados_error.append(numero)
                _emit(partial=True)          # ← update parcial
                _back_to_search()
                continue
            actions.move_to_element(orders_tab).click().perform()
            log("  ✅ Orders tab clicked")
            time.sleep(2.5)

            # PASO 6 — Extraer Order ID y fecha
            po    = ""
            fecha = ""

            try:
                filas = driver.find_elements(
                    By.XPATH,
                    "//table[.//th[contains(normalize-space(.),'Order ID')]]//tr[td]"
                )
                if not filas:
                    filas = driver.find_elements(
                        By.XPATH,
                        "(//*[normalize-space(text())='Orders' and not(@role='tab')])"
                        "/following::table[1]//tr[td]"
                    )
                if not filas:
                    filas = driver.find_elements(
                        By.XPATH,
                        "//table[.//th[contains(normalize-space(.),'Date Created')]]//tr[td]"
                    )

                log(f"  📋 {len(filas)} row(s) in Orders table")

                for fila in filas:
                    cells = fila.find_elements(By.TAG_NAME, "td")
                    if not cells:
                        continue
                    for cell in cells:
                        for cand in (cell.find_elements(By.TAG_NAME, "a") +
                                     cell.find_elements(By.TAG_NAME, "span")):
                            txt = cand.text.strip().replace(",", "")
                            if txt and txt.isdigit() and len(txt) >= 6:
                                po = cand.text.strip()
                                break
                        if po:
                            break
                    for cell in cells:
                        txt = cell.text.strip()
                        if _es_fecha(txt):
                            for p in txt.split("\n"):
                                if _es_fecha(p.strip()):
                                    fecha = p.strip()
                                    break
                            if not fecha:
                                fecha = txt
                            break
                    if po and fecha:
                        break

            except StaleElementReferenceException:
                log("  ⚠️ Stale element while reading Orders table — partial data saved")
            except Exception as exc:
                log(f"  ⚠️ Error extracting Orders data: {exc}")

            fecha = _format_date(fecha)

            if po or fecha:
                log(f"  ✅ PO: {po or '—'}  |  Date: {fecha or '—'}")
                datos[numero] = {"po": po or "—", "date": fecha or "—"}
            else:
                log(f"  ⚠️ No data found in Orders tab for {numero}")
                datos[numero] = {"po": "—", "date": "—"}

            resultados_ok.append(numero)
            _emit(partial=True)              # ← update parcial
            _back_to_search()

        except StaleElementReferenceException:
            log(f"  ❌ Stale element error for {numero} — recovering")
            resultados_error.append(numero)
            _emit(partial=True)
            try:
                _back_to_search()
            except Exception:
                time.sleep(3)
            continue

        except Exception as exc:
            log(f"  ❌ Unexpected error for {numero}: {exc}")
            resultados_error.append(numero)
            _emit(partial=True)
            try:
                _back_to_search()
            except Exception:
                time.sleep(3)
            continue

        time.sleep(0.5)

    # ── Update final (sin _partial) ───────────────────────────────────────────
    log("🏁 LOOKUP COMPLETED")
    if resultados_ok:
        log(f"✅ Processed ({len(resultados_ok)}): {', '.join(resultados_ok)}")
    if resultados_error:
        log(f"❌ Errors ({len(resultados_error)}): {', '.join(resultados_error)}")

    _emit(partial=False)