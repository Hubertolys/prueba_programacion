# -*- coding: utf-8 -*-
{
    'name': 'Prueba de Programación Odoo',
    'version': '18.0.1.0.0',
    'category': 'Custom',
    'summary': 'Módulo de prueba técnica: POS + Account customizations',
    'description': """
Prueba de Programación Odoo 18
==============================

Módulo único que implementa:

1.  [POS]     Columna "Idioma" en el listado de clientes del POS.
2.  [POS]     Alerta cuando se selecciona un producto con precio S/ 0.0.
3.  [POS]     Botón "Boleta" en PaymentScreen que muestra el monto total.
4.  [Account] Código QR en el reporte impreso de la factura.
5.  [Account] Campos Número de Serie y Número Correlativo en la factura.
6.  [Account] Campo "Canal de ventas" (nuevo modelo con datos iniciales).
7.  [Account] Ocultar "Fecha de factura", reemplazar por "Fecha de emisión" (con hora).
8.  [Account] Cambios de los puntos 5, 6 y 7 reflejados en el reporte impreso.
9.  [Account] Campo Many2many con todas las transferencias (stock.picking)
              relacionadas al pedido de venta que originó la factura.
    """,
    'author': 'Hubert',
    'depends': [
        'point_of_sale',
        'account',
        'sale_management',
        'sale_stock',
    ],
    'data': [
        'security/ir.model.access.csv',
        'data/canal_ventas_data.xml',
        'views/account_move_views.xml',
        'report/report_invoice_inherit.xml',
    ],
    'assets': {
        'point_of_sale._assets_pos': [
            'prueba_programacion/static/src/js/product_screen_patch.js',
            'prueba_programacion/static/src/js/payment_screen_patch.js',
            'prueba_programacion/static/src/xml/partner_list_patch.xml',
            'prueba_programacion/static/src/xml/partner_line_patch.xml',
            'prueba_programacion/static/src/xml/payment_screen_patch.xml',
        ],
    },
    'installable': True,
    'application': False,
    'auto_install': False,
    'license': 'LGPL-3',
}
