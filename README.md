# Exchange Tracker

Scraper diario de la tasa USD-DOP del Banco Popular que:
- Extrae las tasas de compra/venta con Selenium (modo headless, pensado para GitHub Actions).
- Envía la tasa por WhatsApp al grupo configurado.
- Registra el valor diario en Google Sheets.

---

## Estructura principal

- `main.py` – Punto de entrada: orquesta scraping → WhatsApp → Google Sheets.  
- `src/scraper.py` – Lógica de scraping y manejo del navegador.  
- `src/messenger.py` – Envío de mensajes vía API de WhatsApp.  
- `src/sheets_logger.py` – Registro en Google Sheets.  
- `notebook/` – Notebooks de exploración y debugging del scraper.  
- `docs/` – Documentación adicional (incidentes, notas técnicas, etc.).

---

## Logs de Incidentes

Documentación detallada de incidentes y cambios importantes del scraper:

- [`2026-02-11_modal_ids_migration.md`](docs/incidents/2026-02-11_modal_ids_migration.md)  
  Cambio de IDs de Banco Popular a sufijo `_modal` y simplificación del scraper.

