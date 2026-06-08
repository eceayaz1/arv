# -*- coding: utf-8 -*-
{
    "name": "Coflow Order Lists",
    "version": "18.0.1.0.0",
    "category": "Website/eCommerce",
    "summary": "Persistent portal order lists with reorder suggestions.",
    "author": "Ayaz",
    "license": "LGPL-3",
    "depends": [
        "portal",
        "sale",
        "website_sale",
    ],
    "data": [
        "security/ir.model.access.csv",
        "views/order_list_templates.xml",
    ],
    "assets": {
        "website.assets_frontend": [
            "/coflow_order_lists/static/src/scss/order_lists.scss",
        ],
    },
    "installable": True,
    "application": False,
}
