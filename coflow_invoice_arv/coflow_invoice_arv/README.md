# ARV Style Invoice Template (NL) for Odoo 17

This module adds a Dutch-styled invoice PDF closely matching a real-world sample, with columns:
**Artikelcode, Omschrijving, Aantal, Eenheid, Prijs/stuk, BTW %, Factuurprijs**, and summary **Subtotaal / BTW / Totaal**.

## Install
1. Copy `coflow_invoice_arv/` into your addons path.
2. Update Apps list and install **ARV Style Invoice Template (NL)**.
3. Open any posted Invoice and print **Factuur (ARV Style)**.

## Notes
- Order number uses `invoice_origin` if present.
- Bank details use the first company bank account.
- Paperformat: A4 portrait, custom margins.
- Edit footer/legal text in the template as needed.