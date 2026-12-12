"""
tarama_raporu — tarama bütçesi nereye gidiyor? SALT-OKUNUR rapor (CrawlHit; kaynak: /api/t/crawl/).

    manage.py tarama_raporu                     # dbs, son 7 gün, Google
    manage.py tarama_raporu --days 28 --grup hepsi --ilk 40

"Boşa giden" = 200 dönmeyen sayfa istekleri (301 / 404 / 410 / 5xx) + sorgu dizgili adresler + statik dosyalar.
Cloudflare'in önbellekten verdiği dosyalar sunucuya ulaşmadığı için burada görünmez; toplam istek için Search Console
→ Ayarlar → Tarama istatistikleri esas alınır.
"""
from collections import Counter
from datetime import timedelta

from django.core.management.base import BaseCommand
from django.utils import timezone

from apps.tracking.models import CrawlHit


def bolum(yol: str) -> str:
    """Yolun ilk parçası ('/' = ana sayfa); dil öneki varsa 'en/…' gibi iki parça."""
    parca = [p for p in yol.split("?")[0].split("/") if p]
    if not parca:
        return "/"
    if len(parca[0]) == 2 and len(parca) > 1:
        return f"/{parca[0]}/{parca[1]}/"
    return f"/{parca[0]}/" if len(parca) > 1 or "." not in parca[0] else f"/{parca[0]}"


class Command(BaseCommand):
    help = "Tarama bütçesi raporu (salt okunur)"

    def add_arguments(self, parser):
        parser.add_argument("--site", default="dbs")
        parser.add_argument("--days", type=int, default=7)
        parser.add_argument("--grup", default="google", help="google / bing / yz / seo / hepsi")
        parser.add_argument("--ilk", type=int, default=25)

    def handle(self, *args, **o):
        yaz = self.stdout.write
        bugun = timezone.localdate()
        bas = bugun - timedelta(days=o["days"] - 1)
        tum = list(CrawlHit.objects.filter(site=o["site"], day__gte=bas)
                   .values("day", "bot", "group", "verified", "status", "kind", "path", "hits", "ms_total"))
        yaz(f"== Tarama bütçesi · {o['site']} · {bas} → {bugun} ({o['days']} gün) · {sum(r['hits'] for r in tum)} bot isteği")
        if not tum:
            yaz("Kayıt yok.")
            return
        gruplar = Counter()
        for r in tum:
            gruplar[(r["group"], r["bot"], r["verified"])] += r["hits"]
        yaz("\n-- Bot ailesi (doğrulama: y = IP doğrulandı, n = sahte, - = liste yok)")
        for (g, b, v), n in gruplar.most_common():
            yaz(f"{n:7d}  {g:7s} {b:20s} {v}")

        secili = [r for r in tum if o["grup"] == "hepsi" or r["group"] == o["grup"]]
        if o["grup"] in ("google", "bing"):
            secili = [r for r in secili if r["verified"] != "n"]   # sahte olanlar bütçe değil
        toplam = sum(r["hits"] for r in secili) or 1
        yaz(f"\n== Seçili grup: {o['grup']} · {toplam} istek")

        def dok(baslik, sayac, ilk=None):
            yaz(f"\n-- {baslik}")
            for k, n in sayac.most_common(ilk):
                yaz(f"{n:7d}  %{100 * n / toplam:5.1f}  {k}")

        gun, durum, tur_, bol, yollar, bosa, sorgulu = Counter(), Counter(), Counter(), Counter(), Counter(), Counter(), Counter()
        ms = Counter()
        for r in secili:
            n = r["hits"]
            gun[str(r["day"])] += n
            durum[r["status"]] += n
            tur_[r["kind"]] += n
            ms[r["kind"]] += r["ms_total"]
            if r["kind"] == "sayfa":
                bol[f"{bolum(r['path'])}  [{r['status']}]"] += n
                yollar[f"{r['status']} {r['path']}"] += n
                if r["status"] != 200:
                    bosa[f"{r['status']} {r['path']}"] += n
                if "?" in r["path"]:
                    sorgulu[r["path"]] += n
        yaz("\n-- Günlük")
        for g in sorted(gun):
            yaz(f"{gun[g]:7d}  {g}")
        dok("Durum kodu", durum)
        dok("Tür", tur_)
        yaz("\n-- Ortalama sunucu yanıt süresi (ms)")
        for k, n in tur_.most_common():
            yaz(f"{round(ms[k] / n):7d}  {k}")
        dok("Bölüm [durum] (yalnız sayfalar)", bol, o["ilk"])
        dok("En çok taranan sayfalar", yollar, o["ilk"])
        sayfa = sum(n for k, n in tur_.items() if k == "sayfa") or 1
        bosa_top = sum(bosa.values())
        yaz(f"\n== Boşa giden sayfa isteği (200 dışı): {bosa_top} / {sayfa} = %{100 * bosa_top / sayfa:.1f}")
        dok("200 dönmeyen adresler", bosa, o["ilk"])
        if sorgulu:
            dok("Sorgu dizgili adresler", sorgulu, o["ilk"])
        tekil = {r["path"] for r in secili if r["kind"] == "sayfa" and r["status"] == 200}
        yaz(f"\n== Taranan farklı 200 sayfa: {len(tekil)}")
