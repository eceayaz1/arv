import werkzeug.exceptions

import odoo.exceptions
from odoo import models
from odoo.http import request


class IrHttp(models.AbstractModel):
    _inherit = 'ir.http'

    @classmethod
    def _pre_dispatch(cls, rule, args):
        try:
            super()._pre_dispatch(rule, args)
        except odoo.exceptions.AccessError as e:
            if getattr(request, 'is_frontend', False):
                raise werkzeug.exceptions.NotFound() from e
            raise
