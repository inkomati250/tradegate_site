"""Impressum: add the Wirtschafts-Identifikationsnummer (W-IdNr.).

BZSt letter of 29 Oct 2026 assigned DE466155370-00001. TradeGate is a Kleinunternehmer (no
USt-IdNr.), so § 5 Abs. 1 Nr. 6 DDG requires the W-IdNr. in the Impressum.

The line is inserted directly after the existing small-business VAT sentence (German and
English part). Nothing else in the page changes. Safe to re-run: skipped when the number is
already in the text; if a sentence is not found, that part is left alone.
"""
import re

from django.db import migrations

NUMBER = "DE466155370-00001"

DE_ANCHOR = r"Als Kleinunternehmer im Sinne von § 19 UStG wird keine Umsatzsteuer berechnet\."
DE_BLOCK = "Wirtschafts-Identifikationsnummer (§ 139c AO):\n" + NUMBER

EN_ANCHOR = r"no VAT is charged\."
EN_BLOCK = "Business identification number (Wirtschafts-Identifikationsnummer, § 139c AO):\n" + NUMBER


def add_business_id(content):
    if "DE466155370" in content:
        return content
    nl = "\r\n" if "\r\n" in content else "\n"
    for anchor, block in ((DE_ANCHOR, DE_BLOCK), (EN_ANCHOR, EN_BLOCK)):
        insert = nl + nl + block.replace("\n", nl)
        content = re.sub(anchor, lambda m: m.group(0) + insert, content, count=1)
    return content


def forwards(apps, schema_editor):
    LegalPage = apps.get_model("website", "LegalPage")
    for page in LegalPage.objects.filter(key="impressum"):
        new = add_business_id(page.content)
        if new != page.content:
            page.content = new
            page.save(update_fields=["content", "updated_at"])


class Migration(migrations.Migration):
    dependencies = [("website", "0034_partner_events_seo_seed")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
