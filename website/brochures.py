"""Protected partner-event brochures.

- PDFs live outside the public media folder (PRIVATE_MEDIA_ROOT), so nginx never serves them.
- A visitor leaves name, company and email; we email a personal, signed link that expires.
- Each download is stamped on every page with the requester's company and email, and logged.
"""
import io
import logging
from datetime import date

from django.core import signing

logger = logging.getLogger(__name__)

TOKEN_SALT = "tradegate-brochure-link"
LINK_DAYS = 14
MAX_DOWNLOADS = 10


def make_token(inquiry, material):
    return signing.dumps({"i": inquiry.pk, "m": material.pk}, salt=TOKEN_SALT, compress=True)


def read_token(token):
    """(inquiry_id, material_id) or None when the link is invalid or expired."""
    try:
        data = signing.loads(token, salt=TOKEN_SALT, max_age=LINK_DAYS * 24 * 3600)
        return int(data["i"]), int(data["m"])
    except (signing.BadSignature, KeyError, TypeError, ValueError):
        return None


def _pdf_text(value):
    value = (value or "").encode("cp1252", "replace").decode("cp1252")
    return value.replace("\\", "\\\\").replace("(", "\\(").replace(")", "\\)")


def stamp_pdf(raw, company, email, title=""):
    """Footer band on every page: who the copy was prepared for. Returns the original bytes if stamping fails."""
    try:
        from pypdf import PdfReader, PdfWriter
        from pypdf.generic import DecodedStreamObject, DictionaryObject, NameObject
    except ImportError:
        logger.warning("pypdf not installed: brochure delivered without personal stamp")
        return raw
    try:
        reader = PdfReader(io.BytesIO(raw))
        writer = PdfWriter()
        helper = PdfWriter()
        today = date.today().strftime("%d %b %Y")
        line = _pdf_text(
            f"Prepared for {company} ({email}) on {today}  |  Shared by TradeGate Consultants  |  "
            "Stand bookings through TradeGate: info@tradegateconsultants.com"
        )
        font = helper._add_object(DictionaryObject({
            NameObject("/Type"): NameObject("/Font"),
            NameObject("/Subtype"): NameObject("/Type1"),
            NameObject("/BaseFont"): NameObject("/Helvetica"),
            NameObject("/Encoding"): NameObject("/WinAnsiEncoding"),
        }))
        for page in reader.pages:
            box = page.mediabox
            w, h = float(box.width), float(box.height)
            x0, y0 = float(box.left), float(box.bottom)
            size = max(6.5, min(9.0, w / 160))
            band = size * 2.1
            ops = (
                f"q 0.027 0.067 0.122 rg {x0:.2f} {y0:.2f} {w:.2f} {band:.2f} re f "
                f"BT /TGF1 {size:.2f} Tf 0.839 0.655 0.31 rg {x0 + size * 1.4:.2f} {y0 + band * 0.34:.2f} Td ({line}) Tj ET Q"
            )
            stream = DecodedStreamObject()
            stream.set_data(ops.encode("latin-1"))
            overlay = helper.add_blank_page(width=x0 + w, height=y0 + h)
            overlay[NameObject("/Resources")] = DictionaryObject({
                NameObject("/Font"): DictionaryObject({NameObject("/TGF1"): font}),
            })
            overlay[NameObject("/Contents")] = helper._add_object(stream)
            page.merge_page(overlay, over=True)
            added = writer.add_page(page)
            try:
                added.compress_content_streams()
            except Exception:
                pass
        writer.add_metadata({
            "/Title": title or "Event brochure",
            "/Author": "TradeGate Consultants",
            "/Subject": f"Prepared for {company} ({email}) on {today}",
            "/Producer": "TradeGate Consultants",
        })
        out = io.BytesIO()
        writer.write(out)
        return out.getvalue()
    except Exception:
        logger.exception("Brochure stamping failed; delivering the unstamped TradeGate edition")
        return raw


# Email to the requester, in the language they used on the website.
REQUESTER_EMAIL = {
    "en": (
        "Your brochure for {event}",
        "Hello {name},\n\nthank you for your interest in {event}.\n\n{links}\n\n{notice}"
        "We are happy to explain the stand options, check what is still available and help you with the "
        "application. Simply reply to this email or tell us a good time for a short call.\n\n"
        "Kind regards\nTradeGate Consultants\ninfo@tradegateconsultants.com · www.tradegateconsultants.com",
        "Your personal download link (valid for {days} days):",
        "We will send you the brochure, prices and application form personally within one working day.",
    ),
    "de": (
        "Ihre Broschüre zur {event}",
        "Guten Tag {name},\n\nvielen Dank für Ihr Interesse an der {event}.\n\n{links}\n\n{notice}"
        "Gern erklären wir Ihnen die Standoptionen, prüfen die Verfügbarkeit und helfen bei der Anmeldung. "
        "Antworten Sie einfach auf diese E-Mail oder nennen Sie uns einen Termin für ein kurzes Gespräch.\n\n"
        "Mit freundlichen Grüßen\nTradeGate Consultants\ninfo@tradegateconsultants.com · www.tradegateconsultants.com",
        "Ihr persönlicher Download-Link ({days} Tage gültig):",
        "Wir senden Ihnen Broschüre, Preise und Anmeldeformular innerhalb eines Werktages persönlich zu.",
    ),
    "fr": (
        "Votre brochure pour {event}",
        "Bonjour {name},\n\nmerci de votre intérêt pour {event}.\n\n{links}\n\n{notice}"
        "Nous vous expliquons volontiers les options de stand, vérifions les disponibilités et vous aidons pour "
        "l’inscription. Répondez simplement à cet e-mail ou indiquez-nous un moment pour un court appel.\n\n"
        "Cordialement\nTradeGate Consultants\ninfo@tradegateconsultants.com · www.tradegateconsultants.com",
        "Votre lien de téléchargement personnel (valable {days} jours) :",
        "Nous vous enverrons personnellement la brochure, les tarifs et le formulaire d’inscription sous un jour ouvré.",
    ),
    "pt": (
        "A sua brochura para {event}",
        "Olá {name},\n\nobrigado pelo seu interesse em {event}.\n\n{links}\n\n{notice}"
        "Teremos todo o gosto em explicar as opções de stand, verificar a disponibilidade e ajudar na inscrição. "
        "Basta responder a este e-mail ou indicar-nos uma hora para uma chamada curta.\n\n"
        "Com os melhores cumprimentos\nTradeGate Consultants\ninfo@tradegateconsultants.com · www.tradegateconsultants.com",
        "O seu link pessoal de download (válido por {days} dias):",
        "Enviaremos pessoalmente a brochura, os preços e o formulário de inscrição no prazo de um dia útil.",
    ),
    "es": (
        "Su folleto de {event}",
        "Hola {name}:\n\ngracias por su interés en {event}.\n\n{links}\n\n{notice}"
        "Con gusto le explicamos las opciones de stand, comprobamos la disponibilidad y le ayudamos con la "
        "inscripción. Simplemente responda a este correo o indíquenos un momento para una llamada breve.\n\n"
        "Saludos cordiales\nTradeGate Consultants\ninfo@tradegateconsultants.com · www.tradegateconsultants.com",
        "Su enlace de descarga personal (válido durante {days} días):",
        "Le enviaremos personalmente el folleto, los precios y el formulario de inscripción en un día laborable.",
    ),
}


def requester_email(lang, name, event, links, notice=""):
    """(subject, body). links: list of (title, url)."""
    subject, body, links_intro, no_links = REQUESTER_EMAIL.get(lang, REQUESTER_EMAIL["en"])
    if links:
        block = links_intro.format(days=LINK_DAYS) + "\n" + "\n".join(f"{t}:\n{u}" for t, u in links)
    else:
        block = no_links
    notice_block = f"{notice}\n\n" if notice else ""
    return subject.format(event=event), body.format(name=name, event=event, links=block, notice=notice_block)
