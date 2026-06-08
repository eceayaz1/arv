(function () {
    "use strict";

    console.log("[ARV] product_page.js loaded");

    // Odoo's _onChangeCombination fires: $parent.find('.product_id').trigger('change')
    // We listen for that event — using class check, not name check.
    $(document).on("change", ".product_id", function () {
        var productId = $(this).val();
        if (!productId) return;
        console.log("[ARV] product_id changed to", productId);
        var $span = $(".arv-functies-variant-data span[data-vid='" + productId + "']");
        console.log("[ARV] span found:", $span.length, "avs:", $span.attr("data-avs"));
        if (!$span.length) return;
        var attrVals = {};
        ($span.attr("data-avs") || "").split(" ").forEach(function (pair) {
            if (!pair) return;
            var parts = pair.split(":");
            if (parts.length === 2) attrVals[parts[0]] = parts[1];
        });
        $(".arv-functies-attr").each(function () {
            var attrId = $(this).attr("data-attribute-id");
            var valId = attrVals[attrId];
            $(this).find(".arv-functies-val").each(function () {
                $(this).toggle(!valId || $(this).attr("data-value-id") === valId);
            });
        });
    });

    // Bulk pricing + price override: patch WebsiteSale via Odoo's module loader.
    function patchWebsiteSale() {
        try {
            var loader = window.odoo && window.odoo.loader;
            if (!loader) return false;
            var mod = loader.modules.get("@website_sale/js/website_sale");
            if (!mod) return false;
            var WebsiteSale = mod.WebsiteSale;
            if (!WebsiteSale || !WebsiteSale.include) return false;

            WebsiteSale.include({
                _onChangeCombination: function () {
                    var combination = arguments[2];
                    if (combination && Object.prototype.hasOwnProperty.call(combination, "arv_total_price")) {
                        combination.price = combination.arv_total_price;
                        if (Object.prototype.hasOwnProperty.call(combination, "arv_total_list_price")) {
                            combination.list_price = combination.arv_total_list_price;
                        }
                        if (Object.prototype.hasOwnProperty.call(combination, "arv_total_compare_list_price")) {
                            combination.compare_list_price = combination.arv_total_compare_list_price;
                        }
                    }
                    this._super.apply(this, arguments);
                    this._renderArvBulkPricing(arguments[1], combination);
                },

                _renderArvBulkPricing: function ($parent, combination) {
                    var $bulkPricing = $parent.find("#arv_bulk_pricing");
                    if (!$bulkPricing.length) return;
                    var pricing = combination.arv_bulk_pricing || [];
                    if (!pricing.length) {
                        $bulkPricing.addClass("d-none").empty();
                        return;
                    }
                    var segmentLabel = combination.arv_pricing_segment_label || "";
                    var html = "";
                    if (segmentLabel) {
                        html += '<div class="arv-bulk-pricing-note">Jouw staffelprijzen als <strong>' + segmentLabel + '</strong></div>';
                    }
                    html += pricing.map(function (line) {
                        return '<div class="arv-bulk-pricing-line">' +
                            '<span class="arv-bulk-left">' + line.qty + ' stuks ' + line.unit_price_html + '</span>' +
                            '<span class="arv-bulk-divider" aria-hidden="true"></span>' +
                            '<span class="arv-bulk-right">Bespaar ' + line.savings_per_unit_html + ' per stuk en krijg <strong>' + line.discount + '%</strong> korting</span>' +
                            '</div>';
                    }).join("");
                    $bulkPricing.removeClass("d-none").html(html);
                },
            });
            console.log("[ARV] WebsiteSale patched OK");
            return true;
        } catch (err) {
            console.log("[ARV] patch error:", err);
            return false;
        }
    }

    if (!patchWebsiteSale()) {
        var attempts = 0;
        var interval = setInterval(function () {
            attempts++;
            if (patchWebsiteSale() || attempts > 20) {
                clearInterval(interval);
            }
        }, 200);
    }
})();
