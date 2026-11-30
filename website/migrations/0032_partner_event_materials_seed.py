"""Owner request 2026-11-30: both partner agreements are signed.

- Azerbaijan Mining Expo: countersigned agency agreement (30 Nov 2026); the organiser allows listing
  now on condition that the page says sales in Germany start on 1 January 2027. Published with that notice.
- ECOWAS Aviana: agreement countersigned (23 Nov 2026), approved promotional materials received (27 Nov 2026).
- Organiser materials added in TradeGate editions: organiser phones, emails, websites, QR codes,
  social media and organiser company names removed; the contact page of the prospectus replaced by ours.
  Images carry our watermark. The prospectus PDF is NOT in this repository (it is public): the owner
  uploads it in admin as "Protected PDF"; it is stored outside the public media folder and visitors get
  it only through a personal, signed, expiring link after leaving their details.

Idempotent: only adds what is missing and never overwrites files or text changed in admin.
Tolerates a read-only media folder (materials are then skipped and can be uploaded in admin).
"""
from pathlib import Path

from django.conf import settings
from django.core.files.base import ContentFile
from django.core.files.storage import FileSystemStorage, default_storage
from django.db import migrations

SEED = Path(__file__).resolve().parent.parent / "seed" / "trade-fairs" / "materials"

AME = "azerbaijan-mining-expo-2027"
AVIANA = "ecowas-aviana-expo-2027"
AME_NOTICE = (
    "Sales activities for companies based in Germany start on 1 January 2027. "
    "Companies from other countries can book now."
)

MATERIALS = {
    AME: [
        ("Event overview", "image", "ame-cover.webp"),
        ("The exhibition in numbers", "image", "ame-in-numbers.webp"),
        ("Exhibition packages and prices", "image", "ame-exhibition-packages.webp"),
        ("What each package includes", "image", "ame-package-inclusions.webp"),
        ("Sponsorship and branding prices", "image", "ame-sponsorship-branding.webp"),
        ("Floor plan: Hall 1 and Hall 2", "floor_plan", "ame-floor-plan-1.webp"),
        ("Floor plan: open space area", "floor_plan", "ame-floor-plan-2.webp"),
    ],
    AVIANA: [
        ("Official event flyer 2027", "image", "aviana-flyer.webp"),
        ("Floor plan: Halls B and C", "floor_plan", "aviana-floor-plan-1.webp"),
        ("Floor plan: Gallery and Hall E", "floor_plan", "aviana-floor-plan-2.webp"),
    ],
}
BANNERS = {AME: "ame-banner.webp", AVIANA: "aviana-banner.webp"}


def _store(folder, filename, storage=None):
    storage = storage or default_storage
    source = SEED / filename
    if not source.exists():
        return None
    name = f"{folder}/{filename}"
    try:
        if not storage.exists(name):
            name = storage.save(name, ContentFile(source.read_bytes()))
        return name
    except OSError:
        return None


def forwards(apps, schema_editor):
    TradeFair = apps.get_model("website", "TradeFair")
    Material = apps.get_model("website", "TradeFairMaterial")
    for slug, items in MATERIALS.items():
        fair = TradeFair.objects.filter(slug=slug, kind="represented").first()
        if not fair:
            continue
        fair.materials_permission = True
        fair.is_published = True
        fair.official_url = ""
        if slug == AME and not fair.booking_notice:
            fair.booking_notice = AME_NOTICE
        if not fair.cover_image:
            name = _store("trade-fairs/covers", BANNERS[slug])
            if name:
                fair.cover_image = name
        fair.save()
        private = FileSystemStorage(location=settings.PRIVATE_MEDIA_ROOT)
        for order, (title, kind, filename) in enumerate(items):
            if Material.objects.filter(fair=fair, title=title).exists():
                continue
            if kind == "document":
                name = _store("partner-documents", filename, private)
                fields = {"private_file": name}
            else:
                name = _store("trade-fairs/materials", filename)
                fields = {"file": name}
            if name:
                Material.objects.create(
                    fair=fair, title=title, kind=kind, contacts_removed=True, is_public=True, order=order, **fields
                )


class Migration(migrations.Migration):
    dependencies = [("website", "0031_partner_event_materials")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
