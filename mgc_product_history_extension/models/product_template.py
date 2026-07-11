# -*- coding: utf-8 -*-
from odoo import models, fields


class ProductTemplate(models.Model):
    _inherit = 'product.template'

    history_sale_ids = fields.One2many(
        'mgc.product.history.line', 'product_tmpl_id',
        string='Sales History Lines',
        domain=[('history_type', 'in', ('sale', 'pos'))]
    )

    history_purchase_ids = fields.One2many(
        'mgc.product.history.line', 'product_tmpl_id',
        string='Purchase History Lines',
        domain=[('history_type', '=', 'purchase')]
    )
