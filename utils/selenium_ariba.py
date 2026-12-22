"""
utils/selenium_ariba.py  — v2
================================
Lógica Selenium actualizada con la versión final del script.
"""

from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
import time
 
 
def run_asignacion(queue_position: int, nombre_usuario: str, numeros: list, log_callback=print):
    """
    Ejecuta la asignación de PRs en Ariba.
 
    Args:
        queue_position: índice (base 0) del dropdown de Queue.
        nombre_usuario: nombre a buscar en el popup de asignación.
        numeros:        lista de strings con los IDs (máx 100).
        log_callback:   función que recibe strings de log.
                        Al terminar, llama con un dict de resultados.
    """
    log = log_callback
 
    # ─── Conexión ─────────────────────────────────────────────────────────────
    options = Options()
    options.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    driver = webdriver.Chrome(
        service=Service(ChromeDriverManager().install()),
        options=options
    )
    actions = ActionChains(driver)
    wait    = WebDriverWait(driver, 12)
 
    #def screenshot(nombre):
        #ruta = f"C:/temp/{nombre}.png"
        #try:
            #driver.save_screenshot(ruta)
            #log(f"  📸 Screenshot guardado: {ruta}")
        #except Exception:
           # pass
 
    # ─── Buscar pestaña Ariba ─────────────────────────────────────────────────
    log("🔄 Searching for the Ariba tab...")
    ariba_found = False
    for handle in driver.window_handles:
        driver.switch_to.window(handle)
        if "ariba.com" in driver.current_url:
            log("  ✅ Tab found")
            ariba_found = True
            break
    if not ariba_found:
        log("❌ No open Ariba tab was found")
        return
 
    # ══════════════════════════════════════════════════════════════════════════
    # FASE 1 — Manage → Queues
    # ══════════════════════════════════════════════════════════════════════════
    log("📍 FASE 1 — Manage → Queues")
 
    manage_el = None
    for el in driver.find_elements(By.XPATH, '//a[@bh="PMLF"]'):
        if el.text.strip() == "Manage" and el.is_displayed():
            manage_el = el
            break
 
    if not manage_el:
        log("❌ 'Manage' not found")
        return
 
    actions.move_to_element(manage_el).click().perform()
    time.sleep(2)
 
    menu_items = driver.find_elements(By.XPATH, '//a[@role="menuitem"]')
    queues_el  = next(
        (el for el in menu_items if el.text.strip() == "Queues" and el.is_displayed()),
        None
    )
    if not queues_el:
        log("❌ 'Queues' not found")
        return
 
    actions.move_to_element(queues_el).click().perform()
    time.sleep(4)
 
    # ══════════════════════════════════════════════════════════════════════════
    # FASE 2 — Seleccionar queue por posición
    # ══════════════════════════════════════════════════════════════════════════
    log(f"📋 FASE 2 — Selecting position {queue_position} in the dropdown...")
 
    dropdown_queue = driver.find_elements(By.XPATH, '//div[@bh="DDM"]')[1]
    actions.move_to_element(dropdown_queue).click().perform()
    time.sleep(2.5)
 
    SELECTOR_OPCIONES = None
    for sel in [
        'a[role="option"]', 'li[role="option"]', 'div[role="option"]',
        'a[bh="PDDMO"]', 'li.w-pulldown-item', '[class*="pulldown"] a',
        'ul[role="listbox"] li', 'div[role="listbox"] div',
    ]:
        count = driver.execute_script(
            f'return document.querySelectorAll(\'{sel}\').length;'
        )
        if count > 0:
            SELECTOR_OPCIONES = sel
            log(f"  ✅ Selector detected: '{sel}' ({count} options)")
            break
 
    if not SELECTOR_OPCIONES:
        log("  ❌ The dropdown options could not be detected")
        screenshot("ERROR_selector")
        return
 
    total_opts = driver.execute_script(
        f"return document.querySelectorAll('{SELECTOR_OPCIONES}').length;"
    )
    if queue_position >= total_opts:
        log(f"  ❌ Position {queue_position} out of range — only {total_opts} options (0 to {total_opts - 1})")
        driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
        return
 
    opcion_target = driver.find_elements(By.CSS_SELECTOR, SELECTOR_OPCIONES)[queue_position]
    nombre_queue  = opcion_target.text.strip()
    actions.move_to_element(opcion_target).click().perform()
    log(f"  ✅ Queue selected: '{nombre_queue}'")
    time.sleep(2)
 
    # ══════════════════════════════════════════════════════════════════════════
    # FASES 3-4-5 — Procesar cada número
    # ══════════════════════════════════════════════════════════════════════════
    resultados_ok       = []
    resultados_ya_asign = []
    resultados_sin_fila = []
    resultados_error    = []
 
    def procesar_numero(numero):
        log(f"🔢 Processing: {numero}")
 
        # ── Campo ID ──────────────────────────────────────────────────────────
        campo_id = None
        for xpath in [
            "//label[normalize-space(text())='ID:']/following::input[@type='text'][1]",
            "//label[contains(text(),'ID')]/following::input[@type='text'][1]",
        ]:
            try:
                el = driver.find_element(By.XPATH, xpath)
                if el.is_displayed():
                    campo_id = el
                    break
            except Exception:
                continue
 
        if not campo_id:
            campos_visibles = [
                c for c in driver.find_elements(By.XPATH, '//input[@type="text"]')
                if c.is_displayed()
            ]
            if len(campos_visibles) >= 2:
                campo_id = campos_visibles[1]
            elif campos_visibles:
                campo_id = campos_visibles[0]
 
        if not campo_id:
            log("  ❌ No ID field found.")
            return "error"
 
        actions.move_to_element(campo_id).click().perform()
        time.sleep(0.3)
        campo_id.clear()
        campo_id.send_keys(numero)
 
        # ── Search ────────────────────────────────────────────────────────────
        search_btn = next(
            (b for b in driver.find_elements(By.XPATH, '//button')
             if b.text.strip().lower() == "search" and b.is_displayed()),
            None
        )
        if search_btn:
            actions.move_to_element(search_btn).click().perform()
            log("  ✅ Search clicked")
        else:
            campo_id.send_keys(Keys.RETURN)
            log("  ✅ Enter (fallback)")
 
        time.sleep(3.5)
 
        # ── Verificar filas ───────────────────────────────────────────────────
        filas = driver.find_elements(
            By.XPATH,
            "//tr[contains(@class,'w-tbl-row') or contains(@class,'tableRow')]"
        )
        if not filas:
            log(f"  ⚠️ No results for '{numero}'.")
            try: campo_id.clear()
            except Exception: pass
            return "sin_fila"
 
        log(f"  ✅ {len(filas)} result(s) found")
 
        # ── Actions ───────────────────────────────────────────────────────────
        actions_btn = next(
            (el for el in driver.find_elements(By.XPATH,
                "//a[contains(@class,'noWrap') and contains(normalize-space(.),'Actions')]")
             if el.is_displayed()),
            None
        )
        if not actions_btn:
            log("  ❌ Actions button not found.")
            return "error"
 
        actions.move_to_element(actions_btn).click().perform()
        log("  ✅ Actions clicked")
        time.sleep(1)
 
        # ── Detectar Assign / Reassign ────────────────────────────────────────
        tiene_assign   = False
        tiene_reassign = False
        try:
            wait.until(EC.presence_of_element_located((By.XPATH,
                "//a[@role='menuitem' and ("
                "normalize-space(text())='Assign' or "
                "normalize-space(text())='Reassign')]"
            )))
            for op in driver.find_elements(By.XPATH, "//a[@role='menuitem']"):
                t = op.text.strip()
                if t == "Assign":   tiene_assign   = True
                if t == "Reassign": tiene_reassign = True
        except Exception:
            pass
 
        if tiene_reassign and not tiene_assign:
            log("  ⚠️ Already assigned to another user")
            driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            time.sleep(0.5)
            try: campo_id.clear()
            except Exception: pass
            return "ya_asignado"
 
        if not tiene_assign:
            log("  ⚠️ No Assign/Reassign options available.")
            driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            try: campo_id.clear()
            except Exception: pass
            return "error"
 
        # ── Click Assign ──────────────────────────────────────────────────────
        assign_el = next(
            (el for el in driver.find_elements(By.XPATH, "//a[@role='menuitem']")
             if el.text.strip() == "Assign" and el.is_displayed()),
            None
        )
        if not assign_el:
            log("  ❌ Assign button not clickable.")
            return "error"
 
        actions.move_to_element(assign_el).click().perform()
        log("  ✅ Assign clicked")
        time.sleep(2.5)
 
        # ── Popup: escribir nombre ────────────────────────────────────────────
        campo_nombre = None
        for xpath in [
            "//input[@aria-label='Search for a specific value']",
            "//div[@role='dialog']//input[@type='text']",
            "(//input[contains(@class,'w-txt')])[last()]",
        ]:
            try:
                el = WebDriverWait(driver, 8).until(
                    EC.element_to_be_clickable((By.XPATH, xpath))
                )
                campo_nombre = el
                break
            except Exception:
                continue
 
        if not campo_nombre:
            log("  ❌ Name field in popup not found.")
            return "error"
 
        actions.move_to_element(campo_nombre).click().perform()
        campo_nombre.clear()
        campo_nombre.send_keys(nombre_usuario)
        log(f"  ✅ Name '{nombre_usuario}' typed")
        time.sleep(0.5)
 
        # ── Search dentro del popup ───────────────────────────────────────────
        search_popup = None
        for xpath in [
            "//div[@role='dialog']//button[normalize-space(text())='Search']",
            "//div[@role='dialog']//button[contains(@class,'w-btn') and normalize-space(text())='Search']",
            "//input[@aria-label='Search for a specific value']/following::button[normalize-space(text())='Search'][1]",
            "(//input[contains(@class,'w-txt')])[last()]/following::button[normalize-space(text())='Search'][1]",
        ]:
            try:
                el = driver.find_element(By.XPATH, xpath)
                if el.is_displayed():
                    search_popup = el
                    break
            except Exception:
                continue
 
        if search_popup:
            actions.move_to_element(search_popup).click().perform()
            log("  ✅ Popup search clicked")
        else:
            campo_nombre.send_keys(Keys.RETURN)
            log("  ✅ Enter (popup fallback)")
 
        # Esperar a que aparezca el nombre en los resultados
        try:
            WebDriverWait(driver, 10).until(
                EC.presence_of_element_located((By.XPATH,
                    "//td[contains("
                    "translate(text(),"
                    "'abcdefghijklmnopqrstuvwxyz',"
                    "'ABCDEFGHIJKLMNOPQRSTUVWXYZ'"
                    f"), '{nombre_usuario.upper()}')]"
                ))
            )
            time.sleep(0.5)
        except Exception:
            time.sleep(3)
 
        # ── Botón Select ──────────────────────────────────────────────────────
        selects_visibles = [
            b for b in driver.find_elements(By.XPATH, '//button')
            if b.text.strip().lower() == "select" and b.is_displayed()
        ]
 
        if not selects_visibles:
            selects_visibles = [
                b for b in driver.find_elements(By.CSS_SELECTOR, 'button[class*="w-btn"]')
                if b.text.strip().lower() == "select" and b.is_displayed()
            ]
 
        if not selects_visibles:
            log(f"  ❌ Select button not found.")
            screenshot(f"ERROR_select_{numero}")
            try:
                done_btn = next(
                    (b for b in driver.find_elements(By.XPATH, '//button')
                     if b.text.strip().lower() == "done" and b.is_displayed()),
                    None
                )
                if done_btn:
                    actions.move_to_element(done_btn).click().perform()
                else:
                    driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            except Exception:
                driver.find_element(By.TAG_NAME, "body").send_keys(Keys.ESCAPE)
            time.sleep(1)
            return "error"
 
        actions.move_to_element(selects_visibles[0]).click().perform()
        log(f"  🎯 Assigned! {numero} → {nombre_usuario}")
        time.sleep(2)
 
        try: campo_id.clear()
        except Exception: pass
        time.sleep(0.5)
        return "ok"
 
    # ── Loop principal ────────────────────────────────────────────────────────
    for numero in numeros:
        numero = numero.strip()
        if not numero:
            continue
        resultado = procesar_numero(numero)
        if resultado == "ok":            resultados_ok.append(numero)
        elif resultado == "ya_asignado": resultados_ya_asign.append(numero)
        elif resultado == "sin_fila":    resultados_sin_fila.append(numero)
        else:                            resultados_error.append(numero)
        time.sleep(0.5)
 
    # ── Resumen ───────────────────────────────────────────────────────────────
    log("🏁 PROCESS COMPLETED")
    if resultados_ok:
        log(f"✅ Successfully assigned ({len(resultados_ok)}): {', '.join(resultados_ok)}")
    if resultados_ya_asign:
        log(f"⚠️ Already assigned ({len(resultados_ya_asign)}): {', '.join(resultados_ya_asign)}")
    if resultados_sin_fila:
        log(f"⚠️ No results ({len(resultados_sin_fila)}): {', '.join(resultados_sin_fila)}")
    if resultados_error:
        log(f"❌ Errors — please check ({len(resultados_error)}): {', '.join(resultados_error)}")
 
    # Enviar dict de resultados al callback
    log_callback({
        "ok":          resultados_ok,
        "ya_asignado": resultados_ya_asign,
        "sin_fila":    resultados_sin_fila,
        "error":       resultados_error,
    })
 