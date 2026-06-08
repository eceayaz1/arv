# -*- coding: utf-8 -*-
from odoo import SUPERUSER_ID, api

import logging

_logger = logging.getLogger(__name__)

def migrate(cr, version):
    cr.execute(f"""
        DELETE
        FROM ir_model_data
        WHERE model = 'ir.ui.view'
            AND res_id IN
                (SELECT id
                FROM ir_ui_view
                WHERE inherit_id IN
                        (SELECT id
                        FROM ir_ui_view
                        WHERE arch_fs like 'purchase_subscription%' ));
        DELETE
        FROM ir_ui_view
        WHERE inherit_id IN
                (SELECT id
                FROM ir_ui_view
                WHERE arch_fs like 'purchase_subscription%' );
    """)