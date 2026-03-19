# -*- coding: utf-8 -*-
from odoo import fields, models


class XCanalVentas(models.Model):
    _name = 'x.canal.ventas'
    _description = 'Canal de Ventas'
    _order = 'name'

    name = fields.Char(string='Nombre', required=True)
    active = fields.Boolean(default=True)
