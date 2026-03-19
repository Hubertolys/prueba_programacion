# Prueba de Programación — Odoo 18

Módulo único (`prueba_programacion`) que implementa **9 funcionalidades personalizadas** sobre los módulos `point_of_sale` y `account` de Odoo 18.
**Importante**
El modulo se llama prueba_programacion, es muy importante que tenga ese nombre
---

## Requisitos previos

### 1. Dependencia Python

```bash
pip install qrcode[pil]
```

> Si no se instala, el campo QR (Tarea 4) simplemente quedará vacío sin romper el módulo.

### 2. Módulos Odoo que deben estar instalados

| Módulo | Requerido para |
|--------|----------------|
| `point_of_sale` | Tareas 1, 2 y 3 |
| `account` | Tareas 4 al 8 |
| `sale_management` | Facturas desde órdenes de venta |
| `sale_stock` | Tarea 9 (transferencias de almacén) |

---

## Instalación

1. Clonar o copiar la carpeta `prueba_programacion` dentro de un directorio que esté registrado en el `addons_path` del archivo `odoo.conf`:

   ```ini
   addons_path = ..., /ruta/a/tu/directorio
   ```

2. Reiniciar el servidor Odoo.

3. Activar el **modo desarrollador**: `Ajustes → Activar modo desarrollador`.

4. Ir a **Aplicaciones → Actualizar lista de aplicaciones**.

5. Buscar **"Prueba de Programación Odoo"** e instalar.

---

## Funcionalidades implementadas

### Tarea 1 — Columna "Idioma" en lista de clientes del POS

**Cómo verificarlo:** Abrir el POS → iniciar sesión → ir a la pantalla de clientes. Aparece la columna **Idioma** mostrando el código de idioma de cada contacto (ej: `es_PE`, `en_US`).

**Implementación:**
- El campo `lang` ya viene en el payload del POS por defecto, no requiere carga adicional.
- Parches OWL: `partner_list_patch.xml` (cabecera de tabla) y `partner_line_patch.xml` (filas).
- Funciona tanto en vista de escritorio (columna de tabla) como en vista móvil.

---

### Tarea 2 — Alerta y bloqueo cuando un producto tiene precio S/ 0.00

**Cómo verificarlo:** En el POS, intentar agregar un producto con precio `0.00`. Aparece un diálogo de advertencia con el nombre del producto y el producto **no se agrega** al pedido.

**Implementación:**
- Parche JS: `product_screen_patch.js`
- Método parcheado: `ProductScreen.prototype.addProductToOrder`
- Si `product.lst_price === 0` → se muestra `AlertDialog` y se retorna sin llamar a `super`, bloqueando la adición.

---

### Tarea 3 — Botón "Boleta" en la pantalla de pago

**Cómo verificarlo:** En el POS, agregar productos al pedido y pasar a la pantalla de pago. Aparece el botón **Boleta**. Al hacer clic, se muestra una ventana con el **monto total a pagar** del pedido.

> Después de cerrar el diálogo, seleccionar el método de pago (Efectivo / Tarjeta) y hacer clic en **Validar** para completar el pago normalmente.

**Implementación:**
- Método: `clickBoleta()` en `payment_screen_patch.js`
- Usa `order.get_total_with_tax()` y `formatCurrency` para mostrar el monto formateado.
- Plantilla XML: `payment_screen_patch.xml` → hereda `PaymentScreenButtons`.

---

### Tarea 4 — Código QR en el reporte impreso de la factura

**Cómo verificarlo:** Confirmar una factura de venta e imprimir el reporte. Al pie del documento aparece el código QR.

**Contenido del QR** (campos separados por `|`):
```
Número Factura | Nombre Cliente | Fecha Factura | Total Cantidades | Total a Pagar
```

**Implementación:**
- Campos en `account.move`:
  - `x_total_qty_lines` — Float compute+store: suma de cantidades de líneas de producto.
  - `x_qr_invoice` — Binary compute+store: imagen PNG del QR en base64.
- Librería: `qrcode` (version=4, box_size=4, border=1).
- Reporte: `report_invoice_inherit.xml` hereda `account.report_invoice_document`.

---

### Tarea 5 — Número de Serie y Número Correlativo

**Cómo verificarlo:** Abrir una factura confirmada → pestaña **Otra información**. Aparecen los campos **Número de Serie** y **Número Correlativo** (readonly).

**Cómo se extraen** (soporta múltiples formatos):

| Formato del `name` | Serie | Correlativo |
|--------------------|-------|-------------|
| `FV/2019/0001` | `FV2019` | `00000001` |
| `INV/2024/00005` | `INV2024` | `00000005` |
| `F001-00000001` | `F001` | `00000001` |
| `BBOL-00000001` | `BBOL` | `00000001` |
| `B BOL-00000001` | `BBOL` | `00000001` |

- Si el nombre contiene `/`: se une todo excepto la última parte (serie) y la última parte se rellena con ceros a 8 dígitos (correlativo).
- Si el nombre contiene `-`: se usa el último guión como separador; la parte izquierda (sin espacios) es la serie y la parte derecha es el correlativo.

---

### Tarea 6 — Canal de Ventas

**Cómo verificarlo:** Abrir o crear una factura → pestaña **Otra información**. Debajo del campo **Vendedor** aparece el campo **Canal de ventas** con un desplegable.

**Datos iniciales cargados al instalar:**
- Tienda Física
- Online / E-commerce
- Teléfono
- Distribuidor
- Mayorista

**Implementación:**
- Nuevo modelo: `x.canal.ventas` (`x_canal_ventas.py`)
- Campo en `account.move`: `x_canal_ventas_id` (Many2one)
- Datos: `data/canal_ventas_data.xml`

---

### Tarea 7 — Fecha de Emisión (reemplaza Fecha de Factura en el formulario)

**Cómo verificarlo:** Abrir el formulario de una factura. En la cabecera derecha ya no aparece "Fecha de Factura" sino **"Fecha de emisión"**, que incluye fecha y hora.

**Implementación:**
- Campo: `x_fecha_emision` (Datetime) en `account.move`.
- El campo `invoice_date` original se mantiene **oculto** (no eliminado) para que Odoo siga calculando vencimientos y términos de pago internamente.
- XPath en `account_move_views.xml`: reemplaza labels y fields usando índices numéricos `[1]` y `[2]` (Odoo 18 no permite `@string` ni `@placeholder` como selectores), procesados de mayor a menor índice para evitar desplazamientos.

---

### Tarea 8 — Cambios de Tareas 5, 6 y 7 reflejados en el reporte impreso

**Cómo verificarlo:** Imprimir el reporte de una factura confirmada. El documento mostrará:

- **Número de Serie** y **Número Correlativo** en la cabecera.
- **Canal de ventas** junto a los datos del vendedor.
- **Fecha de emisión** en lugar de "Invoice Date" (con fallback a `invoice_date` si está vacío).
- **Código QR** (Tarea 4) al pie del reporte.

**Implementación:** `report/report_invoice_inherit.xml` hereda `account.report_invoice_document`.

---

### Tarea 9 — Transferencias relacionadas (Many2many de `stock.picking`)

**Cómo verificarlo:**
1. Crear un pedido de venta con productos de tipo almacenable.
2. Confirmar el pedido → se genera una transferencia de entrega.
3. Facturar el pedido.
4. Abrir la factura → pestaña **Otra información**. Aparece el grupo **"Transferencias relacionadas"** con las transferencias listadas como etiquetas cliqueables.

**Implementación:**
- Campo: `x_picking_ids` (Many2many compute sin `store`) en `account.move`.
- Ruta de cómputo: `invoice_line_ids → sale_line_ids → order_id → picking_ids`.
- Solo visible en facturas de venta (`out_invoice`, `out_refund`).
- Widget: `many2many_tags` con apertura directa de cada transferencia.
- Al no tener `store`, siempre refleja el estado actual sin tabla de relación adicional.

---

## Estructura del módulo

```
prueba_programacion/
├── __manifest__.py
├── __init__.py
├── models/
│   ├── __init__.py
│   ├── account_move.py           # Tareas 4–9: todos los campos de account.move
│   └── x_canal_ventas.py         # Tarea 6: modelo Canal de Ventas
├── views/
│   └── account_move_views.xml    # Tareas 5, 6, 7, 9: herencia del formulario
├── data/
│   └── canal_ventas_data.xml     # Tarea 6: datos iniciales
├── report/
│   └── report_invoice_inherit.xml  # Tareas 4, 8: herencia del reporte PDF
├── security/
│   └── ir.model.access.csv
└── static/src/
    ├── js/
    │   ├── product_screen_patch.js   # Tarea 2: alerta + bloqueo precio 0
    │   └── payment_screen_patch.js   # Tarea 3: botón Boleta
    └── xml/
        ├── partner_list_patch.xml    # Tarea 1: columna Idioma (cabecera)
        ├── partner_line_patch.xml    # Tarea 1: columna Idioma (filas)
        └── payment_screen_patch.xml  # Tarea 3: botón Boleta en PaymentScreen
```

---

## Notas técnicas

- **Odoo 18 — XPath:** Los atributos `@string` y `@placeholder` no están permitidos como selectores en vistas heredadas. Se usan únicamente `@name`, `@id`, `@for` e índices numéricos `[1]`, `[2]`.
- **Bundle POS:** `point_of_sale._assets_pos` (Odoo 18).
- **QR:** Si `qrcode` no está instalado, `x_qr_invoice` retorna `False` sin lanzar error.
- **`invoice_date`:** Permanece en el formulario como campo invisible para preservar la lógica de vencimientos y términos de pago de Odoo.
- **`x_picking_ids`:** Sin `store` — siempre actualizado al vuelo, sin overhead de tabla adicional.
