# Formulario de novedades → Google Sheets

El formulario del pie de página (nombre, correo y casilla de aviso de privacidad) guarda
cada contacto como una fila en una hoja de Google Sheets. Es gratis y no tiene límite práctico.
Usa la cuenta de Google que prefieras: la hoja y los contactos quedan solo en esa cuenta.

## 1. Crea la hoja

1. Entra a <https://sheets.google.com> con la cuenta de Google que quieras usar.
2. Crea una hoja en blanco y ponle de nombre, por ejemplo, `ZAVALA · Contactos`.

## 2. Pega el código

1. En la hoja: menú **Extensiones → Apps Script**.
2. Borra lo que aparece en el editor y pega todo este código:

```javascript
// Recibe el formulario de novedades del sitio de ZAVALA, lo guarda en la hoja "Contactos"
// y te manda un correo de aviso por cada suscripción nueva.
const HOJA = 'Contactos';
// Correo que recibe el aviso. Déjalo vacío ('') para recibirlo en la cuenta dueña de esta hoja.
const AVISAR_A = '';

function doPost(e) {
  const p = (e && e.parameter) || {};
  if (p.empresa) return respuesta_(true);            // campo trampa: lo llenan solo los robots
  const nombre = limpiar_(p.nombre, 100);
  const correo = limpiar_(p.correo, 200).toLowerCase();
  if (!nombre || !/^[^@\s]+@[^@\s]+\.[^@\s]+$/.test(correo) || p.acepto !== 'si') return respuesta_(false);

  const candado = LockService.getScriptLock();
  candado.waitLock(10000);
  try {
    const libro = SpreadsheetApp.getActiveSpreadsheet();
    const hoja = libro.getSheetByName(HOJA) || libro.insertSheet(HOJA);
    if (hoja.getLastRow() === 0) hoja.appendRow(['Fecha', 'Nombre', 'Correo', 'Página', 'Aceptó aviso']);
    hoja.appendRow([new Date(), nombre, correo, limpiar_(p.pagina, 200), 'Sí']);
  } finally {
    candado.releaseLock();
  }
  avisar_(nombre, correo, limpiar_(p.pagina, 200));
  return respuesta_(true);
}

// Correo de aviso (si falla, la suscripción ya quedó guardada en la hoja).
function avisar_(nombre, correo, pagina) {
  try {
    MailApp.sendEmail(AVISAR_A || Session.getEffectiveUser().getEmail(),
      'ZAVALA · Nueva suscripción: ' + nombre,
      nombre + ' (' + correo + ') se apuntó a las novedades desde ' + (pagina || 'el sitio') + '.\n\n' +
      'Ver la hoja: ' + SpreadsheetApp.getActiveSpreadsheet().getUrl());
  } catch (err) {
    console.error(err);
  }
}

// Quita espacios, recorta y evita que un texto se interprete como fórmula en la hoja.
function limpiar_(valor, max) {
  const t = String(valor || '').trim().slice(0, max);
  return /^[=+\-@]/.test(t) ? "'" + t : t;
}

function respuesta_(ok) {
  return ContentService.createTextOutput(JSON.stringify({ ok: ok }))
    .setMimeType(ContentService.MimeType.JSON);
}
```

3. Guarda (ícono de disquete).

## 3. Publícalo como aplicación web

1. Botón azul **Implementar → Nueva implementación**.
2. En el engrane, elige **Aplicación web**.
3. **Ejecutar como:** Yo (tu cuenta). **Quién tiene acceso:** Cualquier usuario.
4. **Implementar**. Google te pedirá autorizar: elige tu cuenta → *Configuración avanzada* →
   *Ir a … (no seguro)* → **Permitir**. Es tu propio código; el aviso sale porque Google no lo ha revisado.
5. Copia la **URL de la aplicación web**. Termina en `/exec`.

## 4. Conéctalo al sitio

Pega esa URL en `_fuente/build.py`, en la línea `FORM_URL = …`, y vuelve a generar:

```bash
FORM_URL="https://script.google.com/macros/s/…/exec" python3 _fuente/build.py
```

O simplemente pásale la URL a quien mantiene el sitio.

Si algún día cambias el código, usa **Implementar → Administrar implementaciones → Editar →
Versión: nueva** para que la URL siga siendo la misma.

## 5. Aviso por correo de cada suscripción

El código de arriba ya incluye el aviso (función `avisar_`). Si tu hoja tiene una versión anterior
del código, sin aviso:

1. En la hoja: **Extensiones → Apps Script**, borra todo y pega el código completo de arriba.
   Si quieres el aviso en otro correo, escríbelo en `AVISAR_A` (por ejemplo `'zavalaa.mexico@gmail.com'`).
2. Guarda (disquete).
3. **Implementar → Administrar implementaciones →** lápiz **Editar → Versión: Nueva versión → Implementar**.
   No uses «Nueva implementación»: cambiaría la URL y el formulario dejaría de llegar.
4. Google pedirá autorizar un permiso nuevo («Enviar correo electrónico en tu nombre»): elige tu
   cuenta → *Configuración avanzada* → *Ir a … (no seguro)* → **Permitir**.
5. Activa las notificaciones de la app de Gmail en tu teléfono para que el aviso te llegue al momento.
   Gmail permite unos 100 correos de este tipo al día, más que suficiente.
