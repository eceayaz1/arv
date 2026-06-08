# -*- coding: utf-8 -*-
from . import account_move
from . import customer_statement_wizard
from . import statement_followup_level   # statement_config'den önce (Many2one comodel)
from . import statement_scheduler        # mixin — statement_config'den önce
from . import statement_config           # mixin'i inherit eder
from . import statement_log
from . import res_partner                # followup_level'e Many2one içerir — en sona
