"""Lightweight i18n — no external dependency.

Language is resolved from the Flask session (set via the /set-lang route)
and falls back to DEFAULT_LANG. Every user-facing string lives here so the
templates and route error messages stay in sync across languages.
"""

DEFAULT_LANG = "es"

LANGUAGES = {
    "es": {"label": "Español", "flag": "mx"},
    "en": {"label": "English", "flag": "us"},
}

TRANSLATIONS = {
    "es": {
        # login page
        "login_title": "Conectate",
        "subtitle": "Ingresa tu correo para acceder al Wi-Fi gratuito.",
        "network_label": "Red:",
        "email_label": "Correo electrónico",
        "email_placeholder": "tu@correo.com",
        "email_invalid": "Por favor ingresa un correo válido.",
        "connect_btn": "Conectar al Wi-Fi",
        "connecting": "Conectando…",
        "terms": "Al conectarte aceptas la política de uso aceptable de la red.",
        # success page
        "success_title": "¡Ya estás conectado!",
        "success_intro": "Disfruta tu visita en",
        "redirect_in": "Redirigiendo en",
        "seconds": "segundos…",
        "go_now": "Ir ahora →",
        "no_redirect": "Puedes cerrar esta pestaña y comenzar a navegar.",
        # errors
        "err_invalid_email": "Por favor ingresa un correo válido.",
        "err_missing_mac": "Falta el identificador del dispositivo. "
                           "Vuelve a conectarte al Wi-Fi e inténtalo de nuevo.",
        "err_unifi": "No se pudo autorizar con el controlador de red: {detail}. "
                     "Por favor contacta al personal del lugar.",
        # footer
        "powered_by": "Desarrollado por",
    },
    "en": {
        # login page
        "login_title": "Connect",
        "subtitle": "Enter your email address to get free Wi-Fi access.",
        "network_label": "Network:",
        "email_label": "Email address",
        "email_placeholder": "you@example.com",
        "email_invalid": "Please enter a valid email address.",
        "connect_btn": "Connect to Wi-Fi",
        "connecting": "Connecting…",
        "terms": "By connecting you agree to the network's acceptable use policy.",
        # success page
        "success_title": "You're connected!",
        "success_intro": "Enjoy your visit at",
        "redirect_in": "Redirecting in",
        "seconds": "seconds…",
        "go_now": "Go now →",
        "no_redirect": "You can close this tab and start browsing.",
        # errors
        "err_invalid_email": "Please enter a valid email address.",
        "err_missing_mac": "Missing device identifier. "
                           "Please reconnect to Wi-Fi and try again.",
        "err_unifi": "Could not authorize with the network controller: {detail}. "
                     "Please contact the venue staff.",
        # footer
        "powered_by": "Powered by",
    },
}


def get_translations(lang: str) -> dict:
    return TRANSLATIONS.get(lang, TRANSLATIONS[DEFAULT_LANG])
