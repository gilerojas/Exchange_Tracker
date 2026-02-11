# Exchange Tracker - Incident Log
**Fecha:** 2026-02-11  
**Sistema:** USD-DOP Exchange Rate Scraper  
**Severidad:** Alta (sistema fuera de servicio desde 2026-02-07)

---

## 🔴 Problema

El scraper de tasas USD-DOP dejó de funcionar en producción (GitHub Actions) desde el **viernes 2026-02-07**.

### Síntomas
- Timeout de 120 segundos en ambos métodos de extracción (OLD y NEW)
- Error en GitHub Actions: `HTTPConnectionPool(host='localhost', port=XXXXX): Read timed out`
- Ninguno de los dos métodos de fallback funcionaba

### Error específico
```text
RuntimeError: Both extraction methods failed to retrieve exchange rates
- OLD method: HTTPConnectionPool read timeout (120s)
- NEW method: HTTPConnectionPool read timeout (120s)
```

---

## 🔍 Diagnóstico

### Hallazgos iniciales
1. **Diagnóstico básico funcionó localmente** → El sitio web estaba activo  
2. **Tests en notebook fallaron TANTO localmente como en Actions** → Problema en el código, no en infraestructura  
3. **El navegador SÍ cargaba la página** → La estructura del sitio cambió

### Root Cause Analysis

Ejecutamos script de inspección que reveló:

```python
# Elementos encontrados en la página empresarial:
ID: compra_peso_dolar_modal → Value: 61.30
ID: venta_peso_dolar_modal  → Value: 64.05
```

**Conclusión:** Banco Popular migró TODOS los IDs de elementos de cambio de divisas de sufijo `_desktop` a `_modal`, incluso en páginas que antes tenían elementos estáticos.

---

## 🛠️ Solución Implementada

### Cambios en `src/scraper.py`

**ANTES (código fallido):**

```python
def _get_rate_old_method(driver):
    # Buscaba: compra_peso_dolar_desktop, venta_peso_dolar_desktop
    compra = driver.find_element(By.ID, "compra_peso_dolar_desktop")
    venta = driver.find_element(By.ID, "venta_peso_dolar_desktop")

def _get_rate_new_method(driver):
    # Navegaba CALCULADORAS → Divisas → Modal
    # Buscaba: compra_peso_dolar_modal, venta_peso_dolar_modal
```

**DESPUÉS (código funcional):**

```python
def get_usd_exchange_rate():
    # Un solo método directo, sin fallbacks innecesarios
    driver.get("https://popularenlinea.com/empresarial/Paginas/Home.aspx")
    
    # Extrae directamente con IDs _modal (ya presentes en página)
    compra = driver.find_element(By.ID, "compra_peso_dolar_modal")
    venta = driver.find_element(By.ID, "venta_peso_dolar_modal")
```

### Simplificaciones

- ✅ Eliminada lógica de fallback OLD/NEW (ya no necesaria)  
- ✅ Reducido de ~200 líneas a ~100 líneas  
- ✅ Un solo punto de extracción = menos superficie de error  
- ✅ Mantenida anti-detección para GitHub Actions

---

## ✅ Validación

### Tests ejecutados

1. ✅ Script de diagnóstico local (navegador visible)  
2. ✅ Notebook con método simplificado (headless)  
3. ✅ Extracción manual de tasas confirmadas: Compra=61.30, Venta=64.05

### Checklist pre-deploy

- [x] Código simplificado y testeado localmente  
- [x] IDs correctos verificados con inspección de página  
- [x] Anti-detección mantenida para CI/CD  
- [x] Timeouts ajustados (30s page load, 10s implicit wait)  
- [ ] Deploy a GitHub Actions pendiente  
- [ ] Validación en producción pendiente

---

## 📊 Métricas del Incidente

| Métrica | Valor |
|--------|-------|
| **Tiempo fuera de servicio** | ~4 días (viernes a martes) |
| **Ejecuciones fallidas** | ~10 intentos automáticos |
| **Tiempo de diagnóstico** | ~2 horas |
| **Tiempo de fix** | ~30 minutos |
| **Complejidad reducida** | 50% menos código |

---

## 🎓 Lecciones Aprendidas

### 1. Arquitectura de Banco Popular

- **Patrón identificado:** Migración progresiva a arquitectura modal  
- **Todos los elementos de divisas** ahora usan sufijo `_modal`  
- **Incluso en páginas estáticas** los IDs son `_modal`

### 2. Estrategia de debugging

✅ **Funcionó bien:**

- Script de diagnóstico con inspección interactiva  
- Búsqueda por patrones XPath (`contains(@id, 'dolar')`)  
- Screenshots + HTML source para análisis offline  
- Notebook incremental para aislar problemas  

❌ **No funcionó:**

- Asumir que el problema era de GitHub Actions  
- Confiar en timeouts default de Selenium  
- Complejidad innecesaria con múltiples métodos de fallback

### 3. Principios de diseño

- **KISS over Clever:** Un método simple > dos métodos complejos con fallback  
- **Fail fast:** Timeouts de 30s, no 120s  
- **Inspect don't assume:** Siempre verificar estructura actual del sitio

---

## 🔮 Recomendaciones Futuras

### Prevención

1. **Monitoring proactivo:** Alertas cuando GitHub Actions falla 2+ días seguidos  
2. **Validation test diario:** Además del scraper, ejecutar validation de IDs  
3. **Changelog tracking:** Documentar cada cambio de Banco Popular

### Mejoras técnicas

```python
# TODO: Implementar fallback resiliente
def get_usd_exchange_rate():
    \"\"\"
    Intenta múltiples variantes de IDs conocidos:
    - compra_peso_dolar_modal (actual)
    - compra_peso_dolar_desktop (legacy)
    - Cualquier input con value ~60-65 y class='peso dolar'
    \"\"\"
```

### Proceso

- **Cuando falle en Actions 2+ veces:** Ejecutar diagnostic notebook ANTES de investigar infraestructura  
- **Cuando Banco Popular cambie sitio:** Actualizar este doc con nuevos selectores  
- **Guardar screenshots históricos:** Para comparar cambios visuales del sitio

---

## 📎 Archivos Relacionados

- `src/scraper.py` - Código actualizado  
- `notebook/test_scraper.ipynb` - Tests de validación  
- `empresarial_page_inspection.png` - Screenshot del sitio actual  
- `empresarial_page_source.html` - HTML source para referencia

---

## 🚀 Próximos Pasos

1. [ ] Deploy a producción (git push)  
2. [ ] Trigger manual en GitHub Actions  
3. [ ] Validar que extrae tasas correctamente  
4. [ ] Monitorear próximas 3 ejecuciones automáticas  
5. [ ] Actualizar documentación si hay edge cases

---

**Documentado por:** Gil  
**Fecha:** 2026-02-11  
**Commit relacionado:** `fix: update to modal-based IDs after Banco Popular site change`

