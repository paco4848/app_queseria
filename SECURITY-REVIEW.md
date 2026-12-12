# Informe de auditoría de seguridad

## Alcance y límites

Revisión de los archivos fuente y de configuración identificados en el repositorio: backend Python/FastAPI, modelos, esquemas y servicios SQLAlchemy, `index.html`, empaquetado de escritorio y dependencias. Se excluyeron los artefactos generados de `build/`, `dist/` y `venv/`. No se inspeccionó `.env` para evitar divulgar configuración potencialmente sensible. `Quesos.db` no estaba disponible para revisión.

Los hallazgos son los problemas confirmados durante esta revisión; la ausencia de hallazgos adicionales en una categoría no equivale a certificar que esté libre de riesgos.

## Resumen de hallazgos

| # | Severity | File | Lines | Vulnerability | Confidence |
|---|----------|------|-------|---------------|------------|
| 1 | 🟠 HIGH | `SCR/Core/config.py`, `SCR/Core/security.py` | config.py:6; security.py:25, 34-40 | Secreto JWT conocido y predeterminado | 9/10 |
| 2 | 🟠 HIGH | `index.html`, `SCR/Schemas/receipt.py` | index.html:1326, 1338-1346, 1504-1537; receipt.py:12-13 | XSS almacenado al imprimir recibos con cheque | 9/10 |
| 3 | 🟡 MEDIUM | `seed.py` | 17-28, 99-100 | Contraseña predeterminada fija para usuarios activos | 8/10 |
| 4 | 🟡 MEDIUM | `main.py` | 28-31, 72-74, 151-153, 209-211 | Endpoints de consulta sin autenticación | 8/10 |

## Hallazgos detallados

### [VULN-01] Secreto JWT conocido y predeterminado

- **Título y Severidad:** Firma JWT con secreto conocido — Alta.
- **Ubicación exacta:** `SCR/Core/config.py:6`; uso en `SCR/Core/security.py:25, 34-40`.
- **Descripción técnica del problema:** La configuración establece `"queso"` como secreto predeterminado para firmar y validar JWT. Un atacante que conozca ese valor puede fabricar un token válido con el `sub` de un usuario activo; la dependencia de autenticación confía en dicho `sub`.
- **Impacto / Escenario de explotación:** Quien alcance la API y conozca el nombre de un usuario activo puede falsificar su identidad y realizar operaciones protegidas. El servidor de escritorio está limitado a loopback, lo que reduce el alcance a clientes capaces de acceder localmente al equipo.
- **Código vulnerable:**

  ```python
  # SCR/Core/config.py
  SECRET_KEY: str = "queso"

  # SCR/Core/security.py
  return jwt.encode(to_encode, settings.SECRET_KEY, algorithm=settings.ALGORITHM)
  payload = jwt.decode(token, settings.SECRET_KEY, algorithms=[settings.ALGORITHM])
  ```

- **Corrección recomendada (código seguro):** Hacer que la clave sea obligatoria y provista desde un secreto externo; al faltar o no cumplir la longitud mínima, la aplicación debe fallar al iniciar.

  ```python
  from pydantic import Field

  class Settings(BaseSettings):
      SECRET_KEY: str = Field(..., min_length=32)
  ```

  Generar el valor criptográficamente fuera del código y rotarlo para invalidar tokens previamente firmados con la clave conocida.

### [VULN-02] XSS almacenado al imprimir recibos con cheque

- **Título y Severidad:** Campos de cheque insertados sin escape en HTML — Alta.
- **Ubicación exacta:** `index.html:1326, 1338-1346`; campos de entrada en `index.html:1504-1537`; esquema en `SCR/Schemas/receipt.py:12-13`.
- **Descripción técnica del problema:** `cheque_number` y `cheque_bank` son valores de texto aceptados por la API e interpolados directamente en una plantilla HTML asignada a `innerHTML`. Un valor que contenga marcado o atributos de evento puede ejecutar JavaScript al imprimir el recibo.
- **Impacto / Escenario de explotación:** Un recibo creado con contenido malicioso puede ejecutar un script cuando otro usuario lo imprime. El código corre en el origen de la aplicación y puede acceder al token almacenado en `localStorage` y realizar solicitudes autenticadas contra la API.
- **Código vulnerable:**

  ```javascript
  <strong>OBSERVACIONES:</strong><br>${r.payment_type === 'cheque' ? `Cheque N°: ${r.cheque_number || '-'} (${r.cheque_bank || '-'})` : 'Ninguna'}

  printArea.innerHTML = `
      <div style="display: flex; justify-content: space-between; width: 100%; padding: 15px;">
          ${ticketTemplate("ORIGINAL")}
          ${ticketTemplate("DUPLICADO")}
      </div>
  `;
  ```

- **Corrección recomendada (código seguro):** Preferir construir nodos y asignar los valores de usuario mediante `textContent`, sin insertar esos valores dentro de cadenas HTML. Como mitigación puntual para texto interpolado en la plantilla, escapar todos los caracteres HTML especiales:

  ```javascript
  const escapeHTML = (value) =>
      String(value).replace(/[&<>"']/g, (char) => ({
          "&": "&amp;",
          "<": "&lt;",
          ">": "&gt;",
          '"': "&quot;",
          "'": "&#39;"
      })[char]);

  `Cheque N°: ${escapeHTML(r.cheque_number || "-")} (${escapeHTML(r.cheque_bank || "-")})`
  ```

  Aplicar el escape a cada dato no confiable interpolado por `ticketTemplate`; no usarlo como sustituto de `textContent` cuando se pueda construir el DOM con nodos.

### [VULN-03] Contraseña predeterminada fija para usuarios activos

- **Título y Severidad:** Contraseña fija para cuentas activas — Media.
- **Ubicación exacta:** `seed.py:17-28, 99-100`.
- **Descripción técnica del problema:** Al ejecutar el inicializador, se crean usuarios activos con la misma contraseña literal `"123456"`. La contraseña es conocida por quien tenga acceso al código y no se exige cambiarla.
- **Impacto / Escenario de explotación:** En instalaciones inicializadas mediante `python seed.py`, quien alcance la API puede iniciar sesión con una cuenta predeterminada y obtener acceso autenticado. El servidor de escritorio escucha en loopback, limitando la exposición a clientes locales.
- **Código vulnerable:**

  ```python
  users_data = [
      {"username": "verogastaldi", "name": "Vero Gastaldi"},
      {"username": "lorenaamaya", "name": "Lorena Amaya"}
  ]

  hashed_password=get_password_hash("123456")
  ```

- **Corrección recomendada (código seguro):** Solicitar una contraseña durante el aprovisionamiento inicial y nunca distribuir cuentas con una contraseña fija:

  ```python
  import getpass

  password = getpass.getpass("Defina la contraseña inicial: ")
  hashed_password = get_password_hash(password)
  ```

  Usar el hash resultante al crear las cuentas y exigir el cambio de contraseña en el primer acceso si el flujo de la aplicación lo permite.

### [VULN-04] Endpoints de consulta sin autenticación

- **Título y Severidad:** Endpoints de consulta públicos — Media.
- **Ubicación exacta:** `main.py:28-31, 72-74, 151-153, 209-211`.
- **Descripción técnica del problema:** Las rutas de consulta de variedades, lotes y recibos no dependen de `get_current_user`. La respuesta de recibos incluye datos comerciales y campos de cheque. La política CORS permite cualquier origen; por ello, clientes locales y, según las restricciones del navegador, páginas web podrían intentar leer esos datos sin token.
- **Impacto / Escenario de explotación:** Un proceso local no autenticado puede leer el historial de ventas, clientes y datos de cheques. Un sitio web abierto en el mismo equipo podría intentar acceder a la API mediante el navegador; la viabilidad depende de las protecciones de acceso a servicios locales del navegador.
- **Código vulnerable:**

  ```python
  app.add_middleware(
      CORSMiddleware,
      allow_origins=["*"],
      allow_credentials=True,
      allow_methods=["*"],
      allow_headers=["*"],
  )

  @app.get("/receipts/", response_model=List[ReceiptResponse])
  def get_receipts(db: Session = Depends(get_db)):
      return db.query(Receipt).all()
  ```

- **Corrección recomendada (código seguro):** Proteger las rutas de consulta igual que las operaciones que ya requieren autenticación:

  ```python
  @app.get("/receipts/", response_model=List[ReceiptResponse])
  def get_receipts(
      db: Session = Depends(get_db),
      current_user: User = Depends(get_current_user),
  ):
      return db.query(Receipt).all()
  ```

  Aplicar la dependencia a las otras rutas de consulta. Restringir CORS al origen exacto de la interfaz si es necesario, o eliminar CORS si no se necesita; no combinar comodín de orígenes con credenciales.

## Plan de remediación priorizado

1. Eliminar el secreto JWT predeterminado, exigir una clave secreta externa y rotarla.
2. Corregir el XSS de recibos impresos, evitando HTML construido con datos no confiables.
3. Exigir autenticación en todas las rutas de lectura y restringir CORS.
4. Sustituir la contraseña fija del inicializador por aprovisionamiento seguro.
