"""SEO for the two partner events (owner request 2026-11-30): titles and descriptions with the words
exhibitors search for, and questions and answers shown on the page and given to Google as FAQ data.
Only fills empty fields, so later edits in admin are kept. Facts from the organisers' 2027 materials."""
from django.db import migrations

DATA = {
    "azerbaijan-mining-expo-2027": dict(
        seo_title="Exhibit at Azerbaijan Mining Expo 2027: Stand Prices & Booking",
        seo_description=(
            "Book a stand at Azerbaijan Mining Expo 2027, 8–10 September, Baku Expo Center. Stands from €480 per m², "
            "floor plan, brochure and personal booking support."
        ),
        faq_text="\n".join([
            "When and where is Azerbaijan Mining Expo 2027? | 8–10 September 2027 at Baku Expo Center in Baku, Azerbaijan: three days of exhibition, conference programme and B2B meetings for mining, heavy equipment and mineral processing.",
            "How much does a stand cost at Azerbaijan Mining Expo 2027? | Space only costs €480 per m² indoors and €195 per m² outdoors. Built stands cost €540 (standard), €660 (premium) and €795 (show-ready) per m², each plus a €495 administration fee. Sponsorship and branding start at €1,250. These are the organiser's prices; booking through TradeGate does not add to them.",
            "How do I book a stand at Azerbaijan Mining Expo 2027? | Request the brochure or ask about a stand on this page. We check availability, explain the options, send you the application form and exhibitor contract and submit them to the organiser for you.",
            "Can companies from Germany exhibit at Azerbaijan Mining Expo 2027? | Yes. Sales activities for companies based in Germany start on 1 January 2027. Until then we are happy to answer your questions and prepare your participation. Companies from other countries can book now.",
            "Who should exhibit at Azerbaijan Mining Expo 2027? | Makers of mining machinery and heavy equipment, suppliers for drilling, crushing and mineral processing, automation and mine safety providers, and engineering companies that want to reach Azerbaijan's 2027–2030 mining programme and buyers from the Caspian region.",
        ]),
    ),
    "ecowas-aviana-expo-2027": dict(
        seo_title="Exhibit at ECOWAS Aviana Expo 2027: Stand Prices & Booking",
        seo_description=(
            "Book a stand at ECOWAS Aviana West Africa International Expo 2027, 22–24 June, Ibadan, Nigeria: poultry, "
            "feed, livestock, AgriTech. Stands from US$ 2,650."
        ),
        faq_text="\n".join([
            "When and where is ECOWAS Aviana Expo 2027? | 22–24 June 2027 at the International Conference Centre of the University of Ibadan in Ibadan, Nigeria. 2027 is the 11th edition of the expo.",
            "How much does a stand cost at ECOWAS Aviana Expo 2027? | International exhibitors pay US$ 2,650 for a 9 m² built-up stand, US$ 3,600 for 12 m² and US$ 5,300 for 18 m² in Halls B, C, E and the Gallery (Hall A costs slightly more). Sponsorship packages cost US$ 9,500 to 18,500. These are the organiser's prices; booking through TradeGate does not add to them.",
            "Which sectors exhibit at ECOWAS Aviana Expo? | Poultry, livestock, animal feed, dairy, aquaculture, agricultural machinery, AgriTech, food processing, seeds and fertiliser, and veterinary products.",
            "How do I book a stand at ECOWAS Aviana Expo 2027? | Request the brochure or ask about a stand on this page. We check availability, explain the options, send you the application form and exhibitor contract and submit them to the organiser for you.",
            "Why exhibit at ECOWAS Aviana Expo? | Nigeria is the largest agricultural market in West Africa. The expo brings producers, buyers, distributors and agencies from across the ECOWAS region to one place: a fast way to find importers and distributors in Nigeria and West Africa.",
        ]),
    ),
}


def forwards(apps, schema_editor):
    TradeFair = apps.get_model("website", "TradeFair")
    for slug, fields in DATA.items():
        fair = TradeFair.objects.filter(slug=slug).first()
        if not fair:
            continue
        changed = False
        for key, value in fields.items():
            if not getattr(fair, key):
                setattr(fair, key, value)
                changed = True
        if changed:
            fair.save()


class Migration(migrations.Migration):
    dependencies = [("website", "0033_tradefair_seo_fields")]
    operations = [migrations.RunPython(forwards, migrations.RunPython.noop)]
