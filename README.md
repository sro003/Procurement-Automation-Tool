# Procurement-Automation-Tool
Streamlit app that automates repetitive procurement tasks in SAP Ariba and SAP GUI: bulk PR assignment, PO lookup, vendor payment terms and supplier contact search. Built with Python and Selenium.
## Features
- Bulk assignment of PRs to a buyer (Selenium).
- PO and date lookup from a list of PRs, with Excel export.
- Vendor payment terms lookup (SAP GUI Scripting).
- Contact email search in a supplier portal.

## Running the app (Windows)
    pip install -r requirements.txt
    streamlit run home.py

The web tools use a Chrome session started with `--remote-debugging-port=9222`

## Configuration (environment variables)
- `SUPPLIER_PORTAL_URL`: search URL of the supplier portal.
- `PURCHASING_ORG`: SAP purchasing organization.
- `BLACKLISTED_EMAILS`: comma-separated emails to exclude.

> Demo version: data and links are placeholders, and access to your own systems is required for it to work.
