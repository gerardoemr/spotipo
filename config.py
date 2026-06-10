import os


class Config:
    SECRET_KEY = os.environ.get("SECRET_KEY", "change-me-in-production")
    SQLALCHEMY_DATABASE_URI = os.environ.get(
        "DATABASE_URL",
        "mysql+pymysql://spotipo:spotipo@db/spotipo",
    )
    SQLALCHEMY_TRACK_MODIFICATIONS = False

    # UniFi Controller
    UNIFI_HOST = os.environ.get("UNIFI_HOST", "192.168.1.1")
    UNIFI_PORT = int(os.environ.get("UNIFI_PORT", 8443))
    UNIFI_USERNAME = os.environ.get("UNIFI_USERNAME", "admin")
    UNIFI_PASSWORD = os.environ.get("UNIFI_PASSWORD", "")
    UNIFI_SITE = os.environ.get("UNIFI_SITE", "default")
    # "classic" for UniFi Network Controller / CloudKey
    # "udm" for UDM-Pro / UniFi OS
    UNIFI_CONTROLLER_TYPE = os.environ.get("UNIFI_CONTROLLER_TYPE", "classic")
    UNIFI_VERIFY_SSL = os.environ.get("UNIFI_VERIFY_SSL", "false").lower() == "true"
    UNIFI_MOCK = os.environ.get("UNIFI_MOCK", "false").lower() == "true"

    # Guest session duration in minutes
    GUEST_SESSION_MINUTES = int(os.environ.get("GUEST_SESSION_MINUTES", 480))

    # Portal branding
    PORTAL_BRAND = os.environ.get("PORTAL_BRAND", "Guest WiFi")
    PORTAL_LOGO_URL = os.environ.get("PORTAL_LOGO_URL", "").strip()
    PORTAL_PRIMARY_COLOR = os.environ.get("PORTAL_PRIMARY_COLOR", "#1e40af")
    PORTAL_ACCENT_COLOR = os.environ.get("PORTAL_ACCENT_COLOR", "#1d4ed8")
    PORTAL_BG_COLOR = os.environ.get("PORTAL_BG_COLOR", "#f9fafb")
