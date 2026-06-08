# -*- coding: utf-8 -*-
# from odoo import http


# class Womsis(http.Controller):
#     @http.route('/womsis/womsis', auth='public')
#     def index(self, **kw):
#         return "Hello, world"

#     @http.route('/womsis/womsis/objects', auth='public')
#     def list(self, **kw):
#         return http.request.render('womsis.listing', {
#             'root': '/womsis/womsis',
#             'objects': http.request.env['womsis.womsis'].search([]),
#         })

#     @http.route('/womsis/womsis/objects/<model("womsis.womsis"):obj>', auth='public')
#     def object(self, obj, **kw):
#         return http.request.render('womsis.object', {
#             'object': obj
#         })

