import re
import time
from urllib.parse import urlparse

from django import forms
from django.core import signing

FORM_SALT = "tradegate-form-start"


def new_form_stamp():
    """Signed start time: bots cannot fake an 'old' form to get past the speed check."""
    return signing.dumps(int(time.time()), salt=FORM_SALT)


def check_form_stamp(raw):
    """Raise ValidationError when the form was sent too fast, expired, or the stamp was tampered with."""
    try:
        started = int(signing.loads(raw or "", salt=FORM_SALT))
    except (signing.BadSignature, TypeError, ValueError):
        raise forms.ValidationError("This form session expired. Please refresh and try again.")
    elapsed = time.time() - started
    if elapsed < 3:
        raise forms.ValidationError("Please wait a few seconds before submitting.")
    if elapsed > 24 * 60 * 60:
        raise forms.ValidationError("This form session expired. Please refresh and try again.")
    return raw


def gibberish(text):
    """True for keyboard-mash text like 'Aaaqfjfwkdjifiefowkd'. Real words, including long German
    compounds, never have 7 or more consonants in a row once 'sch' is counted as one sound."""
    for word in re.findall(r"[A-Za-z]{7,}", (text or "").lower().replace("sch", "S")):
        if re.search(r"[bcdfghjklmnpqrstvwxzS]{7,}", word):
            return True
    return False


SERVICE_CHOICES = [
    ("", "Select service"),
    ("trade_fair", "Trade fair & event representation"),
    ("scouting", "Market entry & partner scouting"),
    ("distributor_search", "Distributor / reseller search"),
    ("local_presence", "Local EU presence without an office"),
    ("follow_up", "Trade fair follow-up & lead management"),
    ("exhibitor_recruitment", "Exhibitor recruitment (for trade-fair organisers)"),
    ("exhibit_abroad", "Exhibit at one of our partner events abroad"),
    ("partnership", "Partner with us (consultants and agents)"),
    ("other", "Other / Not sure yet"),
]

TIMELINE_CHOICES = [
    ("", "Select timeline"),
    ("asap", "ASAP (0–2 weeks)"),
    ("2_4_weeks", "2–4 weeks"),
    ("1_3_months", "1–3 months"),
    ("3_6_months", "3–6 months"),
    ("planning", "Just planning / researching"),
]

BUDGET_CHOICES = [
    ("", "Select budget range"),
    ("not_sure", "Not sure yet"),
    ("lt_1k", "Under €1,000"),
    ("1k_3k", "€1,000 – €3,000"),
    ("3k_10k", "€3,000 – €10,000"),
    ("10k_plus", "€10,000+"),
]

CONTACT_METHOD_CHOICES = [
    ("email", "Email"),
    ("phone", "Phone / WhatsApp"),
    ("video", "Video call"),
]

SUSPICIOUS_KEYWORDS = [
    "followers", "instagram growth", "tiktok growth", "web design services", "website redesign",
    "first page of google", "lead generation list", "email list", "buy traffic", "bitcoin", "forex",
    "viagra", "payday", "adult", "betting",
    "googlesearchindex",
    "google search index",
    "searchregister",
    "domain registration",
    "register your domain",
    "video promotion",
    "seo promotion",
    "backlinks",
    "guest post",
    "rank on google",
    "crypto investment",
    "casino",
    "loan offer",
    "whatsapp marketing",
]

FREE_EMAIL_DOMAINS = {
    "gmail.com", "googlemail.com", "yahoo.com", "outlook.com", "hotmail.com",
    "icloud.com", "aol.com", "proton.me", "protonmail.com", "gmx.com", "gmx.de",
}


class InquiryForm(forms.Form):
    # Honeypot: real visitors never see/fill this field.
    website_url = forms.CharField(
        required=False,
        widget=forms.TextInput(attrs={
            "autocomplete": "off",
            "tabindex": "-1",
            "class": "sr-only",
        }),
    )
    # Lightweight timing check: bots often submit instantly.
    form_started_at = forms.CharField(required=False, widget=forms.HiddenInput())

    full_name = forms.CharField(
        label="Full name",
        max_length=120,
        error_messages={
            "required": "Please enter your full name.",
            "max_length": "Full name is too long.",
        },
        widget=forms.TextInput(attrs={
            "placeholder": "Your name",
            "autocomplete": "name",
        }),
    )

    email = forms.EmailField(
        label="Business email",
        error_messages={
            "required": "Please enter your email address.",
            "invalid": "Please enter a valid email address.",
        },
        widget=forms.EmailInput(attrs={
            "placeholder": "you@company.com",
            "autocomplete": "email",
        }),
    )

    role = forms.CharField(
        label="Your role (optional)",
        required=False,
        max_length=100,
        widget=forms.TextInput(attrs={
            "placeholder": "Founder, Export Manager, Sales Director…",
            "autocomplete": "organization-title",
        }),
    )

    company_name = forms.CharField(
        label="Company / Organization",
        required=False,
        max_length=160,
        widget=forms.TextInput(attrs={
            "placeholder": "Company / Organization",
            "autocomplete": "organization",
        }),
    )

    website = forms.URLField(
        label="Company website",
        required=False,
        error_messages={
            "invalid": "Please enter a valid website URL starting with http:// or https://",
        },
        widget=forms.URLInput(attrs={
            "placeholder": "https://…",
            "autocomplete": "url",
        }),
    )

    country = forms.CharField(
        label="Country / Region",
        required=False,
        max_length=80,
        widget=forms.TextInput(attrs={
            "placeholder": "e.g., Rwanda, UAE, India",
        }),
    )

    industry = forms.CharField(
        label="Industry / sector (optional)",
        required=False,
        max_length=120,
        widget=forms.TextInput(attrs={
            "placeholder": "Food, manufacturing, tourism, tech…",
        }),
    )

    target_market = forms.CharField(
        label="Target market (optional)",
        required=False,
        max_length=120,
        widget=forms.TextInput(attrs={
            "placeholder": "Germany, DACH, EU, specific trade fair…",
        }),
    )

    service_interest = forms.ChoiceField(
        label="What do you need?",
        choices=SERVICE_CHOICES,
        error_messages={
            "required": "Please select the type of support you need.",
        },
        widget=forms.Select(),
    )

    timeline = forms.ChoiceField(
        label="Timeline (optional)",
        choices=TIMELINE_CHOICES,
        required=False,
        widget=forms.Select(),
    )

    budget_range = forms.ChoiceField(
        label="Budget range (optional)",
        choices=BUDGET_CHOICES,
        required=False,
        widget=forms.Select(),
    )

    contact_method = forms.ChoiceField(
        label="Preferred contact method (optional)",
        choices=CONTACT_METHOD_CHOICES,
        required=False,
        initial="email",
        widget=forms.RadioSelect(),
    )

    phone = forms.CharField(
        label="Phone / WhatsApp (optional)",
        required=False,
        max_length=40,
        widget=forms.TextInput(attrs={
            "placeholder": "+49 …",
            "autocomplete": "tel",
        }),
    )

    subject = forms.CharField(
        label="Subject",
        max_length=140,
        error_messages={
            "required": "Please enter a subject.",
            "max_length": "Subject is too long.",
        },
        widget=forms.TextInput(attrs={
            "placeholder": "Short subject",
        }),
    )

    message = forms.CharField(
        label="Project details",
        error_messages={
            "required": "Please provide some project details.",
        },
        widget=forms.Textarea(attrs={
            "rows": 6,
            "placeholder": "Tell us what you want to achieve, what you sell, who you want to reach, and whether a trade fair or partner search is already planned.",
        }),
    )

    consent = forms.BooleanField(
        label="I agree that TradeGate may store my message to respond to my request (GDPR).",
        required=True,
        error_messages={
            "required": "Consent is required to submit this form.",
        },
    )

    def __init__(self, *args, **kwargs):
        initial = kwargs.setdefault("initial", {})
        initial.setdefault("form_started_at", new_form_stamp())
        super().__init__(*args, **kwargs)

    def clean_website_url(self):
        val = (self.cleaned_data.get("website_url") or "").strip()
        if val:
            raise forms.ValidationError("Spam detected.")
        return val

    def clean_form_started_at(self):
        return check_form_stamp((self.cleaned_data.get("form_started_at") or "").strip())

    def clean_email(self):
        email = (self.cleaned_data.get("email") or "").strip().lower()
        # Do not block free email addresses, but the view will use this to score lead quality.
        return email

    def clean_website(self):
        website = (self.cleaned_data.get("website") or "").strip()
        if not website:
            return website
        parsed = urlparse(website)
        if parsed.netloc and any(bad in parsed.netloc.lower() for bad in ["searchregister", "googleindex", "seo"]):
            raise forms.ValidationError("Please provide your company website, not a promotional link.")
        return website

    def clean_message(self):
        msg = (self.cleaned_data.get("message") or "").strip()
        if len(msg) < 20:
            raise forms.ValidationError("Please provide a little more detail (at least 20 characters).")
        if len(re.sub(r"\s+", "", msg)) < 12:
            raise forms.ValidationError("Please provide a meaningful message.")
        return msg

    def clean(self):
        cleaned = super().clean()

        method = cleaned.get("contact_method")
        phone = (cleaned.get("phone") or "").strip()

        if method == "phone" and not phone:
            self.add_error("phone", "Please add a phone or WhatsApp number, or choose Email/Video call.")

        return cleaned

    def suspicious_reasons(self):
        """Return reasons that indicate a promotional/spam inquiry.

        We keep this separate from validation so suspicious submissions can be
        silently accepted but not emailed to the inbox.
        """
        if not self.is_valid():
            return ["invalid_form"]

        cd = self.cleaned_data
        text = " ".join([
            cd.get("subject", ""), cd.get("message", ""), cd.get("company_name", ""), cd.get("website", "")
        ]).lower()
        compact = text.replace("-", " ").replace("_", " ")

        reasons = []
        for keyword in SUSPICIOUS_KEYWORDS:
            if keyword in compact:
                reasons.append(f"keyword:{keyword}")

        # Classic bot / lead-seller patterns from the examples you received.
        if cd.get("service_interest") in {"follow_up", "local_presence"} and any(x in compact for x in ["video", "seo", "index", "domain"]):
            reasons.append("service_mismatch_promotion")

        if len(re.findall(r"https?://", compact)) >= 2:
            reasons.append("multiple_links")
        if gibberish(cd.get("subject", "")) or gibberish(cd.get("message", "")) or gibberish(cd.get("full_name", "")):
            reasons.append("gibberish")

        return reasons

    def quality_label(self):
        if not self.is_valid():
            return "Unqualified"
        cd = self.cleaned_data
        score = 0
        if cd.get("company_name"):
            score += 1
        if cd.get("website"):
            score += 1
        if cd.get("country"):
            score += 1
        if cd.get("industry"):
            score += 1
        if cd.get("target_market"):
            score += 1
        if cd.get("budget_range") and cd.get("budget_range") != "not_sure":
            score += 1
        if cd.get("timeline") and cd.get("timeline") != "planning":
            score += 1
        domain = cd.get("email", "").split("@")[-1]
        if domain and domain not in FREE_EMAIL_DOMAINS:
            score += 1
        if len(cd.get("message", "")) > 180:
            score += 1

        if score >= 6:
            return "Qualified"
        if score >= 3:
            return "Needs review"
        return "Low information"


# --- Partner pool registration -------------------------------------------------
from .partner_pool import (  # noqa: E402
    COMPANY_TYPE_CHOICES, COUNTRY_CHOICES, PARTNER_TYPE_CHOICES, SECTOR_CHOICES, SIZE_CHOICES, TARGET_CHOICES,
)


class PartnerPoolForm(forms.Form):
    website_url = forms.CharField(required=False, widget=forms.TextInput(attrs={"autocomplete": "off", "tabindex": "-1", "class": "sr-only"}))
    form_started_at = forms.CharField(required=False, widget=forms.HiddenInput())

    company_name = forms.CharField(label="Company name", max_length=160,
        error_messages={"required": "Please enter your company name."},
        widget=forms.TextInput(attrs={"autocomplete": "organization", "placeholder": "Company name"}))
    website = forms.URLField(label="Company website", required=False, assume_scheme="https",
        error_messages={"invalid": "Please enter a valid website, for example https://www.example.com"},
        widget=forms.URLInput(attrs={"placeholder": "https://", "autocomplete": "url"}))
    country = forms.ChoiceField(label="Country where you are based", choices=COUNTRY_CHOICES,
        error_messages={"required": "Please select your country."})
    city = forms.CharField(label="City", required=False, max_length=80, widget=forms.TextInput(attrs={"placeholder": "City"}))
    company_type = forms.ChoiceField(label="Type of company", choices=COMPANY_TYPE_CHOICES,
        error_messages={"required": "Please select the type of company."})
    company_size = forms.ChoiceField(label="Company size", choices=SIZE_CHOICES, required=False)
    sector = forms.ChoiceField(label="Sector", choices=SECTOR_CHOICES, error_messages={"required": "Please select your sector."})
    products = forms.CharField(label="Main products or services", max_length=300,
        error_messages={"required": "Please name your main products or services."},
        widget=forms.TextInput(attrs={"placeholder": "e.g. roasted coffee, solar inverters, logistics software"}))

    offering = forms.CharField(label="What do you offer a partner?", max_length=2000,
        error_messages={"required": "Please describe what you offer."},
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Capacity, certifications, markets you already serve, what makes you a good partner"}))
    seeking = forms.CharField(label="What kind of partner are you looking for?", max_length=2000,
        error_messages={"required": "Please describe the partner you are looking for."},
        widget=forms.Textarea(attrs={"rows": 4, "placeholder": "Type of company, products, size, what the partnership should achieve"}))
    partner_types = forms.MultipleChoiceField(label="Partner types you are looking for", choices=PARTNER_TYPE_CHOICES,
        widget=forms.CheckboxSelectMultiple, error_messages={"required": "Please choose at least one partner type."})
    target_regions = forms.MultipleChoiceField(label="Where are you looking for partners?", choices=TARGET_CHOICES,
        widget=forms.CheckboxSelectMultiple, error_messages={"required": "Please choose at least one region."})

    contact_name = forms.CharField(label="Contact person", max_length=120,
        error_messages={"required": "Please enter a contact person."},
        widget=forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Full name"}))
    contact_role = forms.CharField(label="Role", required=False, max_length=100,
        widget=forms.TextInput(attrs={"autocomplete": "organization-title", "placeholder": "Founder, Export Manager…"}))
    email = forms.EmailField(label="Business email", error_messages={"required": "Please enter your email address.", "invalid": "Please enter a valid email address."},
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@company.com"}))
    phone = forms.CharField(label="Phone / WhatsApp", required=False, max_length=40,
        widget=forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "+49 …"}))

    consent = forms.BooleanField(required=True,
        label="I agree that TradeGate stores this company profile in the TradeGate Partner Hub, compares it with other entries and contacts me about possible partners. Details are never published or passed on without my approval. I can withdraw at any time.",
        error_messages={"required": "Your consent is needed to add your company to the Partner Hub."})

    def __init__(self, *args, **kwargs):
        initial = kwargs.setdefault("initial", {})
        initial.setdefault("form_started_at", new_form_stamp())
        super().__init__(*args, **kwargs)

    def clean_website_url(self):
        if (self.cleaned_data.get("website_url") or "").strip():
            raise forms.ValidationError("Spam detected.")
        return ""

    def clean_form_started_at(self):
        return check_form_stamp((self.cleaned_data.get("form_started_at") or "").strip())

    def clean_email(self):
        return (self.cleaned_data.get("email") or "").strip().lower()

    def _min_text(self, field, n=30):
        val = (self.cleaned_data.get(field) or "").strip()
        if len(val) < n:
            raise forms.ValidationError(f"Please add a little more detail (at least {n} characters).")
        return val

    def clean_offering(self):
        return self._min_text("offering")

    def clean_seeking(self):
        return self._min_text("seeking")

    def suspicious_reasons(self):
        cd = self.cleaned_data
        text = " ".join(str(cd.get(k, "")) for k in ("company_name", "products", "offering", "seeking", "website")).lower().replace("-", " ")
        reasons = [f"keyword:{k}" for k in SUSPICIOUS_KEYWORDS if k in text]
        if len(re.findall(r"https?://", text)) >= 3:
            reasons.append("multiple_links")
        if any(gibberish(cd.get(k, "")) for k in ("company_name", "offering", "seeking", "contact_name")):
            reasons.append("gibberish")
        return reasons


STAND_SIZE_CHOICES = [
    ("", "Select"),
    ("not_sure", "Not sure yet"),
    ("small", "Small stand (9–12 m²)"),
    ("medium", "Medium stand (18–36 m²)"),
    ("large", "Large stand or space only (36 m² and more)"),
    ("sponsorship", "Sponsorship or branding"),
    ("visit", "Visiting only"),
]


class BrochureRequestForm(forms.Form):
    """Short lead form on partner event pages: the brochure comes by personal link."""

    website_url = forms.CharField(required=False, widget=forms.TextInput(attrs={"autocomplete": "off", "tabindex": "-1", "class": "sr-only", "aria-hidden": "true"}))
    form_started_at = forms.CharField(required=False, widget=forms.HiddenInput())

    full_name = forms.CharField(label="Your name", max_length=120,
        error_messages={"required": "Please enter your name."},
        widget=forms.TextInput(attrs={"autocomplete": "name", "placeholder": "Full name"}))
    company_name = forms.CharField(label="Company", max_length=160,
        error_messages={"required": "Please enter your company name."},
        widget=forms.TextInput(attrs={"autocomplete": "organization", "placeholder": "Company name"}))
    email = forms.EmailField(label="Business email",
        error_messages={"required": "Please enter your email address.", "invalid": "Please enter a valid email address."},
        widget=forms.EmailInput(attrs={"autocomplete": "email", "placeholder": "you@company.com"}))
    country = forms.ChoiceField(label="Country where your company is based", choices=COUNTRY_CHOICES,
        error_messages={"required": "Please select your country."})
    stand_size = forms.ChoiceField(label="What are you interested in?", choices=STAND_SIZE_CHOICES,
        error_messages={"required": "Please choose what you are interested in."})
    phone = forms.CharField(label="Phone / WhatsApp", required=False, max_length=40,
        widget=forms.TextInput(attrs={"autocomplete": "tel", "placeholder": "+49 …"}))
    consent = forms.BooleanField(required=True,
        label="I agree that TradeGate Consultants stores these details and contacts me about this event. The brochure is for my company's own use.",
        error_messages={"required": "Please agree so that we can send you the brochure."})

    def __init__(self, *args, **kwargs):
        initial = kwargs.setdefault("initial", {})
        initial.setdefault("form_started_at", new_form_stamp())
        super().__init__(*args, **kwargs)

    def clean_website_url(self):
        if (self.cleaned_data.get("website_url") or "").strip():
            raise forms.ValidationError("Spam detected.")
        return ""

    def clean_form_started_at(self):
        return check_form_stamp((self.cleaned_data.get("form_started_at") or "").strip())

    def clean_email(self):
        return (self.cleaned_data.get("email") or "").strip().lower()

    def is_business_email(self):
        domain = (self.cleaned_data.get("email") or "").rsplit("@", 1)[-1]
        return domain not in FREE_EMAIL_DOMAINS

    def suspicious_reasons(self):
        cd = self.cleaned_data
        text = " ".join(str(cd.get(k, "")) for k in ("full_name", "company_name")).lower()
        reasons = [f"keyword:{k}" for k in SUSPICIOUS_KEYWORDS if k in text]
        if re.search(r"https?://|www\.", text):
            reasons.append("link_in_name")
        if any(gibberish(cd.get(k, "")) for k in ("full_name", "company_name")):
            reasons.append("gibberish")
        return reasons
