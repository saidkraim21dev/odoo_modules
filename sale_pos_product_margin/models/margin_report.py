from odoo import fields, models, tools


class ReportSalePosProductMargin(models.Model):
    _name = 'report.sale.pos.product.margin'
    _description = 'Marge Brute Ventes & PoS par Variante Produit'
    _auto = False
    _order = 'date desc'

    date = fields.Datetime(string='Date', readonly=True)
    source = fields.Selection([('sale', 'Vente Directe'),
                               ('pos', 'Point de Vente')], string='Source', readonly=True)
    order_ref = fields.Reference(
        selection=[
            ('sale.order', 'Commande de Vente'),
            ('pos.order', 'Commande PoS'),
        ],
        string='Commande',
        readonly=True
    )

    user_id = fields.Many2one('res.users', string='Vendeur', readonly=True)
    session_id = fields.Many2one('pos.session', string='Session PoS', readonly=True)

    product_id = fields.Many2one('product.product', string='Variante Produit', readonly=True)
    product_tmpl_id = fields.Many2one('product.template', string='Modèle Produit', readonly=True)

    qty_sold = fields.Float(string='Qté Vendue', readonly=True)
    sale_price_unit = fields.Float(string='Prix Vente Unit (HT)', readonly=True)
    cost_price_unit = fields.Float(string='Coût Unit (Produit)', readonly=True)

    total_sales = fields.Float(string='Total Vente (HT)', readonly=True)
    total_cost = fields.Float(string='Total Coût', readonly=True)
    margin = fields.Float(string='Marge Brute', readonly=True)

    payment_state = fields.Selection([
        ('paid', 'Payé'),
        ('not_paid', 'Non Payé / En attente')
    ], string='État Paiement', readonly=True)

    def action_open_order(self):
        self.ensure_one()
        res_model = self.order_ref._name
        res_id = self.order_ref.id
        return {
            'type': 'ir.actions.act_window',
            'name': self.order_ref or 'Commande Source',
            'res_model': res_model,
            'res_id': res_id,
            'view_mode': 'form',
            'target': 'current',
        }

    def init(self):
        tools.drop_view_if_exists(self.env.cr, self._table)

        # 1. Lecture des paramètres ir.config_parameter
        ICP = self.env['ir.config_parameter'].sudo()
        include_sale = ICP.get_param('sale_pos_product_margin.include_sale', False)
        include_pos = ICP.get_param('sale_pos_product_margin.include_pos', False)

        queries = []

        # 2. Requête Ventes Directes (Sale)
        if include_sale:
            queries.append("""
                SELECT
                    sol.id AS id,
                    so.date_order AS date,
                    'sale' AS source,
                    CONCAT('sale.order,', so.id) AS order_ref,

                    CASE 
                        WHEN so.invoice_status = 'invoiced' THEN 'paid'
                        ELSE 'not_paid'
                    END AS payment_state,

                    so.user_id AS user_id,
                    NULL::integer AS session_id,
                    sol.product_id AS product_id,
                    pp.product_tmpl_id AS product_tmpl_id,
                    pt.categ_id AS categ_id,
                    sol.qty_delivered AS qty_sold,
                    sol.price_reduce_taxexcl AS sale_price_unit,

                    COALESCE(
                        CAST(pp.standard_price ->> CAST(so.company_id AS text) AS numeric),
                        CAST(pp.standard_price ->> '1' AS numeric),
                        0.0
                    ) AS cost_price_unit,

                    (sol.qty_delivered * sol.price_reduce_taxexcl) AS total_sales,
                    (sol.qty_delivered * COALESCE(
                        CAST(pp.standard_price ->> CAST(so.company_id AS text) AS numeric),
                        CAST(pp.standard_price ->> '1' AS numeric),
                        0.0
                    )) AS total_cost,

                    ((sol.qty_delivered * sol.price_reduce_taxexcl) - 
                     (sol.qty_delivered * COALESCE(
                        CAST(pp.standard_price ->> CAST(so.company_id AS text) AS numeric),
                        CAST(pp.standard_price ->> '1' AS numeric),
                        0.0
                    ))) AS margin

                FROM sale_order_line sol
                JOIN sale_order so ON so.id = sol.order_id
                JOIN product_product pp ON pp.id = sol.product_id
                JOIN product_template pt ON pt.id = pp.product_tmpl_id
                WHERE so.state IN ('sale', 'done') 
                  AND sol.display_type IS NULL
            """)

        # 3. Requête Point de Vente (PoS)
        if include_pos:
            queries.append("""
                SELECT
                    (100000000 + pol.id) AS id,
                    pos.date_order AS date,
                    'pos' AS source,
                    CONCAT('pos.order,', pos.id) AS order_ref,

                    CASE 
                        WHEN am.payment_state IN ('paid', 'in_payment') THEN 'paid'
                        WHEN am.payment_state IN ('not_paid', 'partial') THEN 'credit'
                        ELSE 'paid'
                    END AS payment_state,

                    pos.user_id AS user_id,
                    pos.session_id AS session_id,
                    pol.product_id AS product_id,
                    pp.product_tmpl_id AS product_tmpl_id,
                    pt.categ_id AS categ_id,
                    pol.qty AS qty_sold,
                    (pol.price_subtotal / NULLIF(pol.qty, 0)) AS sale_price_unit,

                    COALESCE(
                        pol.total_cost / NULLIF(pol.qty, 0),
                        CAST(pp.standard_price ->> CAST(pos.company_id AS text) AS numeric),
                        CAST(pp.standard_price ->> '1' AS numeric),
                        0.0
                    ) AS cost_price_unit,

                    pol.price_subtotal AS total_sales,
                    COALESCE(
                        pol.total_cost, 
                        pol.qty * COALESCE(
                            CAST(pp.standard_price ->> CAST(pos.company_id AS text) AS numeric),
                            CAST(pp.standard_price ->> '1' AS numeric),
                            0.0
                        )
                    ) AS total_cost,

                    (pol.price_subtotal - COALESCE(
                        pol.total_cost, 
                        pol.qty * COALESCE(
                            CAST(pp.standard_price ->> CAST(pos.company_id AS text) AS numeric),
                            CAST(pp.standard_price ->> '1' AS numeric),
                            0.0
                        )
                    )) AS margin

                FROM pos_order_line pol
                JOIN pos_order pos ON pos.id = pol.order_id
                LEFT JOIN account_move am ON am.id = pos.account_move
                JOIN product_product pp ON pp.id = pol.product_id
                JOIN product_template pt ON pt.id = pp.product_tmpl_id
                WHERE pos.state IN ('paid', 'done', 'invoiced')
            """)

        # 4. Si les deux sont décochées, création d'une vue vide compatible
        if not queries:
            queries.append("""
                SELECT
                    1 AS id,
                    NOW() AS date,
                    'sale'::text AS source,
                    'sale.order,0'::text AS order_ref,
                    'not_paid'::text AS payment_state,
                    NULL::integer AS user_id,
                    NULL::integer AS session_id,
                    NULL::integer AS product_id,
                    NULL::integer AS product_tmpl_id,
                    NULL::integer AS categ_id,
                    0.0::numeric AS qty_sold,
                    0.0::numeric AS sale_price_unit,
                    0.0::numeric AS cost_price_unit,
                    0.0::numeric AS total_sales,
                    0.0::numeric AS total_cost,
                    0.0::numeric AS margin
                WHERE FALSE
            """)

        query_sql = f"CREATE OR REPLACE VIEW {self._table} AS ( " + " UNION ALL ".join(queries) + " )"
        self.env.cr.execute(query_sql)
