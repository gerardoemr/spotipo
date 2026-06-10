import logging
import random
import re
from datetime import datetime

from flask import (
    Blueprint, current_app, render_template, request, redirect, url_for, session,
)
from app import db
from app.models import GuestSession
from app.unifi import UniFiController, MockUniFiController, UniFiError
from app.i18n import get_translations, LANGUAGES, DEFAULT_LANG

bp = Blueprint("portal", __name__)
logger = logging.getLogger(__name__)

EMAIL_RE = re.compile(r"^[^@\s]+@[^@\s]+\.[^@\s]+$")


def _demo_mac():
    """Generate a placeholder locally-administered MAC for mock/demo testing."""
    return "02:00:%02x:%02x:%02x:%02x" % tuple(random.randint(0, 255) for _ in range(4))


def _lang():
    return session.get("lang", DEFAULT_LANG)


def _branding():
    cfg = current_app.config
    lang = _lang()
    return {
        "brand": cfg["PORTAL_BRAND"],
        "logo": cfg["PORTAL_LOGO_URL"],
        "primary_color": cfg["PORTAL_PRIMARY_COLOR"],
        "accent_color": cfg["PORTAL_ACCENT_COLOR"],
        "bg_color": cfg["PORTAL_BG_COLOR"],
        "t": get_translations(lang),
        "lang": lang,
        "languages": LANGUAGES,
    }


@bp.route("/set-lang/<code>")
def set_lang(code):
    """Switch language and redirect back to a safe local path."""
    if code in LANGUAGES:
        session["lang"] = code
    nxt = request.args.get("next", "")
    if not nxt.startswith("/"):   # only allow local redirects
        nxt = url_for("portal.index")
    return redirect(nxt)


def _make_unifi_client():
    cfg = current_app.config
    if cfg["UNIFI_MOCK"]:
        return MockUniFiController()
    return UniFiController(
        host=cfg["UNIFI_HOST"],
        port=cfg["UNIFI_PORT"],
        username=cfg["UNIFI_USERNAME"],
        password=cfg["UNIFI_PASSWORD"],
        site=cfg["UNIFI_SITE"],
        controller_type=cfg["UNIFI_CONTROLLER_TYPE"],
        verify_ssl=cfg["UNIFI_VERIFY_SSL"],
    )


@bp.route("/")
def index():
    """Landing page — collects UniFi redirect params and shows the login form."""
    mac = request.args.get("id", "")   # UniFi sends client MAC as 'id'
    # In mock/demo mode there's no controller redirect, so fabricate a MAC
    # to let the full flow run locally without a real UniFi device.
    if not mac and current_app.config["UNIFI_MOCK"]:
        mac = _demo_mac()
    params = {
        "mac": mac,
        "ap": request.args.get("ap", ""),
        "ssid": request.args.get("ssid", "") or (current_app.config["PORTAL_BRAND"]
                                                  if current_app.config["UNIFI_MOCK"] else ""),
        "url": request.args.get("url", ""),
        "t": request.args.get("t", ""),
    }
    return render_template("login.html", params=params, **_branding())


@bp.route("/authenticate", methods=["POST"])
def authenticate():
    """Store email, authorize via UniFi, redirect to success or back with error."""
    t = get_translations(_lang())
    email = request.form.get("email", "").strip().lower()
    mac = request.form.get("mac", "").strip()
    ap_mac = request.form.get("ap", "").strip() or None
    ssid = request.form.get("ssid", "").strip() or None
    original_url = request.form.get("url", "").strip() or None

    if not EMAIL_RE.match(email):
        return render_template(
            "login.html",
            error=t["err_invalid_email"],
            params={"mac": mac, "ap": ap_mac or "", "ssid": ssid or "", "url": original_url or ""},
            **_branding(),
        ), 422

    if not mac:
        return render_template(
            "login.html",
            error=t["err_missing_mac"],
            params={"mac": "", "ap": "", "ssid": ssid or "", "url": original_url or ""},
            **_branding(),
        ), 422

    guest = GuestSession(
        email=email,
        mac_address=mac,
        ap_mac=ap_mac,
        ssid=ssid,
        original_url=original_url,
    )
    db.session.add(guest)
    db.session.flush()  # get the id before committing

    error_msg = None
    try:
        client = _make_unifi_client()
        client.authorize_guest(
            mac=mac,
            minutes=current_app.config["GUEST_SESSION_MINUTES"],
            ap_mac=ap_mac,
        )
        guest.authorized = True
        guest.authorized_at = datetime.utcnow()
    except UniFiError as exc:
        logger.error("UniFi authorization failed for %s / %s: %s", email, mac, exc)
        guest.authorized = False
        guest.error_message = str(exc)
        error_msg = str(exc)

    db.session.commit()

    if guest.authorized:
        return redirect(url_for("portal.success", url=original_url or ""))

    # Authorization failed — show login page with error but still let the user know
    # their email was captured (portal operators can manually unblock if needed)
    return render_template(
        "login.html",
        error=t["err_unifi"].format(detail=error_msg),
        params={"mac": mac, "ap": ap_mac or "", "ssid": ssid or "", "url": original_url or ""},
        **_branding(),
    ), 502


@bp.route("/success")
def success():
    original_url = request.args.get("url", "")
    return render_template("success.html", original_url=original_url, **_branding())


@bp.route("/admin")
def admin():
    page = request.args.get("page", 1, type=int)
    per_page = 25
    q = request.args.get("q", "").strip()

    query = GuestSession.query.order_by(GuestSession.created_at.desc())
    if q:
        query = query.filter(GuestSession.email.ilike(f"%{q}%"))

    pagination = query.paginate(page=page, per_page=per_page, error_out=False)

    # HTMX partial — return only the table rows when requested via hx-get
    if request.headers.get("HX-Request"):
        return render_template(
            "admin_rows.html",
            sessions=pagination.items,
            pagination=pagination,
            q=q,
        )

    return render_template(
        "admin.html", sessions=pagination.items, pagination=pagination, q=q, **_branding()
    )
