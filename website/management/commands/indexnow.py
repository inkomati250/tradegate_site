"""Tell IndexNow search engines (Bing, Yandex, Seznam, Naver) about our key pages after a deploy.

Run by scripts/deploy_manage.sh. Never fails a deploy: network problems are only printed.
Google does not use IndexNow; for Google use Search Console ("Request indexing") and the sitemap.
"""
import json
import urllib.request
from urllib.parse import urlparse

from django.conf import settings
from django.core.management.base import BaseCommand
from django.urls import reverse

from website import i18n
from website.models import TradeFair


class Command(BaseCommand):
    help = "Submit the homepage, trade fair calendar and partner event pages (all languages) to IndexNow."

    def add_arguments(self, parser):
        parser.add_argument("--dry-run", action="store_true")

    def handle(self, *args, **opts):
        base = (getattr(settings, "SITE_URL", "") or "https://www.tradegateconsultants.com").rstrip("/")
        host = urlparse(base).netloc
        key = getattr(settings, "INDEXNOW_KEY", "")
        if not key or not host or host.startswith(("127.", "localhost")):
            self.stdout.write("IndexNow: skipped (no key or no public site URL)")
            return
        paths = [reverse("home"), reverse("trade_fairs")]
        paths += [reverse("trade_fair_detail", kwargs={"slug": f.slug})
                  for f in TradeFair.objects.filter(is_published=True, kind="represented")]
        urls = []
        for p in paths:
            urls.append(base + p)
            urls += [f"{base}{p}?lang={code}" for code in i18n.LANGS if code != i18n.DEFAULT]
        payload = {"host": host, "key": key, "keyLocation": f"{base}/{key}.txt", "urlList": urls}
        if opts["dry_run"]:
            self.stdout.write(json.dumps(payload, indent=1))
            return
        req = urllib.request.Request("https://api.indexnow.org/indexnow", data=json.dumps(payload).encode(),
                                     headers={"Content-Type": "application/json; charset=utf-8"}, method="POST")
        try:
            with urllib.request.urlopen(req, timeout=20) as resp:
                self.stdout.write(f"IndexNow: {len(urls)} URLs submitted (HTTP {resp.status})")
        except Exception as exc:  # never block a deploy
            self.stdout.write(f"IndexNow: not submitted ({exc})")
