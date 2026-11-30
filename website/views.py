import io
import json

from .seo import breadcrumbs, faq_pairs_from_html, faq_schema
import logging
from django.conf import settings
from django.contrib import messages
from django.core.cache import cache
from django.core.mail import EmailMessage
from django.db import DatabaseError, OperationalError, ProgrammingError
from django.shortcuts import get_object_or_404, redirect, render
from django.urls import reverse
from django.views.decorators.csrf import csrf_exempt
from django.views.decorators.http import require_http_methods

from .content import DEFAULT_OPPORTUNITIES, FAIR_CATEGORIES, FAIR_DISCLAIMER, fair_categories, FOUNDER, PRICING_NOTE, SERVICE_NAV, SERVICE_PAGES
from .forms import BrochureRequestForm, InquiryForm, PartnerPoolForm, STAND_SIZE_CHOICES
from datetime import date, timedelta

from django.http import Http404, HttpResponse
from django.utils import timezone

from .models import DocumentDownload, TradeFairMaterial, PartnerProfile, SiteSettings, Service, Industry, ProcessStep, LegalPage, Inquiry, ServicePackage, TeamProfile, TradeFair, TradeFairOpportunity

logger = logging.getLogger(__name__)


def _get_settings():
    return SiteSettings.objects.first()


def _site_name(site):
    return site.site_name if site and site.site_name else "TradeGate"


def _get_client_ip(request):
    """Best-effort client IP without changing proxy/settings files.

    In production behind nginx, REMOTE_ADDR can be 127.0.0.1. If nginx sends
    X-Forwarded-For, use the first public value for logging and light spam checks.
    """
    forwarded = request.META.get("HTTP_X_FORWARDED_FOR", "")
    if forwarded:
        return forwarded.split(",")[0].strip()[:45]
    return (request.META.get("REMOTE_ADDR") or "")[:45]


def _is_rate_limited(request, email=""):
    """Small, dependency-free throttle for contact abuse.

    It avoids blocking the whole site when REMOTE_ADDR is localhost behind nginx.
    Suspicious submissions are silently accepted but not mailed.
    """
    reasons = []
    ip = _get_client_ip(request)
    keys = []

    if ip and ip not in {"127.0.0.1", "::1"}:
        keys.append((f"tg-contact-ip:{ip}", 8, 15 * 60, "ip_rate"))
    if email:
        keys.append((f"tg-contact-email:{email.lower()}", 4, 30 * 60, "email_rate"))

    for key, limit, ttl, reason in keys:
        try:
            count = cache.get(key, 0) + 1
            cache.set(key, count, ttl)
            if count > limit:
                reasons.append(reason)
        except Exception:
            logger.debug("Contact rate cache unavailable", exc_info=True)
    return reasons


def _get_opportunities():
    try:
        items = list(TradeFairOpportunity.objects.filter(is_active=True).order_by("order", "title")[:8])
        return items or DEFAULT_OPPORTUNITIES
    except (OperationalError, ProgrammingError, DatabaseError):
        # Keeps public pages alive if code is deployed before the new migration runs.
        logger.warning("TradeFairOpportunity table not ready; using default opportunities.", exc_info=True)
        return DEFAULT_OPPORTUNITIES


def _upcoming_fairs():
    """Published fairs that have not ended yet, soonest first."""
    try:
        today = timezone.localdate()
        qs = TradeFair.objects.filter(is_published=True)
        fairs = [f for f in qs if not f.end_date or f.end_date >= today]
        return sorted(fairs, key=lambda f: (f.start_date is None, f.start_date or today, f.order, f.name))
    except (OperationalError, ProgrammingError, DatabaseError):
        logger.warning("TradeFair table not ready.", exc_info=True)
        return []


def trade_fairs(request):
    fairs = _upcoming_fairs()
    represented = [f for f in fairs if f.is_represented]
    germany = [f for f in fairs if not f.is_represented]
    months = []
    for f in germany:
        key = f.start_date.strftime("%B %Y") if f.start_date else "Dates to be announced"
        if not months or months[-1][0] != key:
            months.append((key, []))
        months[-1][1].append(f)
    for f in fairs:
        f.categories = fair_categories(f.sectors)
    used = {c for f in fairs for c in f.categories}
    sectors = [name for name, _ in FAIR_CATEGORIES if name in used]
    context = {
        "represented": represented,
        "next_fairs": sorted((represented[:2] + [f for f in fairs if not f.is_represented])[:4],
                             key=lambda f: (f.start_date is None, f.start_date or date.max)),
        "months": months,
        "sectors": sectors,
        "disclaimer": FAIR_DISCLAIMER,
        "service_nav": SERVICE_NAV,
        "page_meta": {
            "title": "Trade Fair Calendar Germany 2027",
            "description": "Major German trade fairs in 2027 with dates, sectors and who should exhibit, plus international events we recruit German exhibitors for.",
            "canonical": request.build_absolute_uri(reverse("trade_fairs")),
        },
        "breadcrumb_json": breadcrumbs(request, ("Trade fair calendar", reverse("trade_fairs"))),
    }
    return render(request, "website/trade_fairs.html", context)


def _fair_title(fair):
    name = fair.name
    if fair.start_date and str(fair.start_date.year) not in name:
        name = f"{name} {fair.start_date.year}"
    if fair.is_represented:
        return f"{name}: Exhibit with TradeGate (Stands & Prices)"
    return f"{name}: Representation & Buyer Meetings"


def _abs_media(request, field):
    try:
        return request.build_absolute_uri(field.url) if field else ""
    except Exception:
        return ""


def _tr(lang):
    from . import i18n
    data = i18n.load(lang) if lang and lang != "en" else {}
    return lambda text: data.get(" ".join((text or "").split()), text)


def _fair_schema(request, fair, lang="en"):
    t = _tr(lang)
    url = request.build_absolute_uri(reverse("trade_fair_detail", kwargs={"slug": fair.slug}))
    data = {
        "@context": "https://schema.org",
        "@type": "Event",
        "name": fair.name,
        "description": t(fair.seo_description or fair.summary),
        "eventStatus": "https://schema.org/EventScheduled",
        "eventAttendanceMode": "https://schema.org/OfflineEventAttendanceMode",
        "location": {
            "@type": "Place",
            "name": fair.venue or fair.city,
            "address": {"@type": "PostalAddress", "addressLocality": fair.city, "addressCountry": fair.country},
        },
        "url": url,
    }
    if lang and lang != "en":
        data["inLanguage"] = lang
    if fair.start_date:
        data["startDate"] = fair.start_date.isoformat()
        data["endDate"] = (fair.end_date or fair.start_date).isoformat()
    if fair.organiser and not fair.is_represented:
        data["organizer"] = {"@type": "Organization", "name": fair.organiser, "url": fair.public_official_url or None}
    if fair.is_represented and fair.materials_permission:
        images = [_abs_media(request, fair.cover_image)] + [_abs_media(request, m.file) for m in fair.viewer_items[:4]]
        if fair.show_logo:
            images.append(_abs_media(request, fair.logo))
        images = [i for i in images if i]
        if images:
            data["image"] = images
        # Prices stay on the page (per m², per package); no single figure here that could mislead.
        offer = {
            "@type": "Offer", "url": url + "#packages", "availability": "https://schema.org/InStock",
            "seller": {"@type": "Organization", "name": "TradeGate Consultants", "url": request.build_absolute_uri("/")},
        }
        data["offers"] = offer
    return json.dumps(data, ensure_ascii=False)


def _fair_faq_schema(fair, lang="en"):
    if not fair.faq_list:
        return ""
    t = _tr(lang)
    return faq_schema([(t(q), t(a)) for q, a in fair.faq_list])


def _brochure_request(request, fair, form):
    """Valid brochure request: save the lead, email us, email the requester their personal links.
    Returns the state shown on the page: 'sent' (links emailed) or 'manual' (we follow up personally)."""
    from . import brochures, i18n

    cd = form.cleaned_data
    reasons = form.suspicious_reasons() + _is_rate_limited(request, cd["email"])
    if reasons:
        logger.warning("Suspicious brochure request suppressed: reasons=%s email=%s fair=%s", reasons, cd["email"], fair.slug)
        return "sent"  # silent success: bots learn nothing

    interest = dict(STAND_SIZE_CHOICES).get(cd["stand_size"], cd["stand_size"])
    business = form.is_business_email()
    in_germany = (cd["country"] or "").strip().lower() in {"germany", "deutschland"}
    notes = []
    if fair.booking_notice:
        notes.append(f"Booking notice: {fair.booking_notice}")
    if in_germany and fair.booking_notice and "Germany" in fair.booking_notice:
        notes.append("NOTE: company based in Germany. Follow the booking notice above (preliminary talks only until the start date).")
    inquiry = Inquiry.objects.create(
        full_name=cd["full_name"], email=cd["email"], company_name=cd["company_name"], country=cd["country"],
        phone=cd.get("phone", "") or "", consent=True,
        subject=f"Brochure request: {fair.name}"[:160],
        message=(f"Brochure request for {fair.name}.\nInterested in: {interest}\n"
                 f"Business email: {'yes' if business else 'no (free email provider)'}\n" + "\n".join(notes)),
        service_interest="exhibit_abroad", source=Inquiry.SOURCE_MATERIALS, trade_fair=fair,
        ip_address=_get_client_ip(request) or None, user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:255],
    )

    docs = fair.documents
    links = [(d.title, request.build_absolute_uri(reverse("brochure_download", kwargs={"token": brochures.make_token(inquiry, d)})))
             for d in docs]
    lang = getattr(request, "LANGUAGE_CODE", "en") or "en"
    notice = fair.booking_notice
    if notice and lang != "en":
        notice = i18n.load(lang).get(" ".join(notice.split()), notice)
    subject, body = brochures.requester_email(lang, cd["full_name"], fair.name, links, notice)

    from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or "no-reply@tradegateconsultants.com"
    receiver = getattr(settings, "CONTACT_RECIPIENT_EMAIL", "") or "contact@tradegateconsultants.com"
    sent_to_requester = False
    try:
        EmailMessage(subject=subject, body=body, from_email=from_email, to=[inquiry.email], reply_to=[receiver]).send(fail_silently=False)
        sent_to_requester = True
    except Exception:
        logger.exception("Brochure email to requester failed for inquiry_id=%s", inquiry.id)

    owner_body = (
        f"New brochure request (lead) for {fair.name}\n\n"
        f"Name: {inquiry.full_name}\nCompany: {inquiry.company_name}\nEmail: {inquiry.email}"
        f"{'' if business else '  (free email provider)'}\nCountry: {inquiry.country}\nPhone/WhatsApp: {inquiry.phone or '-'}\n"
        f"Interested in: {interest}\nLanguage: {lang}\n\n"
        + ("\n".join(notes) + "\n\n" if notes else "")
        + (f"Personal download link(s) emailed: {', '.join(t for t, _ in links)} (valid {brochures.LINK_DAYS} days, stamped with the company name).\n"
           if links and sent_to_requester else
           "ACTION: send the brochure, prices and application form personally within one working day.\n")
        + "\nReply to this email to answer the company directly."
    )
    try:
        EmailMessage(subject=f"[TradeGate] Brochure request: {fair.name} — {inquiry.company_name} ({inquiry.country})",
                     body=owner_body, from_email=from_email, to=[receiver], reply_to=[inquiry.email]).send(fail_silently=False)
    except Exception:
        logger.exception("Brochure owner email failed for inquiry_id=%s", inquiry.id)
    return "sent" if (links and sent_to_requester) else "manual"


def trade_fair_detail(request, slug):
    fair = get_object_or_404(TradeFair, slug=slug, is_published=True)
    lead_form = None
    if fair.is_represented and fair.materials_permission:
        if request.method == "POST":
            lead_form = BrochureRequestForm(request.POST)
            if lead_form.is_valid():
                state = _brochure_request(request, fair, lead_form)
                return redirect(reverse("trade_fair_detail", kwargs={"slug": slug}) + f"?brochure={state}#get-brochure")
        else:
            lead_form = BrochureRequestForm()
    elif request.method == "POST":
        return redirect("trade_fair_detail", slug=slug)
    others = [f for f in _upcoming_fairs() if f.pk != fair.pk][:3]
    context = {
        "lead_form": lead_form,
        "brochure_state": request.GET.get("brochure", "") if request.GET.get("brochure") in ("sent", "manual") else "",
        "fair": fair,
        "others": others,
        "disclaimer": FAIR_DISCLAIMER,
        "service_nav": SERVICE_NAV,
        "page_meta": {
            "title": fair.seo_title or _fair_title(fair),
            "description": fair.seo_description or fair.summary,
            "canonical": request.build_absolute_uri(reverse("trade_fair_detail", kwargs={"slug": slug})),
            "og_image": _abs_media(request, fair.cover_image) if fair.has_official_banner else "",
            "og_image_alt": fair.name if fair.has_official_banner else "",
        },
        "structured_data_json": _fair_schema(request, fair, getattr(request, "LANGUAGE_CODE", "en")),
        "faq_json": _fair_faq_schema(fair, getattr(request, "LANGUAGE_CODE", "en")) if fair.is_represented else "",
        "breadcrumb_json": breadcrumbs(request, ("Trade fair calendar", reverse("trade_fairs")),
                                       (fair.name, reverse("trade_fair_detail", kwargs={"slug": slug}))),
    }
    return render(request, "website/trade_fair_detail.html", context)


def brochure_download(request, token):
    """Personal brochure link: valid for a limited time, stamped with the requester's company, logged."""
    from django.http import FileResponse
    from django.utils.text import slugify
    from . import brochures

    ids = brochures.read_token(token)
    material = inquiry = None
    if ids:
        inquiry = Inquiry.objects.filter(pk=ids[0]).first()
        material = TradeFairMaterial.objects.select_related("fair").filter(pk=ids[1]).first()
    usable = (
        inquiry and material and material.is_document and material.is_public and material.contacts_removed
        and material.private_file and material.fair.is_published and material.fair.materials_permission
        and inquiry.trade_fair_id == material.fair_id
    )
    if usable and DocumentDownload.objects.filter(inquiry=inquiry, material=material).count() >= brochures.MAX_DOWNLOADS:
        usable = False
    if not usable:
        fair = material.fair if material and material.fair.is_published else None
        response = render(request, "website/brochure_link_expired.html", {
            "fair": fair, "page_meta": {"title": "Download link expired", "description": "", "noindex": True},
        })
        response["X-Robots-Tag"] = "noindex, nofollow"
        return response
    try:
        with material.private_file.open("rb") as fh:
            raw = fh.read()
    except OSError:
        logger.exception("Protected brochure missing: material_id=%s", material.pk)
        raise Http404("Brochure not available")
    data = brochures.stamp_pdf(raw, inquiry.company_name or inquiry.full_name, inquiry.email, f"{material.fair.name}: {material.title}")
    DocumentDownload.objects.create(inquiry=inquiry, material=material)
    name = f"{slugify(material.fair.name)}-{slugify(inquiry.company_name or 'brochure')[:40]}.pdf"
    response = FileResponse(io.BytesIO(data), as_attachment=True, filename=name, content_type="application/pdf")
    response["Cache-Control"] = "private, no-store"
    response["X-Robots-Tag"] = "noindex, nofollow"
    return response


def trade_fair_ics(request, slug):
    fair = get_object_or_404(TradeFair, slug=slug, is_published=True)
    if not fair.start_date:
        return redirect("trade_fair_detail", slug=slug)
    end = (fair.end_date or fair.start_date) + timedelta(days=1)
    url = request.build_absolute_uri(reverse("trade_fair_detail", kwargs={"slug": slug}))
    def esc(s):
        return s.replace("\\", "\\\\").replace(",", "\\,").replace(";", "\\;").replace("\n", "\\n")
    body = "\r\n".join([
        "BEGIN:VCALENDAR", "VERSION:2.0", "PRODID:-//TradeGate Consultants//Trade fair calendar//EN",
        "BEGIN:VEVENT",
        f"UID:{fair.slug}@tradegateconsultants.com",
        f"DTSTAMP:{timezone.now().strftime('%Y%m%dT%H%M%SZ')}",
        f"DTSTART;VALUE=DATE:{fair.start_date.strftime('%Y%m%d')}",
        f"DTEND;VALUE=DATE:{end.strftime('%Y%m%d')}",
        f"SUMMARY:{esc(fair.name)}",
        f"LOCATION:{esc(fair.place_label)}",
        f"DESCRIPTION:{esc(fair.summary + ' Details: ' + url)}",
        f"URL:{url}",
        "END:VEVENT", "END:VCALENDAR", "",
    ])
    response = HttpResponse(body, content_type="text/calendar; charset=utf-8")
    response["Content-Disposition"] = f'attachment; filename="{fair.slug}.ics"'
    return response


def _service_schema(request, page):
    return json.dumps({
        "@context": "https://schema.org",
        "@type": "Service",
        "name": page["title"],
        "serviceType": page.get("primary_keyword") or page["title"],
        "description": page["meta_description"],
        "url": request.build_absolute_uri(reverse("service_landing", kwargs={"slug": page["slug"]})),
        "provider": {"@id": request.build_absolute_uri("/") + "#organization"},
        "areaServed": ["Germany", "European Union"],
        "audience": {
            "@type": "BusinessAudience",
            "audienceType": "International SMEs seeking Germany/EU market entry",
        },
    })


def home(request):
    site = _get_settings()

    services = Service.objects.filter(is_active=True).order_by("order", "title")
    industries = Industry.objects.filter(is_active=True).order_by("order", "name")
    steps = ProcessStep.objects.all().order_by("order")
    opportunities = _get_opportunities()

    context = {
        "services": services,
        "industries": industries,
        "steps": steps,
        "service_nav": SERVICE_NAV,
        "service_pages": SERVICE_PAGES,
        "opportunities": opportunities,
        "carousel_fairs": [f for f in _upcoming_fairs() if f.show_in_carousel and not f.is_represented and f.start_date][:15],
        "partner_fairs": [f for f in _upcoming_fairs() if f.is_represented],
        "page_meta": {
            "title": site.meta_title if site and site.meta_title else "Germany & EU Market Entry Support for International SMEs",
            "description": site.meta_description if site and site.meta_description else "TradeGate Consultants helps international SMEs with Germany/EU market entry, trade fair representation, partner search and local presence from Leipzig.",
            "og_image": site.og_image_url if site else "",
            "canonical": request.build_absolute_uri("/"),
        },
    }
    return render(request, "website/home.html", context)


def _db_packages(slug):
    try:
        rows = ServicePackage.objects.filter(service_slug=slug, is_active=True)
        return [
            {"name": p.name, "price": p.price, "unit": p.unit, "best_for": p.best_for,
             "featured": p.featured, "includes": p.include_list}
            for p in rows
        ]
    except (OperationalError, ProgrammingError, DatabaseError):
        return []


def _team():
    try:
        people = list(TeamProfile.objects.filter(is_active=True))
    except (OperationalError, ProgrammingError, DatabaseError):
        people = []
    if not people:
        return [FOUNDER]
    return [
        {"name": p.name, "role": p.role, "location": p.location, "photo_url": p.display_photo_url,
         "linkedin_url": p.linkedin_url, "intro": p.intro, "partners": p.partners_text, "background": p.background}
        for p in people
    ]


def service_landing(request, slug):
    page = SERVICE_PAGES.get(slug)
    if not page:
        return redirect("home")
    db_packages = _db_packages(slug)
    if db_packages:
        page = {**page, "packages": db_packages}

    related_pages = [SERVICE_PAGES[item] for item in page.get("related", []) if item in SERVICE_PAGES]
    context = {
        "page": page,
        "pricing_note": PRICING_NOTE,
        "service_nav": SERVICE_NAV,
        "related_pages": related_pages,
        "page_meta": {
            "title": page["meta_title"].replace(" | TradeGate Consultants", ""),
            "description": page["meta_description"],
            "canonical": request.build_absolute_uri(reverse("service_landing", kwargs={"slug": slug})),
        },
        "structured_data_json": _service_schema(request, page),
        "faq_json": faq_schema(page.get("faq", [])),
        "breadcrumb_json": breadcrumbs(request, (page["meta_title"].replace(" | TradeGate Consultants", ""), reverse("service_landing", kwargs={"slug": slug}))),
    }
    return render(request, "website/service_landing.html", context)


def legal_page(request, key):
    page = get_object_or_404(LegalPage, key=key)
    site = _get_settings()

    context = {
        "page": page,
        "page_meta": {
            "title": page.meta_title or page.title,
            "description": page.meta_description or (site.meta_description if site else ""),
            "og_image": site.og_image_url if site else "",
            "canonical": request.build_absolute_uri(page.get_absolute_url()),
        },
    }
    return render(request, "website/legal_page.html", context)


@require_http_methods(["GET", "POST"])
def contact(request):
    site = _get_settings()

    initial = {}
    service = request.GET.get("service")
    if service:
        initial["service_interest"] = service
    event = request.GET.get("event")
    if event:
        initial["subject"] = f"Trade fair support: {event.replace('-', ' ').title()}"
    fair_slug = (request.GET.get("fair") or "").strip()[:160]
    if fair_slug:
        fair = TradeFair.objects.filter(slug=fair_slug, is_published=True).first()
        if fair:
            initial["subject"] = (f"Stand enquiry: {fair.name}" if fair.is_represented else f"Representation at {fair.name}")[:160]
    package = (request.GET.get("package") or "").strip()[:80]
    if package:
        initial["subject"] = f"Package enquiry: {package}"

    if request.method == "POST":
        form = InquiryForm(request.POST)

        if form.is_valid():
            cd = form.cleaned_data
            suspicious_reasons = form.suspicious_reasons()
            suspicious_reasons += _is_rate_limited(request, cd.get("email", ""))
            is_suspicious = bool(suspicious_reasons)

            enriched_message = (
                f"{cd['message']}\n\n"
                "--- Lead qualification ---\n"
                f"Role: {cd.get('role', '')}\n"
                f"Industry/Sector: {cd.get('industry', '')}\n"
                f"Target market: {cd.get('target_market', '')}\n"
                f"Lead quality: {form.quality_label()}\n"
            )

            if is_suspicious:
                logger.warning(
                    "Suspicious contact submission suppressed: reasons=%s email=%s subject=%s ip=%s",
                    suspicious_reasons,
                    cd.get("email"),
                    cd.get("subject"),
                    _get_client_ip(request),
                )
                # Silent success keeps the inbox clean and avoids training bots to retry.
                messages.success(
                    request,
                    "Thanks — your message has been received. We’ll respond if it matches our services.",
                )
                return redirect(reverse("contact") + "#contact-form")

            inquiry = Inquiry.objects.create(
                full_name=cd["full_name"],
                email=cd["email"],
                subject=cd["subject"],
                message=enriched_message,
                company_name=cd.get("company_name", "") or "",
                website=cd.get("website", "") or "",
                country=cd.get("country", "") or "",
                service_interest=cd.get("service_interest", "") or "",
                timeline=cd.get("timeline", "") or "",
                budget_range=cd.get("budget_range", "") or "",
                contact_method=cd.get("contact_method", "") or "",
                phone=cd.get("phone", "") or "",
                consent=cd.get("consent", False),
                ip_address=_get_client_ip(request) or None,
                user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:255],
            )

            receiver = getattr(settings, "CONTACT_RECIPIENT_EMAIL", "") or "contact@tradegateconsultants.com"
            from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or "no-reply@tradegateconsultants.com"

            quality = form.quality_label()
            country = cd.get("country") or "Unknown country"
            service_label = dict(InquiryForm.base_fields["service_interest"].choices).get(cd.get("service_interest"), cd.get("service_interest"))
            email_subject = f"[{_site_name(site)}] {quality} inquiry: {service_label} — {country}"
            email_body = (
                "New qualified inquiry received\n\n"
                f"Lead quality: {quality}\n"
                f"Name: {inquiry.full_name}\n"
                f"Role: {cd.get('role', '')}\n"
                f"Email: {inquiry.email}\n"
                f"Company: {inquiry.company_name}\n"
                f"Website: {inquiry.website}\n"
                f"Country/Region: {inquiry.country}\n"
                f"Industry/Sector: {cd.get('industry', '')}\n"
                f"Target market: {cd.get('target_market', '')}\n\n"
                f"Service interest: {service_label}\n"
                f"Timeline: {inquiry.timeline}\n"
                f"Budget range: {inquiry.budget_range}\n"
                f"Preferred contact method: {inquiry.contact_method}\n"
                f"Phone/WhatsApp: {inquiry.phone}\n\n"
                f"Subject: {inquiry.subject}\n\n"
                "Message:\n"
                f"{cd['message']}\n\n"
                f"IP: {inquiry.ip_address}\n"
                f"User-Agent: {inquiry.user_agent}\n"
            )

            email_sent = False

            try:
                msg = EmailMessage(
                    subject=email_subject,
                    body=email_body,
                    from_email=from_email,
                    to=[receiver],
                    reply_to=[inquiry.email],
                )
                msg.send(fail_silently=False)
                email_sent = True
                logger.info("Contact email sent successfully for inquiry_id=%s to=%s", inquiry.id, receiver)
            except Exception:
                logger.exception("Contact email failed for inquiry_id=%s", inquiry.id)

            if email_sent:
                messages.success(request, "Thanks — your message has been sent successfully. We’ll respond within 24–48 hours.")
            else:
                messages.warning(request, "Your message was received successfully, but our email notification had a temporary issue. We will still respond within 24–48 hours.")

            return redirect(reverse("contact") + "#contact-form")

        logger.warning("Contact form invalid: %s", form.errors.as_json())
        messages.error(request, "Please correct the highlighted fields and try again.")

    else:
        form = InquiryForm(initial=initial)

    context = {
        "form": form,
        "page_meta": {
            "title": "Contact TradeGate Consultants",
            "description": "Contact TradeGate Consultants for Germany/EU market entry, trade fair representation, partner search and local presence support.",
            "canonical": request.build_absolute_uri("/contact/"),
        },
        "breadcrumb_json": breadcrumbs(request, ("Contact", "/contact/")),
    }
    return render(request, "website/contact.html", context)


def about(request):
    context = {
        "page_meta": {
            "title": "About Us: Germany Market Entry Consultants in Leipzig",
            "description": "TradeGate Consultants is a Leipzig-based Germany/EU market-entry partner for international companies: trade fair representation, partner and distributor search and local presence.",
            "canonical": request.build_absolute_uri("/about/"),
        },
        "breadcrumb_json": breadcrumbs(request, ("About", "/about/")),
        "service_nav": SERVICE_NAV,
        "founder": _team()[0],
        "team": _team(),
    }
    return render(request, "website/about.html", context)


def faq(request):
    page_meta = {
        "title": "FAQ: Germany Market Entry, Trade Fairs & EU Representation",
        "description": "Answers about TradeGate Consultants: EU representation, trade fair support in Germany, market entry, partner and distributor search, deliverables and pricing.",
        "canonical": request.build_absolute_uri(reverse("faq")),
    }
    context = {"page_meta": page_meta, "service_nav": SERVICE_NAV,
               "breadcrumb_json": breadcrumbs(request, ("FAQ", reverse("faq")))}
    from django.template.loader import render_to_string
    html = render_to_string("website/faq.html", context, request=request)
    context["faq_json"] = faq_schema(faq_pairs_from_html(html))
    return render(request, "website/faq.html", context)


@require_http_methods(["GET", "POST"])
def partner_pool(request):
    """Register a company in our partner pool. Entries are private; we review and introduce."""
    from .partner_pool import suggestions_for

    site = _get_settings()
    if request.method == "POST":
        form = PartnerPoolForm(request.POST)
        if form.is_valid():
            cd = form.cleaned_data
            reasons = form.suspicious_reasons() + _is_rate_limited(request, cd.get("email", ""))
            if reasons:
                logger.warning("Suspicious partner-pool submission suppressed: reasons=%s email=%s ip=%s",
                               reasons, cd.get("email"), _get_client_ip(request))
                messages.success(request, "Thank you. Your company profile has been received.")
                return redirect(reverse("partner_pool") + "#pool-form")

            profile = PartnerProfile.objects.create(
                company_name=cd["company_name"], website=cd.get("website") or "", country=cd["country"],
                city=cd.get("city") or "", company_type=cd["company_type"], company_size=cd.get("company_size") or "",
                sector=cd["sector"], products=cd["products"], offering=cd["offering"], seeking=cd["seeking"],
                partner_types=",".join(cd["partner_types"]), target_regions=",".join(cd["target_regions"]),
                contact_name=cd["contact_name"], contact_role=cd.get("contact_role") or "", email=cd["email"],
                phone=cd.get("phone") or "", consent=True, consent_at=timezone.now(),
                language=getattr(request, "LANGUAGE_CODE", "en") or "en",
                ip_address=_get_client_ip(request) or None,
                user_agent=(request.META.get("HTTP_USER_AGENT") or "")[:255],
            )

            pool = PartnerProfile.objects.filter(status__in=["approved", "introduced"]).exclude(pk=profile.pk)
            matches = suggestions_for(profile, pool, limit=5)
            admin_url = request.build_absolute_uri(reverse("admin:website_partnerprofile_change", args=[profile.pk]))
            match_lines = "\n".join(f"  {score}%  {o.company_name} ({o.country}): {', '.join(r)}" for score, o, r in matches) or "  None yet in the approved pool: this one is for us to hunt."
            body = (
                "New company in the partner pool (waiting for your review)\n\n"
                f"Company: {profile.company_name} ({profile.city + ', ' if profile.city else ''}{profile.country})\n"
                f"Type: {profile.get_company_type_display()} | Sector: {profile.get_sector_display()}\n"
                f"Products: {profile.products}\n"
                f"Website: {profile.website}\n\n"
                f"Offers:\n{profile.offering}\n\n"
                f"Seeks:\n{profile.seeking}\n"
                f"Partner types: {', '.join(profile.partner_type_labels())}\n"
                f"Regions: {', '.join(profile.target_region_labels())}\n\n"
                f"Contact: {profile.contact_name} ({profile.contact_role}) {profile.email} {profile.phone}\n\n"
                f"Possible matches in the pool:\n{match_lines}\n\n"
                f"Review and approve: {admin_url}\n"
            )
            receiver = getattr(settings, "CONTACT_RECIPIENT_EMAIL", "") or "contact@tradegateconsultants.com"
            from_email = getattr(settings, "DEFAULT_FROM_EMAIL", "") or "no-reply@tradegateconsultants.com"
            try:
                EmailMessage(
                    subject=f"[{_site_name(site)}] Partner pool: {profile.company_name} ({profile.country}), {len(matches)} possible match(es)",
                    body=body, from_email=from_email, to=[receiver], reply_to=[profile.email],
                ).send(fail_silently=False)
            except Exception:
                logger.exception("Partner pool email failed for profile_id=%s", profile.id)

            if site and site.hub_confirmation_email:
                from .partner_pool import confirmation_email
                subject, text = confirmation_email(profile)
                try:
                    EmailMessage(subject=subject, body=text, from_email=from_email, to=[profile.email],
                                 reply_to=[receiver]).send(fail_silently=False)
                except Exception:
                    logger.exception("Partner Hub confirmation email failed for profile_id=%s", profile.id)

            messages.success(request, "Thank you. Your company is registered. We review every profile within 2 working days and contact you when we see a fitting partner.")
            return redirect(reverse("partner_pool") + "#pool-form")
        messages.error(request, "Please correct the highlighted fields and try again.")
    else:
        form = PartnerPoolForm()

    faq = [
        ("Who can register?", "Companies from any country that look for business partners in Germany and the EU, and German or European companies that look for partners abroad."),
        ("Is my company visible to others?", "No. The Partner Hub is private. Only we see the entries. We compare profiles and introduce companies personally, and only with the agreement of both sides."),
        ("What does it cost?", "Registering costs nothing. If we find a fitting partner, we agree any service fee with you before we make an introduction."),
        ("What if there is no match in the network yet?", "We look for one. Your profile tells us exactly what to search for, and we can run an active partner search for you."),
        ("How do I update or delete my profile?", "Write to us at any time and we will update or delete it. We remove profiles that are no longer current."),
    ]
    steps = [
        ("Register", "Describe your company, what you offer and the partner you are looking for."),
        ("We review", "We check every profile before it enters the network, so it stays trustworthy."),
        ("We match", "Our system compares your profile with the network. We check every suggestion ourselves."),
        ("We introduce", "When both sides agree, we make the introduction and support the first steps."),
    ]
    promises = [
        "Your profile is private: no public listing, no names shared",
        "Every company is checked by us before it joins",
        "Introductions only with the agreement of both sides",
        "Registering costs nothing",
        "Update or delete your profile at any time",
    ]
    context = {
        "form": form,
        "steps": steps,
        "promises": promises,
        "faq": faq,
        "faq_json": faq_schema(faq),
        "page_meta": {
            "title": "TradeGate Partner Hub: Find Business Partners in Germany or Abroad",
            "description": "Register your company in the TradeGate Partner Hub, our private B2B network. We match companies with business partners in Germany, the EU and abroad and make personal introductions.",
            "canonical": request.build_absolute_uri(reverse("partner_pool")),
        },
        "breadcrumb_json": breadcrumbs(request, ("Partner Hub", reverse("partner_pool"))),
    }
    return render(request, "website/partner_pool.html", context)


@csrf_exempt
@require_http_methods(["POST"])
def visit_beacon(request):
    """Receives the page-view signal from the script in base.html (cookieless statistics)."""
    from . import analytics
    try:
        data = json.loads(request.body[:2000] or b"{}")
    except ValueError:
        data = {}
    if isinstance(data, dict):
        analytics.record_beacon(request, data)
    return HttpResponse(status=204)


def whatsapp(request):
    """Shareable WhatsApp page (used in email signatures): QR code on computers, straight to WhatsApp on phones.
    The number never appears as plain text in the page or in the email."""
    return render(request, "website/whatsapp.html", {
        "page_meta": {"title": "WhatsApp: TradeGate Consultants",
                      "description": "Chat with TradeGate Consultants on WhatsApp.",
                      "canonical": request.build_absolute_uri("/whatsapp/"), "noindex": True},
    })
