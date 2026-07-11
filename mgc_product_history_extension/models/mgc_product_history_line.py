# -*- coding: utf-8 -*-
from odoo import models, fields, api, tools


class MGCProductHistoryLine(models.Model):
    _name = 'mgc.product.history.line'
    _description = 'Product Transaction History Line'
    _auto = False
    _order = 'date desc'

    product_tmpl_id = fields.Many2one('product.template', string='Product Template', readonly=True)
    product_id = fields.Many2one('product.product', string='Product Variant', readonly=True)
    date = fields.Datetime(string='Date', readonly=True)
    history_type = fields.Selection([
        ('sale', 'Sale Order'),
        ('purchase', 'Purchase Order'),
        ('pos', 'Point of Sale')
    ], string='Type', readonly=True)

    reference = fields.Char(string='Order', readonly=True)
    description = fields.Char(string='Description', readonly=True)
    price_unit = fields.Float(string='Unit Price', readonly=True)
    quantity = fields.Float(string='Quantity', readonly=True)
    price_subtotal = fields.Float(string='Total / Subtotal', readonly=True)

    def init(self):
        """ Initialize the PostgreSQL view to aggregate data with high performance. """
        tools.drop_view_if_exists(self.env.cr, self._table)

        # Check if point_of_sale is installed
        pos_installed = self.env['ir.module.module'].search(
            [('name', '=', 'point_of_sale'), ('state', '=', 'installed')])

        query_sale = """
            SELECT 
                sol.id * 10 + 1 as id,
                pt.id as product_tmpl_id,
                sol.product_id as product_id,
                so.date_order as date,
                'sale' as history_type,
                so.name as reference,
                sol.name as description, -- Type: text
                sol.price_unit as price_unit,
                sol.product_uom_qty as quantity,
                sol.price_subtotal as price_subtotal
            FROM sale_order_line sol
            JOIN sale_order so ON sol.order_id = so.id
            JOIN product_product pp ON sol.product_id = pp.id
            JOIN product_template pt ON pp.product_tmpl_id = pt.id
            WHERE so.state IN ('sale', 'done')
        """

        query_purchase = """
            SELECT 
                pol.id * 10 + 2 as id,
                pt.id as product_tmpl_id,
                pol.product_id as product_id,
                po.date_order as date,
                'purchase' as history_type,
                po.name as reference,
                pol.name as description, -- Type: text
                pol.price_unit as price_unit,
                pol.product_qty as quantity,
                pol.price_subtotal as price_subtotal
            FROM purchase_order_line pol
            JOIN purchase_order po ON pol.order_id = po.id
            JOIN product_product pp ON pol.product_id = pp.id
            JOIN product_template pt ON pp.product_tmpl_id = pt.id
            WHERE po.state IN ('purchase', 'done')
        """

        # Ici, on utilise ->> 'en_US' ou ->> 'fr_FR' pour extraire le TEXTE brut du champ JSONB de Odoo 16
        # Si le champ n'existe pas dans la langue, on fait un COALESCE avec la version textuelle brute
        query_pos = """
            SELECT 
                posl.id * 10 + 3 as id,
                pt.id as product_tmpl_id,
                posl.product_id as product_id,
                poso.date_order as date,
                'pos' as history_type,
                poso.name as reference,
                COALESCE(pt.name ->> 'fr_FR', pt.name ->> 'en_US', pt.name::text) as description, -- Converti en text
                posl.price_unit as price_unit,
                posl.qty as quantity,
                (posl.price_unit * posl.qty) as price_subtotal
            FROM pos_order_line posl
            JOIN pos_order poso ON posl.order_id = poso.id
            JOIN product_product pp ON posl.product_id = pp.id
            JOIN product_template pt ON pp.product_tmpl_id = pt.id
            WHERE poso.state IN ('paid', 'done', 'invoiced')
        """ if pos_installed else """
            SELECT 
                NULL::int as id, NULL::int as product_tmpl_id, NULL::int as product_id, 
                NULL::timestamp as date, NULL::varchar as history_type, NULL::varchar as reference, 
                NULL::text as description, NULL::numeric as price_unit, NULL::numeric as quantity, NULL::numeric as price_subtotal
            WHERE FALSE
        """

        self.env.cr.execute(f"""
            CREATE OR REPLACE VIEW {self._table} AS (
                {query_sale}
                UNION ALL
                {query_purchase}
                UNION ALL
                {query_pos}
            )
        """)
