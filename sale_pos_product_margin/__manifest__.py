# -*- coding: utf-8 -*-
{
    'name': 'Sales & PoS Gross Margin Analysis by Product Variant',
    'version': '19.0.1.0.0',
    'category': 'Sales/Sales',
    'summary': 'Combined gross profit margin report per product variant across Sales Orders and Point of Sale (PoS)',
    'description': """
Sales & PoS Gross Margin Analysis by Product Variant
====================================================
This module provides a consolidated analytical view to track and compute gross profit margins 
per product variant sold through either direct Sales Orders or Point of Sale (PoS).

Key Features:
-------------
* **Unified Reporting:** Combines Sales Order Lines and PoS Order Lines into a single consolidated view.
* **Product Variant Support:** Calculates cost and profit margin per product variant (product.product).
* **Margin Calculations:**
  - Cost Price (from Product Variant / PoS Line Cost)
  - Sale Price Unit (HT / Excl. Tax)
  - Gross Margin (Total Sales - Total Cost)
  - Gross Margin Percentage (%)
* **Dynamic Views:** Includes Pivot, List, and Graph views for flexible reporting and analysis.
* **Read-Only SQL View:** Lightweight implementation with zero performance impact on core operational tables.
    """,
    'author': 'Said Kraim',
    'license': 'LGPL-3',
    'depends': [
        'sale_management',
        'point_of_sale',
    ],
    'data': [
        'security/ir.model.access.csv',
        'views/margin_report_views.xml',
        'views/res_config_settings_views.xml',
    ],
    'images': [
        'static/description/banner.png',
    ],
    'installable': True,
    'application': False,
    'auto_install': False,
    'price': 6.0,
    'currency': 'EUR',
}
