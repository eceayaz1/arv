import werkzeug

from markupsafe import Markup

from odoo import _, http
from odoo.addons.auth_signup.controllers.main import AuthSignupHome
from odoo.addons.auth_signup.models.res_users import SignupError
from odoo.addons.website_sale.controllers.main import WebsiteSale
from odoo.exceptions import UserError
from odoo.http import request
from odoo.tools.json import scriptsafe as json_scriptsafe


SIGNUP_EXTRA_PARAMS = {
    "account_type",
    "company_name",
    "kvk_number",
    "btw_number",
    "business_type",
    "first_name",
    "middle_name",
    "last_name",
    "phone",
    "street_name",
    "house_number",
    "house_number_addition",
    "postcode",
    "city",
    "country_id",
    "has_different_shipping",
    "shipping_name",
    "shipping_street_name",
    "shipping_house_number",
    "shipping_house_number_addition",
    "shipping_postcode",
    "shipping_city",
    "shipping_country_id",
    "newsletter_opt_in",
}


def to_bool(value):
    return str(value).lower() in {"true", "1", "on", "yes"}


def get_signup_email_from(record):
    company = record.company_id or request.env.company
    fallback = (
        company.email_formatted
        or request.env.user.email_formatted
        or request.env["ir.config_parameter"].sudo().get_param("mail.default.from")
        or request.env["ir.config_parameter"].sudo().get_param("email_from")
    )
    return fallback or False


def get_signup_silent_context():
    return {
        "tracking_disable": True,
        "mail_notrack": True,
        "mail_create_nolog": True,
        "mail_create_nosubscribe": True,
        "mail_notify_force_send": False,
        "no_reset_password": True,
    }


class CoflowWebsiteSale(WebsiteSale):

    def _get_shop_domain(self, search, category, attrib_values, search_in_description=True):
        domain = super()._get_shop_domain(search, category, attrib_values, search_in_description)
        return domain + [('type', '!=', 'service')]

    def product(self, product, category='', search='', **kwargs):
        if product.type == 'service':
            raise werkzeug.exceptions.NotFound()
        return super().product(product, category=category, search=search, **kwargs)

    def _prepare_product_values(self, product, category, search, **kwargs):
        values = super()._prepare_product_values(product, category, search, **kwargs)
        if not values.get('category') and product.public_categ_ids:
            values['category'] = product.public_categ_ids[0]
        return values

    def _get_additional_extra_shop_values(self, values, **kw):
        result = super()._get_additional_extra_shop_values(values, **kw) or {}
        search_product = values.get('search_product')
        avail = {}
        if search_product:
            for line in search_product.attribute_line_ids:
                avail.setdefault(line.attribute_id.id, set()).update(line.value_ids.ids)
        result['arv_attr_avail_values'] = avail
        return result


class CoflowAuthSignupHome(AuthSignupHome):

    def _get_forced_account_type(self):
        path = request.httprequest.path
        if path == "/web/signup/zakelijk":
            return "zakelijk"
        if path == "/web/signup/particulier":
            return "particulier"
        return False

    @http.route()
    def web_auth_signup(self, *args, **kw):
        forced_account_type = self._get_forced_account_type()
        if forced_account_type:
            kw["account_type"] = forced_account_type
            request.params = request.params.copy()
            request.params["account_type"] = forced_account_type
        return super().web_auth_signup(*args, **kw)

    @http.route("/web/signup/particulier", type="http", auth="public", website=True, sitemap=False)
    def web_auth_signup_particulier(self, *args, **kw):
        request.params = request.params.copy()
        request.params["account_type"] = "particulier"
        qcontext = self.get_auth_signup_qcontext()
        qcontext["account_type"] = "particulier"

        if not qcontext.get("token") and not qcontext.get("signup_enabled"):
            raise werkzeug.exceptions.NotFound()

        if "error" not in qcontext and request.httprequest.method == "POST":
            try:
                if not request.env["ir.http"]._verify_request_recaptcha_token("signup"):
                    raise UserError(_("Suspicious activity detected by Google reCaptcha."))

                self.do_signup(qcontext)

                if request.session.uid is None:
                    public_user = request.env.ref("base.public_user")
                    request.update_env(user=public_user)

                user_sudo = request.env["res.users"].sudo().search(
                    request.env["res.users"]._get_login_domain(qcontext.get("login")),
                    order=request.env["res.users"]._get_login_order(),
                    limit=1,
                )
                template = request.env.ref("auth_signup.mail_template_user_signup_account_created", raise_if_not_found=False)
                if user_sudo and template:
                  template.sudo().send_mail(user_sudo.id, force_send=False)

                return self.web_login(*args, **kw)
            except UserError as e:
                qcontext["error"] = e.args[0]
            except (SignupError, AssertionError) as e:
                if request.env["res.users"].sudo().search_count([("login", "=", qcontext.get("login"))], limit=1):
                    qcontext["error"] = _("Another user is already registered using this email address.")
                else:
                    qcontext["error"] = _("Could not create a new account.") + Markup("<br/>") + str(e)

        response = request.render("coflow_signup_profile.signup_particulier", qcontext)
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Content-Security-Policy"] = "frame-ancestors 'self'"
        return response

    @http.route("/web/signup/zakelijk", type="http", auth="public", website=True, sitemap=False)
    def web_auth_signup_zakelijk(self, *args, **kw):
        request.params = request.params.copy()
        request.params["account_type"] = "zakelijk"
        qcontext = self.get_auth_signup_qcontext()
        qcontext["account_type"] = "zakelijk"

        if not qcontext.get("token") and not qcontext.get("signup_enabled"):
            raise werkzeug.exceptions.NotFound()

        if "error" not in qcontext and request.httprequest.method == "POST":
            try:
                if not request.env["ir.http"]._verify_request_recaptcha_token("signup"):
                    raise UserError(_("Suspicious activity detected by Google reCaptcha."))

                self.do_signup(qcontext)
                qcontext["message"] = _("Je aanvraag is ontvangen. We controleren je account en sturen je een e-mail zodra deze is goedgekeurd.")
            except UserError as e:
                qcontext["error"] = e.args[0]
            except (SignupError, AssertionError) as e:
                if request.env["res.users"].sudo().search_count([("login", "=", qcontext.get("login"))], limit=1):
                    qcontext["error"] = _("Another user is already registered using this email address.")
                else:
                    qcontext["error"] = _("Could not create a new account.") + Markup("<br/>") + str(e)

        response = request.render("coflow_signup_profile.signup_zakelijk", qcontext)
        response.headers["X-Frame-Options"] = "SAMEORIGIN"
        response.headers["Content-Security-Policy"] = "frame-ancestors 'self'"
        return response

    @http.route()
    def web_auth_reset_password(self, *args, **kw):
        return super().web_auth_reset_password(*args, **kw)

    def get_auth_signup_qcontext(self):
        qcontext = super().get_auth_signup_qcontext()
        forced_account_type = self._get_forced_account_type()
        qcontext.update({
            key: request.params.get(key, "")
            for key in SIGNUP_EXTRA_PARAMS
        })
        qcontext["account_type"] = forced_account_type or qcontext.get("account_type") or "particulier"
        countries = request.env["res.country"].sudo().search([])
        qcontext["countries"] = countries
        if not qcontext.get("country_id"):
            nl_country = countries.filtered(lambda country: country.code == "NL")[:1]
            qcontext["country_id"] = str(nl_country.id) if nl_country else ""
        return qcontext

    def _prepare_signup_values(self, qcontext):
        values = super()._prepare_signup_values(qcontext)
        first_name = (qcontext.get("first_name") or "").strip()
        middle_name = (qcontext.get("middle_name") or "").strip()
        last_name = (qcontext.get("last_name") or "").strip()
        account_type = (qcontext.get("account_type") or "particulier").strip()
        company_name = (qcontext.get("company_name") or "").strip()
        phone = (qcontext.get("phone") or "").strip()
        street_name = (qcontext.get("street_name") or "").strip()
        house_number = (qcontext.get("house_number") or "").strip()
        zip_code = (qcontext.get("postcode") or "").strip()
        city = (qcontext.get("city") or "").strip()
        country_id = qcontext.get("country_id")

        missing_labels = []
        required_fields = [
            (first_name, _("First name")),
            (last_name, _("Last name")),
            (phone, _("Phone")),
            (street_name, _("Street")),
            (house_number, _("House number")),
            (zip_code, _("ZIP")),
            (city, _("City")),
            (country_id, _("Country")),
        ]
        for value, label in required_fields:
            if not value:
                missing_labels.append(label)
        if account_type == "zakelijk" and not company_name:
            missing_labels.append(_("Company name"))
        if account_type == "zakelijk":
            kvk_number = (qcontext.get("kvk_number") or "").strip()
            btw_number = (qcontext.get("btw_number") or "").strip()
            if not kvk_number:
                missing_labels.append(_("KvK nummer"))
            if not btw_number:
                missing_labels.append(_("BTW nummer"))
        if to_bool(qcontext.get("has_different_shipping")):
            shipping_required_fields = [
                ((qcontext.get("shipping_name") or "").strip(), _("Shipping name")),
                ((qcontext.get("shipping_street_name") or "").strip(), _("Shipping street")),
                ((qcontext.get("shipping_house_number") or "").strip(), _("Shipping house number")),
                ((qcontext.get("shipping_postcode") or "").strip(), _("Shipping ZIP")),
                ((qcontext.get("shipping_city") or "").strip(), _("Shipping city")),
                (qcontext.get("shipping_country_id"), _("Shipping country")),
            ]
            for value, label in shipping_required_fields:
                if not value:
                    missing_labels.append(label)
        if missing_labels:
            raise UserError(_("Missing required fields: %s") % ", ".join(missing_labels))

        values["name"] = " ".join(part for part in [first_name, middle_name, last_name] if part)
        values["email"] = values.get("login")
        return values

    def do_signup(self, qcontext):
        account_type = (qcontext.get("account_type") or "particulier").strip()
        if account_type == "zakelijk":
            user = self._signup_without_login(qcontext)
        else:
            super().do_signup(qcontext)
            user = self._get_signup_user(qcontext.get("login"))
        if not user:
            return

        partner_values = self._prepare_partner_values(qcontext)
        if partner_values:
            user.partner_id.sudo().with_context(**get_signup_silent_context()).write(partner_values)
        signup_partner = user.partner_id.sudo().with_context(**get_signup_silent_context())
        signup_partner._assign_coflow_account_pricelist(website=request.website, force=True)
        shipping_partner_values = self._prepare_shipping_partner_values(qcontext, signup_partner)
        if shipping_partner_values:
            existing_delivery = signup_partner.child_ids.filtered(lambda child: child.type == "delivery")[:1]
            if existing_delivery:
                existing_delivery.with_context(**get_signup_silent_context()).write(shipping_partner_values)
            else:
                request.env["res.partner"].sudo().with_context(**get_signup_silent_context()).create(shipping_partner_values)
        if account_type == "zakelijk":
            request.env["res.users"].sudo().with_context(**get_signup_silent_context()).browse(user.id).write({"active": False})
            signup_partner.write({"coflow_signup_status": "pending"})
            signup_partner._notify_business_signup_admins(user)

    def _get_signup_user(self, login):
        return request.env["res.users"].sudo().search(
            request.env["res.users"]._get_login_domain(login),
            order=request.env["res.users"]._get_login_order(),
            limit=1,
        )

    def _signup_without_login(self, qcontext):
        values = self._prepare_signup_values(qcontext)
        request.env["res.users"].sudo().with_context(**get_signup_silent_context()).signup(values, None)
        request.env.cr.commit()
        return self._get_signup_user(qcontext.get("login"))

    def _prepare_partner_values(self, qcontext):
        country_id = qcontext.get("country_id")
        account_type = (qcontext.get("account_type") or "particulier").strip()
        person_name = " ".join(
            part for part in [
                (qcontext.get("first_name") or "").strip(),
                (qcontext.get("middle_name") or "").strip(),
                (qcontext.get("last_name") or "").strip(),
            ] if part
        )
        company_name = (qcontext.get("company_name") or "").strip()
        partner_values = {
            "name": company_name if account_type == "zakelijk" and company_name else person_name,
            "phone": (qcontext.get("phone") or "").strip() or False,
            "coflow_account_type": account_type or "particulier",
            "coflow_signup_status": "pending" if account_type == "zakelijk" else "approved",
            "coflow_company_name": company_name or False,
            "coflow_kvk_number": (qcontext.get("kvk_number") or "").strip() or False,
            "coflow_btw_number": (qcontext.get("btw_number") or "").strip() or False,
            "coflow_business_type": (qcontext.get("business_type") or "eindgebruiker").strip() or "eindgebruiker",
            "street": " ".join(
                part for part in [
                    (qcontext.get("street_name") or "").strip(),
                    (qcontext.get("house_number") or "").strip(),
                ] if part
            ) or False,
            "zip": (qcontext.get("postcode") or "").strip() or False,
            "city": (qcontext.get("city") or "").strip() or False,
            "coflow_first_name": (qcontext.get("first_name") or "").strip() or False,
            "coflow_middle_name": (qcontext.get("middle_name") or "").strip() or False,
            "coflow_last_name": (qcontext.get("last_name") or "").strip() or False,
            "coflow_street_name": (qcontext.get("street_name") or "").strip() or False,
            "coflow_house_number": (qcontext.get("house_number") or "").strip() or False,
            "coflow_house_number_addition": (qcontext.get("house_number_addition") or "").strip() or False,
            "coflow_has_different_shipping": to_bool(qcontext.get("has_different_shipping")),
            "coflow_newsletter_opt_in": to_bool(qcontext.get("newsletter_opt_in")),
        }
        if country_id:
            partner_values["country_id"] = int(country_id)
        if account_type == "zakelijk":
            partner_values.update({
                "company_type": "company",
                "is_company": True,
                "company_name": False,
            })
        addition = (qcontext.get("house_number_addition") or "").strip()
        if addition:
            partner_values["street2"] = addition
        else:
            partner_values["street2"] = False
        return partner_values

    def _prepare_shipping_partner_values(self, qcontext, parent_partner):
        if not to_bool(qcontext.get("has_different_shipping")):
            return False

        shipping_country_id = qcontext.get("shipping_country_id")
        shipping_values = {
            "parent_id": parent_partner.id,
            "type": "delivery",
            "name": (qcontext.get("shipping_name") or "").strip() or parent_partner.name,
            "street": " ".join(
                part for part in [
                    (qcontext.get("shipping_street_name") or "").strip(),
                    (qcontext.get("shipping_house_number") or "").strip(),
                ] if part
            ) or False,
            "street2": (qcontext.get("shipping_house_number_addition") or "").strip() or False,
            "zip": (qcontext.get("shipping_postcode") or "").strip() or False,
            "city": (qcontext.get("shipping_city") or "").strip() or False,
            "phone": parent_partner.phone or False,
            "email": parent_partner.email or False,
        }
        if shipping_country_id:
            shipping_values["country_id"] = int(shipping_country_id)
        return shipping_values
