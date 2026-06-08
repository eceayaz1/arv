# -*- coding: utf-8 -*-

{
    "name": "Coflow Delivery Extra Info",
    "version": "18.0.1.0.0",
    "category": "Inventory",
    "summary": "Adds delivery timing, forklift, and contact details to delivery orders.",
    "depends": ["stock"],
    "data": [
        "views/res_partner_views.xml",
        "views/stock_picking_views.xml",
        "report/report_deliveryslip.xml",
    ],
    "license": "LGPL-3",
    "installable": True,
    "application": False,
}
