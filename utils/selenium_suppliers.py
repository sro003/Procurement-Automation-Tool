"""
utils/selenium_suppliers.py
======================
Columnas verificadas (18 celdas):
  [3]  Supplier#   [4]  Name   [10] City   [11] Country
  [12] Category            [16] Active
"""

import os
from urllib.parse import urlparse
from selenium import webdriver
from selenium.webdriver.chrome.service import Service
from selenium.webdriver.chrome.options import Options
from selenium.webdriver.common.by import By
from selenium.webdriver.support.ui import WebDriverWait
from selenium.webdriver.support import expected_conditions as EC
from selenium.webdriver.common.action_chains import ActionChains
from selenium.webdriver.common.keys import Keys
from webdriver_manager.chrome import ChromeDriverManager
import re, time

ASL_SEARCH_URL  = os.getenv("SUPPLIER_PORTAL_URL", "https://suppliers.example.com/Search/Search.aspx")
DDL_ARROW_ID    = "ctl00_MainContentPlaceHolder_cbQuickSearch_Arrow"
SEARCH_INPUT_ID = "ctl00_MainContentPlaceHolder_txtASLSupplier"
ACTIVE_VALUES   = {"Active", "InActive", "Inactive", "ACTIVE", "INACTIVE"}

COL_ASL  = 3
COL_NAME = 4
COL_CITY = 10
COL_CTRY = 11
COL_CATG = 12
COL_ACTV = 16

# Emails genéricos que aparecen en TODAS las páginas (no son del vendor)
BLACKLISTED_EMAILS = {
    e.strip().lower() for e in os.getenv("BLACKLISTED_EMAILS", "").split(",") if e.strip()
}

# Fragmentos que indican falso positivo técnico (CSS, JS, schemas, etc.)
FALSE_POSITIVE_FRAGMENTS = {
    "@w3.org", "@schema", "@example", "@xml", "@xsd", "@ajax",
    ".png", ".jpg", ".gif", ".svg", ".woff", ".ttf",
    "schemetype", "xmlns", "doctype", "namespace", "jquery",
    "microsoft", "aspnet", "telerik",
}


def _make_driver():
    opts = Options()
    opts.add_experimental_option("debuggerAddress", "127.0.0.1:9222")
    return webdriver.Chrome(
        service=Service(ChromeDriverManager().install()), options=opts
    )


def _go_to_asl_search(driver, log):
    for handle in driver.window_handles:
        driver.switch_to.window(handle)
        if urlparse(ASL_SEARCH_URL).netloc.removeprefix("www.") in driver.current_url:
            if "Search/Search.aspx" not in driver.current_url:
                driver.get(ASL_SEARCH_URL)
                time.sleep(3)
            return True
    driver.switch_to.window(driver.window_handles[0])
    driver.get(ASL_SEARCH_URL)
    time.sleep(3)
    return True


def _select_dropdown(driver, search_type, log):
    try:
        arrow = WebDriverWait(driver, 8).until(
            EC.presence_of_element_located((By.ID, DDL_ARROW_ID))
        )
        driver.execute_script("arguments[0].click();", arrow)
        time.sleep(1.0)
    except Exception as e:
        log(f"  ❌ Dropdown open failed: {e}"); return False

    xpath = f"//ul[contains(@class,'rcbList')]//li[normalize-space(text())='{search_type}']"
    items = driver.find_elements(By.XPATH, xpath)
    if not items:
        items = driver.find_elements(By.XPATH, f"//li[normalize-space(text())='{search_type}']")
    if not items:
        log(f"  ❌ Option '{search_type}' not found"); return False

    try:
        driver.execute_script("arguments[0].click();", items[0])
        time.sleep(0.7)
        return True
    except Exception as e:
        log(f"  ❌ JS click failed: {e}"); return False


def _do_search(driver, actions, wait, search_type, search_value, log):
    if not _select_dropdown(driver, search_type, log):
        return False
    try:
        inp = wait.until(EC.element_to_be_clickable((By.ID, SEARCH_INPUT_ID)))
        actions.move_to_element(inp).click().perform()
        time.sleep(0.15)
        inp.send_keys(Keys.CONTROL + "a")
        inp.send_keys(Keys.DELETE)
        inp.send_keys(search_value)
        time.sleep(0.2)
        inp.send_keys(Keys.RETURN)
    except Exception as e:
        log(f"  ❌ Field error: {e}"); return False
    time.sleep(4)
    return True


def _parse_rows(driver):
    """
    Parsea filas de resultados.

    Regla de nivel (celda[2]):
      "Supplier" -> incluir.
      "Parent"   -> ignorar: es agrupacion del mismo objeto, no un vendor distinto.
      (vacio)    -> incluir.

    Asi "Parent + Supplier" del mismo vendor cuenta como 1 resultado,
    no como 2. Solo hay "multiple" si hay 2 filas Supplier distintas.
    """
    COL_LEVEL = 2  # celda que contiene "Supplier" o "Parent"

    rows = driver.find_elements(
        By.XPATH, "//tr[contains(@class,'rgRow') or contains(@class,'rgAltRow')]"
    )
    results = []
    for row in rows:
        try:
            cells = row.find_elements(By.TAG_NAME, "td")

            # Filtrar: ignorar filas "Parent"
            level = cells[COL_LEVEL].text.strip() if len(cells) > COL_LEVEL else ""
            if level.lower() == "parent":
                continue

            asl_num  = cells[COL_ASL].text.strip()  if len(cells) > COL_ASL  else ""
            name     = cells[COL_NAME].text.strip().lstrip("\u2713").strip() if len(cells) > COL_NAME else ""
            city     = cells[COL_CITY].text.strip()  if len(cells) > COL_CITY else ""
            country  = cells[COL_CTRY].text.strip()  if len(cells) > COL_CTRY else ""
            category = cells[COL_CATG].text.strip()  if len(cells) > COL_CATG else ""
            active   = ""
            if len(cells) > COL_ACTV:
                t = cells[COL_ACTV].text.strip()
                if t in ACTIVE_VALUES: active = t
            if not active:
                for c in cells:
                    if c.text.strip() in ACTIVE_VALUES:
                        active = c.text.strip(); break

            if not asl_num and not name:
                continue

            results.append({
                "asl_num": asl_num, "name": name, "city": city,
                "country": country, "category": category, "active": active or "Unknown",
            })
        except Exception:
            continue
    return results


def _is_valid_email(email: str) -> bool:
    e = email.lower().strip()
    if e in BLACKLISTED_EMAILS:               return False
    if e.count("@") != 1:                     return False
    if len(e) < 6:                            return False
    if any(fp in e for fp in FALSE_POSITIVE_FRAGMENTS): return False
    local, domain = e.split("@")
    if not local or not domain:               return False
    if "." not in domain:                     return False
    if any(c in local + domain for c in ["(",")","{","}",";",":","=","\\","/"]):
        return False
    return True


def _collect_emails_from_source(source: str) -> set:
    pattern = r'[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)*\.[a-zA-Z]{2,}'
    return {e.lower() for e in re.findall(pattern, source) if _is_valid_email(e)}


def _extract_emails_from_page(driver, log) -> list:
    emails = set()

    # A: links mailto:
    try:
        for el in driver.find_elements(By.XPATH, '//a[contains(@href,"mailto:")]'):
            href  = (el.get_attribute("href") or "").replace("mailto:", "").strip()
            email = href.split("?")[0].split(",")[0].strip()
            if _is_valid_email(email):
                emails.add(email.lower())
        log(f"    [A] mailto → {len(emails)}")
    except Exception as e:
        log(f"    [A] Error: {e}")

    # B: regex page_source
    try:
        emails |= _collect_emails_from_source(driver.page_source)
        log(f"    [B] page_source → {len(emails)}")
    except Exception as e:
        log(f"    [B] Error: {e}")

    # C: iframes
    try:
        iframes = driver.find_elements(By.TAG_NAME, "iframe")
        log(f"    [C] iframes: {len(iframes)}")
        for idx, iframe in enumerate(iframes):
            try:
                driver.switch_to.frame(iframe)
                found = _collect_emails_from_source(driver.page_source)
                for el in driver.find_elements(By.XPATH, '//a[contains(@href,"mailto:")]'):
                    href  = (el.get_attribute("href") or "").replace("mailto:", "").strip()
                    email = href.split("?")[0].split(",")[0].strip()
                    if _is_valid_email(email): found.add(email.lower())
                if found: log(f"    [C] iframe[{idx}] → {len(found)}")
                emails |= found
                driver.switch_to.default_content()
            except Exception:
                driver.switch_to.default_content()
    except Exception as e:
        log(f"    [C] Error: {e}")

    # D: texto visible con @ (fallback)
    if not emails:
        try:
            for el in driver.find_elements(By.XPATH, "//*[contains(text(),'@')]"):
                for c in re.findall(r'[\w.+\-]+@[\w\-]+(?:\.[\w\-]+)*\.[a-zA-Z]{2,}', el.text):
                    if _is_valid_email(c): emails.add(c.lower())
            log(f"    [D] visible text → {len(emails)}")
        except Exception as e:
            log(f"    [D] Error: {e}")

    result = sorted(emails)
    log(f"    ✅ {len(result)} unique email(s)")
    return result


# ══════════════════════════════════════════════════════════════════════════════
# PÚBLICA 1 — Búsqueda batch
# ══════════════════════════════════════════════════════════════════════════════

def run_asl_search_batch(entries: list, log_callback=print):
    log = log_callback
    log("🔄 Connecting to Chrome (port 9222)...")
    try:
        driver  = _make_driver()
        actions = ActionChains(driver)
        wait    = WebDriverWait(driver, 10)
        log("  ✅ Connected")
    except Exception as e:
        log(f"  ❌ {e}")
        log_callback({"error": f"Could not connect to Chrome: {e}"}); return

    _go_to_asl_search(driver, log)
    log("  ✅ Search page ready")
    batch_results = []

    for i, entry in enumerate(entries):
        stype = entry.get("type", "ERP#")
        sval  = entry.get("value", "").strip()
        if not sval: continue

        log(f"\n🔍 [{i+1}/{len(entries)}] {stype}: '{sval}'")

        if "Search/Search.aspx" not in driver.current_url:
            driver.get(ASL_SEARCH_URL); time.sleep(3)

        ok = _do_search(driver, actions, wait, stype, sval, log)
        if not ok:
            batch_results.append({
                "input_type": stype, "input_value": sval,
                "status": "error", "results": [], "selected": None,
            }); continue

        rows = _parse_rows(driver)
        log(f"  → {len(rows)} row(s) found")

        if len(rows) == 0:   status, selected = "not_found", None
        elif len(rows) == 1: status, selected = "found",     rows[0]
        else:                status, selected = "multiple",  None

        batch_results.append({
            "input_type": stype, "input_value": sval,
            "status": status, "results": rows, "selected": selected,
        })

    log(f"\n✅ Batch complete — {len(batch_results)} entries processed")
    log_callback({"batch_results": batch_results})


# ══════════════════════════════════════════════════════════════════════════════
# PÚBLICA 2 — Extracción de emails batch
# ══════════════════════════════════════════════════════════════════════════════

def run_asl_extract_emails_batch(suppliers: list, log_callback=print):
    log = log_callback
    log("🔄 Connecting to Chrome for email extraction...")
    try:
        driver  = _make_driver()
        actions = ActionChains(driver)
        wait    = WebDriverWait(driver, 10)
        log("  ✅ Connected")
    except Exception as e:
        log(f"  ❌ {e}")
        log_callback({"error": f"Could not connect: {e}"}); return

    _go_to_asl_search(driver, log)
    email_results = []

    for i, sup in enumerate(suppliers):
        asl_num = sup["asl_num"]
        name    = sup["name"]
        stype   = sup["search_type"]
        sval    = sup["search_value"]

        log(f"\n📧 [{i+1}/{len(suppliers)}] {name} (Supplier# {asl_num})")

        if "Search/Search.aspx" not in driver.current_url:
            driver.get(ASL_SEARCH_URL); time.sleep(3)

        if not _do_search(driver, actions, wait, stype, sval, log):
            log("  ❌ Search failed — skipping")
            email_results.append({"asl_num": asl_num, "name": name, "emails": []}); continue

        rows = driver.find_elements(
            By.XPATH, "//tr[contains(@class,'rgRow') or contains(@class,'rgAltRow')]"
        )
        clicked = False
        for row in rows:
            try:
                cells = row.find_elements(By.TAG_NAME, "td")
                if len(cells) <= COL_NAME: continue
                if cells[COL_ASL].text.strip() != asl_num: continue
                name_cell = cells[COL_NAME]
                links = name_cell.find_elements(By.TAG_NAME, "a")
                if links: driver.execute_script("arguments[0].click();", links[0])
                else:     driver.execute_script("arguments[0].click();", name_cell)
                clicked = True; break
            except Exception: continue

        if not clicked:
            log(f"  ❌ Row Supplier# {asl_num} not found")
            email_results.append({"asl_num": asl_num, "name": name, "emails": []}); continue

        log("  ✅ Clicked — loading detail page...")
        url_before = driver.current_url
        time.sleep(3)
        try:
            WebDriverWait(driver, 8).until(lambda d: d.current_url != url_before)
        except Exception:
            pass
        time.sleep(2)
        log(f"  URL: {driver.current_url[-60:]}")

        try:
            driver.save_screenshot(f"C:/ChromeDebug/asl_detail_{asl_num}.png")
            log(f"  📸 Screenshot saved")
        except Exception:
            pass

        emails = _extract_emails_from_page(driver, log)
        email_results.append({"asl_num": asl_num, "name": name, "emails": emails})

        driver.get(ASL_SEARCH_URL); time.sleep(3)

    log(f"\n✅ Extraction complete — {len(email_results)} supplier(s) processed")
    log_callback({"email_results": email_results})