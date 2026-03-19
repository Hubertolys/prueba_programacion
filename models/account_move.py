# -*- coding: utf-8 -*-
import io
import base64

from odoo import api, fields, models

try:
    import qrcode
except ImportError:
    qrcode = None


class AccountMove(models.Model):
    _inherit = 'account.move'

    # -------------------------------------------------------------------------
    # Tarea 5: Número de serie y correlativo
    # -------------------------------------------------------------------------
    x_serie = fields.Char(
        string='Número de Serie',
        compute='_compute_x_serie_correlativo',
        store=True,
    )
    x_correlativo = fields.Char(
        string='Número Correlativo',
        compute='_compute_x_serie_correlativo',
        store=True,
    )

    @api.depends('name')
    def _compute_x_serie_correlativo(self):
        for move in self:
            name = (move.name or '').strip()
            if not name or name == '/':
                move.x_serie = False
                move.x_correlativo = False
                continue

            # --- Formato con barras: FV/2019/0001, INV/2024/00001 ---
            slash_parts = name.split('/')
            if len(slash_parts) >= 2:
                move.x_serie = ''.join(slash_parts[:-1])
                raw = slash_parts[-1].strip()
                move.x_correlativo = raw.zfill(8) if raw.isdigit() else raw
                continue

            # --- Formato con guión: F001-00000001, BBOL-00000001, B BOL-00000001 ---
            dash_pos = name.rfind('-')
            if dash_pos != -1:
                serie_part = name[:dash_pos].strip().replace(' ', '')
                corr_part = name[dash_pos + 1:].strip()
                move.x_serie = serie_part
                move.x_correlativo = corr_part.zfill(8) if corr_part.isdigit() else corr_part
                continue

            # --- Sin separador reconocido ---
            move.x_serie = name
            move.x_correlativo = False

    # -------------------------------------------------------------------------
    # Tarea 6: Canal de ventas
    # -------------------------------------------------------------------------
    x_canal_ventas_id = fields.Many2one(
        comodel_name='x.canal.ventas',
        string='Canal de ventas',
    )

    # -------------------------------------------------------------------------
    # Tarea 7: Fecha de emisión (con hora)
    # -------------------------------------------------------------------------
    x_fecha_emision = fields.Datetime(
        string='Fecha de emisión',
    )

    # -------------------------------------------------------------------------
    # Tarea 4: Total cantidades de línea y código QR
    # -------------------------------------------------------------------------
    x_total_qty_lines = fields.Float(
        string='Total Cantidades de Línea',
        compute='_compute_x_total_qty_lines',
        store=True,
        help='Sumatoria de las cantidades de cada línea de producto',
    )
    x_qr_invoice = fields.Binary(
        string='QR Factura',
        compute='_compute_x_qr_invoice',
        store=True,
        attachment=False,
    )

    @api.depends('invoice_line_ids.quantity', 'invoice_line_ids.display_type')
    def _compute_x_total_qty_lines(self):
        for move in self:
            move.x_total_qty_lines = sum(
                line.quantity
                for line in move.invoice_line_ids
                if line.display_type == 'product'
            )

    @api.depends('name', 'partner_id.name', 'invoice_date', 'x_total_qty_lines', 'amount_total')
    def _compute_x_qr_invoice(self):
        for move in self:
            if move.name and move.name != '/':
                qr_string = '|'.join([
                    move.name or '',
                    move.partner_id.name or '',
                    str(move.invoice_date or ''),
                    str(move.x_total_qty_lines),
                    str(move.amount_total),
                ])
                move.x_qr_invoice = self._generate_qr_code_onboarding(qr_string)
            else:
                move.x_qr_invoice = False

    # -------------------------------------------------------------------------
    # Tarea 9: Many2many de transferencias (stock.picking)
    # -------------------------------------------------------------------------
    x_picking_ids = fields.Many2many(
        comodel_name='stock.picking',
        string='Transferencias relacionadas',
        compute='_compute_x_picking_ids',
        help='Todas las transferencias (stock.picking) del pedido de venta '
             'que originó esta factura.',
    )

    @api.depends('invoice_line_ids.sale_line_ids.order_id.picking_ids')
    def _compute_x_picking_ids(self):
        for move in self:
            sale_orders = move.invoice_line_ids.sale_line_ids.order_id
            move.x_picking_ids = sale_orders.picking_ids

    def _generate_qr_code_onboarding(self, qr_string):
        """Genera imagen PNG del QR en base64 usando el string proporcionado."""
        if not qrcode:
            return False
        qr = qrcode.QRCode(version=4, box_size=4, border=1)
        qr.add_data(qr_string)
        qr.make(fit=True)
        img = qr.make_image()
        buffer = io.BytesIO()
        img.save(buffer, format='PNG')
        img_str = base64.b64encode(buffer.getvalue())
        return img_str
