# -*- coding: utf-8 -*-
from odoo import models, fields


class ProductProduct(models.Model):
    _inherit = 'product.product'

    history_sale_ids = fields.One2many(
        'mgc.product.history.line', 'product_id',
        string='Sales History Lines',
        domain=[('history_type', 'in', ('sale', 'pos'))]
    )

    history_purchase_ids = fields.One2many(
        'mgc.product.history.line', 'product_id',
        string='Purchase History Lines',
        domain=[('history_type', '=', 'purchase')]
    )
