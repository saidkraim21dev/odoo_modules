from odoo import fields, models


class ResConfigSettings(models.TransientModel):
    _inherit = 'res.config.settings'

    margin_include_sale = fields.Boolean(
        string="Inclure les Ventes Directes (Sale) dans l'analyse de marge",
        config_parameter='sale_pos_product_margin.include_sale'
    )
    margin_include_pos = fields.Boolean(
        string="Inclure le Point de Vente (PoS) dans l'analyse de marge",
        config_parameter='sale_pos_product_margin.include_pos'
    )

    def set_values(self):
        super().set_values()
        # Forcer la réinitialisation de la vue SQL lorsque les paramètres sont sauvegardés
        self.env['report.sale.pos.product.margin'].init()
