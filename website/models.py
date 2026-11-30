from django.core.files.storage import FileSystemStorage
from django.db import models
from django.core.validators import FileExtensionValidator, MinLengthValidator, URLValidator
from django.core.exceptions import ValidationError
from django.urls import reverse

from .partner_pool import COMPANY_TYPE_CHOICES, SECTOR_CHOICES


class TimeStampedModel(models.Model):
    created_at = models.DateTimeField(auto_now_add=True)
    updated_at = models.DateTimeField(auto_now=True)

    class Meta:
        abstract = True


class SiteSettings(models.Model):
    """
    Singleton-ish site settings (enforced in admin).

    IMPORTANT:
    - We keep your existing fields to avoid breaking templates.
    - We ADD ops-ready fields: structured address + socials.
    - We ADD updated_at to support admin display/read-only and avoid admin errors.
    """

    # --- Brand / header ---
    site_name = models.CharField(max_length=120, default="TradeGate Consultants")
    tagline = models.CharField(max_length=180, blank=True, default="Strategy. Execution. Growth.")

    # Existing contact fields (kept)
    primary_email = models.EmailField(blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")

    # Existing address field (kept so base.html doesn't break)
    address = models.TextField(blank=True, default="")

    # NEW: structured address (optional; can be used in templates later)
    address_line1 = models.CharField(max_length=160, blank=True, default="")
    address_line2 = models.CharField(max_length=160, blank=True, default="")
    postal_code = models.CharField(max_length=20, blank=True, default="")
    city = models.CharField(max_length=80, blank=True, default="")
    country = models.CharField(max_length=80, blank=True, default="Germany")

    # --- Footer socials (NEW) ---
    facebook_url = models.URLField(blank=True, default="", validators=[URLValidator()])
    instagram_url = models.URLField(blank=True, default="", validators=[URLValidator()])
    x_url = models.URLField(blank=True, default="", validators=[URLValidator()])         # Twitter/X
    whatsapp_url = models.URLField(blank=True, default="", validators=[URLValidator()])  # wa.me or api.whatsapp.com

    # Homepage hero (existing)
    hero_title = models.CharField(max_length=120, default="Cross-border growth with clarity.")
    hero_subtitle = models.CharField(
        max_length=220,
        default="We help companies enter markets, build partnerships, and execute with confidence.",
    )
    hero_cta_label = models.CharField(max_length=40, default="Contact us")
    hero_cta_url = models.CharField(max_length=200, default="/contact/")

    # SEO defaults (existing)
    meta_title = models.CharField(max_length=70, blank=True, default="")
    meta_description = models.CharField(max_length=160, blank=True, default="")
    og_image_url = models.URLField(blank=True, default="")

    # Branding colors (existing)
    brand_primary = models.CharField(max_length=20, default="#0B1220")  # deep navy
    brand_accent = models.CharField(max_length=20, default="#C6A15B")   # warm gold
    brand_muted = models.CharField(max_length=20, default="#94A3B8")    # slate-ish

    # Partner Hub
    hub_confirmation_email = models.BooleanField(
        default=False,
        verbose_name="Partner Hub: send confirmation email",
        help_text="When ticked, companies that register in the Partner Hub get a short confirmation email in the language they used "
                  "(what happens next, profile is private, reply to update or delete). You always get your own notification.",
    )

    # ✅ NEW: prevents your admin “updated_at not found” errors
    updated_at = models.DateTimeField(auto_now=True)

    def __str__(self):
        return self.site_name or "TradeGate"

    class Meta:
        verbose_name = "Site Settings"
        verbose_name_plural = "Site Settings"


class NavigationItem(TimeStampedModel):
    """
    CMS-driven navigation with stable anchor rule.

    - Admin can change label/order/visibility
    - But anchors are controlled so your one-page layout can't break.
    """

    KIND_CHOICES = (
        ("anchor", "Homepage section (#anchor)"),
        ("internal", "Internal page (named URL)"),
        ("external", "External URL"),
    )

    # Keep this list tight to prevent broken layout.
    # Add more anchors only when they exist in home.html.
    ALLOWED_ANCHORS = ["pillars", "services", "opportunities", "process"]

    label = models.CharField(max_length=50)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default="anchor")

    # For kind="anchor"
    anchor = models.SlugField(max_length=50, blank=True, default="")

    # For kind="internal" (must match named url patterns)
    url_name = models.CharField(max_length=80, blank=True, default="")

    # For kind="external"
    external_url = models.URLField(blank=True, default="", validators=[URLValidator()])

    is_visible = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=10)

    # Optional: CTA button in nav (e.g. "Book a call")
    is_cta = models.BooleanField(default=False)

    class Meta:
        ordering = ("order", "label")
        verbose_name = "Navigation Item"
        verbose_name_plural = "Navigation"

    def __str__(self):
        return self.label

    def clean(self):
        # Enforce stable anchors
        if self.kind == "anchor":
            if not self.anchor:
                raise ValidationError({"anchor": "Anchor is required when kind = anchor."})
            if self.anchor not in self.ALLOWED_ANCHORS:
                raise ValidationError(
                    {"anchor": f"Anchor must be one of: {', '.join(self.ALLOWED_ANCHORS)}"}
                )

        if self.kind == "internal" and not self.url_name:
            raise ValidationError({"url_name": "url_name is required when kind = internal."})

        if self.kind == "external" and not self.external_url:
            raise ValidationError({"external_url": "external_url is required when kind = external."})

        # Only one CTA item at a time
        if self.is_cta:
            qs = NavigationItem.objects.filter(is_cta=True)
            if self.pk:
                qs = qs.exclude(pk=self.pk)
            if qs.exists():
                raise ValidationError({"is_cta": "Only one NavigationItem can be CTA at a time."})

    def get_href(self):
        if self.kind == "anchor" and self.anchor:
            return f"/#{self.anchor}"
        if self.kind == "internal" and self.url_name:
            try:
                return reverse(self.url_name)
            except Exception:
                return "/"
        if self.kind == "external" and self.external_url:
            return self.external_url
        return "/"


class Service(TimeStampedModel):
    title = models.CharField(max_length=120)
    short_description = models.CharField(max_length=220)
    icon = models.CharField(max_length=40, blank=True, default="Briefcase")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title

    class Meta:
        ordering = ["order", "title"]


class Industry(TimeStampedModel):
    name = models.CharField(max_length=120)
    short_description = models.CharField(max_length=220, blank=True, default="")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.name

    class Meta:
        ordering = ["order", "name"]
        verbose_name_plural = "Industries"


class ProcessStep(TimeStampedModel):
    title = models.CharField(max_length=120)
    description = models.CharField(max_length=240)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return f"{self.order}. {self.title}"

    class Meta:
        ordering = ["order"]


class LegalPage(TimeStampedModel):
    """
    Two records: impressum, datenschutz (but can support more).
    """
    KEY_CHOICES = (
        ("impressum", "Impressum"),
        ("datenschutz", "Datenschutz"),
    )

    key = models.CharField(max_length=40, choices=KEY_CHOICES, unique=True)
    title = models.CharField(max_length=120)
    content = models.TextField(
        validators=[MinLengthValidator(20)],
        help_text="You can paste formatted text here.",
    )
    meta_title = models.CharField(max_length=70, blank=True, default="")
    meta_description = models.CharField(max_length=160, blank=True, default="")

    def __str__(self):
        return self.get_key_display()

    def get_absolute_url(self):
        return reverse("legal_page", kwargs={"key": self.key})

    class Meta:
        ordering = ["key"]


class TradeFairOpportunity(TimeStampedModel):
    """
    Homepage/admin carousel for trade fair and market-access opportunities.

    It is intentionally lightweight: uploaded images are optional and an
    external image URL can be used as a fallback. If no records exist yet,
    views.py shows safe example opportunity cards instead of pretending they
    are completed TradeGate events.
    """

    title = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True)
    city_country = models.CharField(max_length=120, blank=True, default="")
    date_label = models.CharField(max_length=120, blank=True, default="")
    industry = models.CharField(max_length=140, blank=True, default="")
    summary = models.CharField(max_length=260)
    image = models.FileField(upload_to="event-opportunities/", blank=True, default="")
    image_url = models.URLField(blank=True, default="", validators=[URLValidator()])
    visual_label = models.CharField(max_length=20, blank=True, default="")
    cta_label = models.CharField(max_length=60, default="Request representation")
    cta_url = models.CharField(max_length=220, default="/contact/?service=trade_fair#contact-form")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    def __str__(self):
        return self.title

    def display_image_url(self):
        if self.image:
            try:
                return self.image.url
            except Exception:
                pass
        return self.image_url

    class Meta:
        ordering = ["order", "title"]
        verbose_name = "Trade Fair / Market Opportunity"
        verbose_name_plural = "Trade Fair & Market Opportunities"


class Inquiry(TimeStampedModel):
    full_name = models.CharField(max_length=120)
    email = models.EmailField()
    subject = models.CharField(max_length=160)
    message = models.TextField(validators=[MinLengthValidator(10)])

    company_name = models.CharField(max_length=160, blank=True, default="")
    website = models.URLField(blank=True, default="")
    country = models.CharField(max_length=80, blank=True, default="")
    service_interest = models.CharField(max_length=40, blank=True, default="")
    timeline = models.CharField(max_length=40, blank=True, default="")
    budget_range = models.CharField(max_length=40, blank=True, default="")
    contact_method = models.CharField(max_length=20, blank=True, default="")
    phone = models.CharField(max_length=40, blank=True, default="")
    consent = models.BooleanField(default=False)

    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.CharField(max_length=255, blank=True, default="")

    is_handled = models.BooleanField(default=False)

    SOURCE_CONTACT = "contact"
    SOURCE_MATERIALS = "materials"
    source = models.CharField(
        max_length=20, blank=True, default=SOURCE_CONTACT,
        choices=[(SOURCE_CONTACT, "Contact form"), (SOURCE_MATERIALS, "Brochure request (partner event)")],
    )
    trade_fair = models.ForeignKey(
        "TradeFair", null=True, blank=True, on_delete=models.SET_NULL, related_name="inquiries",
        help_text="Partner event the request came from.",
    )

    def __str__(self):
        return f"{self.full_name} — {self.subject}"

    class Meta:
        ordering = ["-created_at"]
        verbose_name_plural = "Inquiries"





class TradeFair(TimeStampedModel):
    """
    Trade fair calendar entry.

    Two kinds:
    - "represented": events TradeGate recruits exhibitors for, shown only
      after the organiser has given written permission (is_published).
    - "germany": major German trade fairs listed for information, with our
      own short description and a link to the organiser's official site.
    """

    KIND_REPRESENTED = "represented"
    KIND_GERMANY = "germany"
    KIND_CHOICES = [
        (KIND_REPRESENTED, "Event we recruit exhibitors for"),
        (KIND_GERMANY, "German trade fair (information listing)"),
    ]

    name = models.CharField(max_length=140)
    slug = models.SlugField(max_length=160, unique=True)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default=KIND_GERMANY)
    start_date = models.DateField(null=True, blank=True)
    end_date = models.DateField(null=True, blank=True)
    date_note = models.CharField(
        max_length=120, blank=True, default="",
        help_text="Optional, e.g. 'Dates to be confirmed by the organiser'.",
    )
    city = models.CharField(max_length=80, blank=True, default="")
    country = models.CharField(max_length=80, blank=True, default="Germany")
    venue = models.CharField(max_length=160, blank=True, default="")
    organiser = models.CharField(
        max_length=160, blank=True, default="",
        help_text="Internal for partner events (not shown on the website). Shown for German calendar listings.",
    )
    sectors = models.CharField(max_length=220, blank=True, default="", help_text="Comma-separated.")
    summary = models.CharField(max_length=260, help_text="One or two sentences in our own words.")
    description = models.TextField(blank=True, default="", help_text="Our own words. Do not copy the organiser's text.")
    who_should_exhibit = models.TextField(blank=True, default="", help_text="One item per line.")
    who_should_visit = models.TextField(blank=True, default="", help_text="One item per line.")
    how_we_help = models.TextField(blank=True, default="", help_text="One item per line.")
    our_role = models.CharField(
        max_length=160, blank=True, default="",
        help_text="Represented events only, exactly as the agreement allows, e.g. 'Exhibitor recruitment partner for Germany'.",
    )
    official_url = models.URLField(
        blank=True, default="", validators=[URLValidator()],
        help_text="German calendar listings only: shown as 'Official event website'. Leave empty if there is no working link; the page then says 'Official link not available'. Partner events: leave empty. It is deleted automatically on save, so organiser websites are never published.",
    )

    # Partner event materials (supplied by the organiser, used with permission)
    materials_permission = models.BooleanField(
        default=False,
        help_text="Partner events: the organiser has given written permission to show the event name, logo and materials on our website.",
    )
    logo = models.FileField(upload_to="trade-fairs/logos/", blank=True, default="", validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp", "svg"])])
    cover_image = models.FileField(upload_to="trade-fairs/covers/", blank=True, default="", validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])])
    brochure = models.FileField(upload_to="trade-fairs/brochures/", blank=True, default="", validators=[FileExtensionValidator(["pdf"])], help_text="PDF from the organiser, e.g. exhibitor brochure.")
    packages_text = models.TextField(
        blank=True, default="",
        help_text="Stand and sponsorship packages, one per line: Name | Price | Short description",
    )
    packages_image = models.FileField(
        upload_to="trade-fairs/packages/", blank=True, default="",
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])],
        help_text="Optional: the organiser's price list as an image (e.g. a brochure page). Shown with or instead of the package list.",
    )
    packages_note = models.CharField(
        max_length=260, blank=True,
        default="Prices are set by the organiser. Our fee is paid by the organiser, so booking through us does not add to your price.",
        help_text="Short note shown under the packages (currency, VAT, validity).",
    )

    seo_title = models.CharField(
        max_length=70, blank=True, default="",
        help_text="Google title (about 55 characters, the words exhibitors search for). Empty = automatic. "
                  "' | TradeGate Consultants' is added automatically.",
    )
    seo_description = models.CharField(
        max_length=170, blank=True, default="",
        help_text="Google description (about 150 characters): dates, place, price from, what we do. Empty = summary.",
    )
    faq_text = models.TextField(
        blank=True, default="",
        help_text="Questions and answers on the event page, one per line: Question | Answer. "
                  "Shown on the page and given to Google as FAQ data.",
    )
    booking_notice = models.CharField(
        max_length=260, blank=True, default="",
        help_text="Partner events: an important booking condition from the agreement, shown prominently on the event page and cards, "
                  "e.g. 'Sales activities for companies based in Germany start on 1 January 2027.' Leave empty if none.",
    )

    is_published = models.BooleanField(
        default=False,
        help_text="Partner events: tick only once the organiser has given written permission to list the event.",
    )
    show_in_carousel = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["start_date", "order", "name"]
        verbose_name = "Trade fair (calendar)"
        verbose_name_plural = "Trade fair calendar"

    def __str__(self):
        return self.name

    @property
    def is_represented(self):
        return self.kind == self.KIND_REPRESENTED

    @property
    def sector_list(self):
        return [s.strip() for s in self.sectors.split(",") if s.strip()]

    def _lines(self, value):
        return [line.strip(" -•\t") for line in value.splitlines() if line.strip(" -•\t")]

    @property
    def exhibit_list(self):
        return self._lines(self.who_should_exhibit)

    @property
    def visit_list(self):
        return self._lines(self.who_should_visit)

    @property
    def help_list(self):
        return self._lines(self.how_we_help)

    def save(self, *args, **kwargs):
        # Partner events: never store the organiser's website, so it can never be shown.
        if self.kind == self.KIND_REPRESENTED:
            self.official_url = ""
        super().save(*args, **kwargs)

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.kind == self.KIND_REPRESENTED and self.is_published and not self.materials_permission:
            raise ValidationError({"is_published": "Partner events can only be published after the organiser's written permission is recorded (tick 'materials permission')."})

    @property
    def package_list(self):
        rows = []
        for line in self.packages_text.splitlines():
            parts = [p.strip() for p in line.split("|")]
            if parts and parts[0]:
                rows.append({"name": parts[0], "price": parts[1] if len(parts) > 1 else "", "details": parts[2] if len(parts) > 2 else ""})
        return rows

    @property
    def date_label(self):
        if not self.start_date:
            return self.date_note or "Dates to be announced"
        s, e = self.start_date, self.end_date or self.start_date
        if s == e:
            return s.strftime("%-d %B %Y")
        if s.year == e.year and s.month == e.month:
            return f"{s.day}–{e.day} {e.strftime('%B %Y')}"
        if s.year == e.year:
            return f"{s.strftime('%-d %B')} – {e.strftime('%-d %B %Y')}"
        return f"{s.strftime('%-d %B %Y')} – {e.strftime('%-d %B %Y')}"

    @property
    def public_official_url(self):
        """The organiser's link is only shown for events we are not affiliated with."""
        return "" if self.is_represented else self.official_url

    @property
    def has_official_banner(self):
        return bool(self.cover_image) and self.materials_permission

    @property
    def show_logo(self):
        return bool(self.logo) and (self.materials_permission or not self.is_represented)

    def _public_materials(self, kind):
        if not (self.is_represented and self.materials_permission):
            return []
        out = []
        for m in self.materials.all():
            if m.kind == kind and m.is_public and m.contacts_removed:
                if (m.private_file if kind == "document" else m.file):
                    out.append(m)
        return out

    @property
    def faq_list(self):
        rows = []
        for line in self.faq_text.splitlines():
            q, sep, a = line.partition("|")
            if sep and q.strip() and a.strip():
                rows.append((q.strip(), a.strip()))
        return rows

    @property
    def viewer_items(self):
        """Images first, then floor plans: one image viewer on the event page."""
        return self.gallery + self.floor_plans

    @property
    def gallery(self):
        return self._public_materials("image")

    @property
    def floor_plans(self):
        return self._public_materials("floor_plan")

    @property
    def documents(self):
        return self._public_materials("document")

    @property
    def place_label(self):
        return ", ".join([p for p in [self.city, self.country] if p])



class PrivateStorage(FileSystemStorage):
    """Files outside the public media folder (PRIVATE_MEDIA_ROOT): nginx never serves them, they have no URL."""

    @property
    def base_location(self):
        from django.conf import settings
        return settings.PRIVATE_MEDIA_ROOT

    @property
    def location(self):
        import os
        return os.path.abspath(self.base_location)

    @property
    def base_url(self):
        return None

    def url(self, name):
        return "#protected-file"  # no public URL; admin shows the file name only


def private_storage():
    return PrivateStorage()


class TradeFairMaterial(TimeStampedModel):
    """Organiser materials shown on a partner event page (images, floor plans, documents)."""

    KIND_IMAGE = "image"
    KIND_FLOOR_PLAN = "floor_plan"
    KIND_DOCUMENT = "document"
    KIND_CHOICES = [
        (KIND_IMAGE, "Image (flyer, photo, price page)"),
        (KIND_FLOOR_PLAN, "Floor plan"),
        (KIND_DOCUMENT, "Document, protected (PDF, sent by personal link)"),
    ]

    fair = models.ForeignKey(TradeFair, on_delete=models.CASCADE, related_name="materials")
    title = models.CharField(max_length=120)
    kind = models.CharField(max_length=20, choices=KIND_CHOICES, default=KIND_IMAGE)
    file = models.FileField(
        upload_to="trade-fairs/materials/", blank=True, default="",
        validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])],
        verbose_name="Image",
        help_text="Images and floor plans: JPG, PNG or WebP, ideally with our watermark. Shown on the page in the image viewer.",
    )
    private_file = models.FileField(
        upload_to="partner-documents/", blank=True, default="", storage=private_storage,
        validators=[FileExtensionValidator(["pdf"])],
        verbose_name="Protected PDF",
        help_text="Documents only (brochure, prospectus). Stored outside the public website: visitors receive it only "
                  "through a personal download link after leaving their details, stamped with their company name.",
    )
    contacts_removed = models.BooleanField(
        default=False,
        verbose_name="Organiser contacts removed",
        help_text="Tick only after checking every page: no organiser phone numbers, emails, websites, QR codes, "
                  "social media or company names. Materials are never shown on the website until this is ticked.",
    )
    is_public = models.BooleanField(default=True, verbose_name="Show on website")
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "Event material"
        verbose_name_plural = "Event materials"

    def __str__(self):
        return self.title

    @property
    def is_document(self):
        return self.kind == self.KIND_DOCUMENT

    def clean(self):
        from django.core.exceptions import ValidationError
        if self.is_public and not self.contacts_removed:
            raise ValidationError({"contacts_removed": "Check the file for organiser contacts and tick this box before showing it on the website."})
        if self.is_document:
            if not self.private_file:
                raise ValidationError({"private_file": "Upload the PDF as 'Protected PDF'."})
            if self.file:
                raise ValidationError({"file": "Documents are uploaded as 'Protected PDF' only, never as a public image."})
        else:
            if not self.file:
                raise ValidationError({"file": "Upload the image here."})
            if self.private_file:
                raise ValidationError({"private_file": "Only documents use 'Protected PDF'. Choose the kind 'Document'."})


class DocumentDownload(models.Model):
    """One download of a protected document through a personal link (no IP stored)."""

    inquiry = models.ForeignKey(Inquiry, on_delete=models.CASCADE, related_name="downloads")
    material = models.ForeignKey(TradeFairMaterial, on_delete=models.CASCADE, related_name="downloads")
    downloaded_at = models.DateTimeField(auto_now_add=True)

    class Meta:
        ordering = ["-downloaded_at"]
        verbose_name = "Brochure download"
        verbose_name_plural = "Brochure downloads"

    def __str__(self):
        return f"{self.material} → {self.inquiry.company_name or self.inquiry.email}"


class ServicePackage(TimeStampedModel):
    """Packages and prices shown on each service page. Editable in admin."""

    service_slug = models.SlugField(max_length=160, help_text="Which service page this package belongs to.")
    name = models.CharField(max_length=80)
    price = models.CharField(max_length=40, help_text="e.g. '€490', 'From €890', 'By quote'.")
    unit = models.CharField(max_length=80, blank=True, default="", help_text="e.g. 'one-off', 'per month, minimum 3 months'.")
    best_for = models.CharField(max_length=120, blank=True, default="")
    includes = models.TextField(blank=True, default="", help_text="One item per line.")
    featured = models.BooleanField(default=False, help_text="Highlight as 'Most chosen'.")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["service_slug", "order", "pk"]
        verbose_name = "Service package"
        verbose_name_plural = "Service packages and prices"

    def __str__(self):
        return f"{self.name} ({self.price})"

    @property
    def include_list(self):
        return [line.strip(" -•\t") for line in self.includes.splitlines() if line.strip(" -•\t")]


class TeamProfile(TimeStampedModel):
    """People shown on the About page."""

    name = models.CharField(max_length=120)
    role = models.CharField(max_length=120, blank=True, default="")
    location = models.CharField(max_length=120, blank=True, default="")
    photo = models.FileField(upload_to="team/", blank=True, default="", validators=[FileExtensionValidator(["png", "jpg", "jpeg", "webp"])], help_text="Shown view-only. Upload a web-size image (about 600 x 600 px).")
    photo_url = models.CharField(max_length=220, blank=True, default="", help_text="Used when no photo is uploaded.")
    linkedin_url = models.URLField(blank=True, default="")
    intro = models.TextField(blank=True, default="")
    partners_text = models.TextField(blank=True, default="", help_text="Short note on the partner network.")
    background = models.TextField(blank=True, default="")
    is_active = models.BooleanField(default=True)
    order = models.PositiveIntegerField(default=0)

    class Meta:
        ordering = ["order", "pk"]
        verbose_name = "Team profile"
        verbose_name_plural = "Team (About page)"

    def __str__(self):
        return self.name

    @property
    def display_photo_url(self):
        if self.photo:
            try:
                return self.photo.url
            except Exception:
                pass
        return self.photo_url


class PartnerProfile(TimeStampedModel):
    """A company in our partner pool. Never shown publicly: only we see entries and matches."""

    STATUS_CHOICES = (
        ("pending", "New: waiting for review"),
        ("approved", "Approved: in the pool"),
        ("introduced", "Introduced to a partner"),
        ("paused", "Paused"),
        ("archived", "Archived"),
    )

    status = models.CharField(max_length=20, choices=STATUS_CHOICES, default="pending", db_index=True)

    company_name = models.CharField(max_length=160)
    website = models.URLField(blank=True, default="")
    country = models.CharField(max_length=80, help_text="Where the company is based.")
    city = models.CharField(max_length=80, blank=True, default="")
    company_type = models.CharField(max_length=20, choices=[c for c in COMPANY_TYPE_CHOICES if c[0]])
    company_size = models.CharField(max_length=20, blank=True, default="")
    sector = models.CharField(max_length=20, choices=[c for c in SECTOR_CHOICES if c[0]])
    products = models.CharField(max_length=300, help_text="Main products or services.")

    offering = models.TextField(help_text="What the company offers a partner.")
    seeking = models.TextField(help_text="What kind of partner the company is looking for.")
    partner_types = models.CharField(max_length=200, blank=True, default="", help_text="Comma-separated partner types sought.")
    target_regions = models.CharField(max_length=200, blank=True, default="", help_text="Comma-separated regions where they look for partners.")

    contact_name = models.CharField(max_length=120)
    contact_role = models.CharField(max_length=100, blank=True, default="")
    email = models.EmailField()
    phone = models.CharField(max_length=40, blank=True, default="")

    consent = models.BooleanField(default=False)
    consent_at = models.DateTimeField(null=True, blank=True)
    language = models.CharField(max_length=5, blank=True, default="en", help_text="Site language used when registering.")
    ip_address = models.GenericIPAddressField(blank=True, null=True)
    user_agent = models.CharField(max_length=255, blank=True, default="")

    internal_notes = models.TextField(blank=True, default="", help_text="Only visible to us.")
    reviewed_at = models.DateTimeField(null=True, blank=True)

    def __str__(self):
        return f"{self.company_name} ({self.country})"

    @property
    def region(self):
        from .partner_pool import region_of
        return region_of(self.country)

    def partner_type_labels(self):
        from .partner_pool import PARTNER_TYPE_CHOICES, split_csv
        d = dict(PARTNER_TYPE_CHOICES)
        return [d.get(v, v) for v in split_csv(self.partner_types)]

    def target_region_labels(self):
        from .partner_pool import TARGET_CHOICES, split_csv
        d = dict(TARGET_CHOICES)
        return [d.get(v, v) for v in split_csv(self.target_regions)]

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Partner Hub company"
        verbose_name_plural = "Partner Hub"


class PageVisit(models.Model):
    """One counted page view (cookieless statistics, see analytics.py). No IP address is stored."""

    day = models.DateField(db_index=True)
    created_at = models.DateTimeField(auto_now_add=True)
    visitor = models.CharField(max_length=16, db_index=True, help_text="Anonymous code that changes every day.")
    path = models.CharField(max_length=200, db_index=True)
    country_code = models.CharField(max_length=2, blank=True, default="")
    country = models.CharField(max_length=60, blank=True, default="", db_index=True)
    source = models.CharField(max_length=40, blank=True, default="")
    referrer_host = models.CharField(max_length=120, blank=True, default="")
    device = models.CharField(max_length=10, blank=True, default="")
    language = models.CharField(max_length=5, blank=True, default="")

    class Meta:
        ordering = ["-created_at"]
        verbose_name = "Visitor statistics"
        verbose_name_plural = "Visitor statistics"
