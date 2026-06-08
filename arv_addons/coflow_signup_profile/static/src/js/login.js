/** @odoo-module **/

const STORAGE_KEY = "coflow_login_email";

document.addEventListener("DOMContentLoaded", () => {
    const form = document.querySelector(".coflow-login-form");
    if (form) {
        const loginInput = form.querySelector("#login");
        const rememberInput = form.querySelector('input[name="remember_me"]');
        const savedLogin = window.localStorage.getItem(STORAGE_KEY);

        if (loginInput && savedLogin && !loginInput.value) {
            loginInput.value = savedLogin;
        }
        if (rememberInput && savedLogin) {
            rememberInput.checked = true;
        }

        form.addEventListener("submit", () => {
            if (!loginInput || !rememberInput) {
                return;
            }
            if (rememberInput.checked && loginInput.value.trim()) {
                window.localStorage.setItem(STORAGE_KEY, loginInput.value.trim());
            } else {
                window.localStorage.removeItem(STORAGE_KEY);
            }
        });
    }

    const postcodeInput = document.querySelector(".oe_signup_form input[name='postcode']");
    if (postcodeInput && postcodeInput.value === "<class 'zip'>") {
        postcodeInput.value = "";
    }

    const shippingToggle = document.querySelector(".oe_signup_form #has_different_shipping");
    const shippingFields = document.querySelector(".oe_signup_form #coflow_shipping_fields");
    if (shippingToggle && shippingFields) {
        const shippingFieldInputs = shippingFields.querySelectorAll("input, select");
        const syncShippingFields = () => {
            shippingFields.classList.toggle("d-none", !shippingToggle.checked);
            shippingFieldInputs.forEach((field) => {
                if (field.dataset.shippingRequired !== "1") {
                    return;
                }
                if (shippingToggle.checked) {
                    field.setAttribute("required", "required");
                } else {
                    field.removeAttribute("required");
                }
            });
        };
        shippingToggle.addEventListener("change", syncShippingFields);
        syncShippingFields();
    }
});

document.addEventListener("click", (event) => {
    const toggle = event.target.closest("[data-password-toggle]");
    if (!toggle) {
        return;
    }
    const input = document.getElementById(toggle.dataset.passwordToggle);
    if (!input) {
        return;
    }
    const isPassword = input.type === "password";
    input.type = isPassword ? "text" : "password";
    toggle.setAttribute("aria-label", isPassword ? "Verberg wachtwoord" : "Toon wachtwoord");
    const icon = toggle.querySelector(".fa");
    if (icon) {
        icon.classList.toggle("fa-eye", !isPassword);
        icon.classList.toggle("fa-eye-slash", isPassword);
    }
});
