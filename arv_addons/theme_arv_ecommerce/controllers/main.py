# -*- coding: utf-8 -*-

from odoo.http import request

from odoo.addons.website_sale.controllers.main import WebsiteSale as WebsiteSaleController


class WebsiteSale(WebsiteSaleController):
    def _get_query_int(self, key):
        raw = request.params.get(key)
        if raw is None and request.httprequest:
            raw = request.httprequest.args.get(key)
        try:
            return int(raw) if raw else False
        except (TypeError, ValueError):
            return False

    def _get_public_category(self):
        category_id = self._get_query_int('public_category')
        if not category_id:
            return request.env['product.public.category']
        return request.env['product.public.category'].sudo().browse(category_id).exists()

    def _get_internal_category(self):
        category_id = self._get_query_int('internal_category')
        if not category_id:
            return request.env['product.category']
        return request.env['product.category'].sudo().browse(category_id).exists()

    def _get_selected_tags(self):
        raw_tags = request.httprequest.args.getlist('tags') or request.params.get('tags')
        if not raw_tags:
            return []
        if isinstance(raw_tags, str):
            raw_tags = [tag.strip() for tag in raw_tags.split(',') if tag.strip()]
        tag_ids = []
        for tag in raw_tags:
            try:
                tag_ids.append(int(tag))
            except (TypeError, ValueError):
                continue
        return tag_ids

    def _get_shop_domain(self, search, category, attrib_values, search_in_description=True):
        domain = super()._get_shop_domain(search, category, attrib_values, search_in_description=search_in_description)
        public_category = self._get_public_category()
        internal_category = self._get_internal_category()
        if public_category:
            domain.append(('public_categ_ids', 'child_of', public_category.id))
        elif internal_category:
            domain.append(('categ_id', 'child_of', internal_category.id))
        return domain

    def _get_search_options(
        self, category=None, attrib_values=None, tags=None, min_price=0.0, max_price=0.0,
        conversion_rate=1, **post
    ):
        selected_tags = tags or self._get_selected_tags()
        return super()._get_search_options(
            category=category,
            attrib_values=attrib_values,
            tags=selected_tags,
            min_price=min_price,
            max_price=max_price,
            conversion_rate=conversion_rate,
            **post,
        )

    def _shop_get_query_url_kwargs(
        self, category, search, min_price, max_price, order=None, tags=None, attribute_value=None, **post
    ):
        values = super()._shop_get_query_url_kwargs(
            category, search, min_price, max_price, order=order, tags=tags, attribute_value=attribute_value, **post
        )
        selected_tags = tags or self._get_selected_tags()
        if selected_tags:
            values['tags'] = selected_tags
        if post.get('public_category'):
            values['public_category'] = post['public_category']
        if post.get('internal_category'):
            values['internal_category'] = post['internal_category']
        return values

    def _get_additional_shop_values(self, values):
        extra = super()._get_additional_shop_values(values)
        public_category = self._get_public_category()
        internal_category = self._get_internal_category()
        extra['public_category'] = public_category
        extra['internal_category'] = internal_category
        extra['selected_tag_ids'] = self._get_selected_tags()
        return extra
