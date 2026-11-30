"""Adds the partner-event materials texts to website/locale/{de,fr,pt,es}.json.

Run from the repository root: python scripts/i18n_partner_materials.py
Existing translations are never overwritten.
"""
import json
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
LOCALES = ["de", "fr", "pt", "es"]

# English: (German, French, Portuguese, Spanish)
T = {
    "Event materials": ("Unterlagen zur Messe", "Documents de l’événement", "Materiais do evento", "Materiales del evento"),
    "Brochure, prices and floor plan": ("Broschüre, Preise und Hallenplan", "Brochure, tarifs et plan", "Brochura, preços e planta", "Folleto, precios y plano"),
    "Official material from the organiser, shared with permission. Click an image to open it full size.": (
        "Offizielle Unterlagen des Veranstalters, mit Genehmigung veröffentlicht. Klicken Sie auf ein Bild, um es in voller Größe zu öffnen.",
        "Documents officiels de l’organisateur, publiés avec son accord. Cliquez sur une image pour l’ouvrir en grand.",
        "Material oficial do organizador, partilhado com autorização. Clique numa imagem para a abrir em tamanho real.",
        "Material oficial del organizador, compartido con su permiso. Haga clic en una imagen para abrirla a tamaño completo."),
    "Floor plan": ("Hallenplan", "Plan du salon", "Planta", "Plano"),
    "Stand availability changes daily. Tell us your preferred size and area and we check what is free.": (
        "Die Verfügbarkeit der Stände ändert sich täglich. Nennen Sie uns Ihre Wunschgröße und den Bereich, und wir prüfen, was frei ist.",
        "La disponibilité des stands change chaque jour. Indiquez-nous la taille et la zone souhaitées et nous vérifions ce qui est libre.",
        "A disponibilidade de stands muda todos os dias. Diga-nos o tamanho e a zona preferidos e verificamos o que está livre.",
        "La disponibilidad de stands cambia a diario. Díganos el tamaño y la zona que prefiere y comprobamos qué está libre."),
    "Application form and exhibitor contract:": ("Anmeldeformular und Ausstellervertrag:", "Formulaire d’inscription et contrat exposant :", "Formulário de inscrição e contrato de expositor:", "Formulario de inscripción y contrato de expositor:"),
    "we send them to you, help you fill them in and submit them to the organiser for you.": (
        "Wir senden sie Ihnen zu, helfen beim Ausfüllen und reichen sie für Sie beim Veranstalter ein.",
        "nous vous les envoyons, vous aidons à les remplir et les transmettons pour vous à l’organisateur.",
        "enviamos-lhos, ajudamos a preenchê-los e entregamo-los ao organizador por si.",
        "se los enviamos, le ayudamos a rellenarlos y los presentamos al organizador por usted."),
    "Request the documents →": ("Unterlagen anfordern →", "Demander les documents →", "Pedir os documentos →", "Solicitar los documentos →"),
    "Sales activities for companies based in Germany start on 1 January 2027. Companies from other countries can book now.": (
        "Der Verkauf an Unternehmen mit Sitz in Deutschland beginnt am 1. Januar 2027. Unternehmen aus anderen Ländern können schon jetzt buchen.",
        "Les ventes aux entreprises établies en Allemagne débutent le 1er janvier 2027. Les entreprises d’autres pays peuvent réserver dès maintenant.",
        "As vendas a empresas sediadas na Alemanha começam a 1 de janeiro de 2027. Empresas de outros países podem reservar já.",
        "Las ventas a empresas con sede en Alemania comienzan el 1 de enero de 2027. Las empresas de otros países pueden reservar ya."),
    "Exhibitor prospectus 2027 (PDF, 20 pages)": ("Ausstellerprospekt 2027 (PDF, 20 Seiten)", "Brochure exposants 2027 (PDF, 20 pages)", "Prospeto para expositores 2027 (PDF, 20 páginas)", "Folleto para expositores 2027 (PDF, 20 páginas)"),
    "Event overview": ("Überblick", "Aperçu", "Visão geral", "Resumen"),
    "The exhibition in numbers": ("Die Messe in Zahlen", "Le salon en chiffres", "A feira em números", "La feria en cifras"),
    "Exhibition packages and prices": ("Standpakete und Preise", "Formules de stand et tarifs", "Pacotes de stand e preços", "Paquetes de stand y precios"),
    "What each package includes": ("Leistungen der Pakete im Vergleich", "Contenu de chaque formule", "O que inclui cada pacote", "Qué incluye cada paquete"),
    "Sponsorship and branding prices": ("Preise für Sponsoring und Branding", "Tarifs sponsoring et visibilité", "Preços de patrocínio e branding", "Precios de patrocinio y branding"),
    "Floor plan: Hall 1 and Hall 2": ("Hallenplan: Halle 1 und Halle 2", "Plan : halls 1 et 2", "Planta: pavilhões 1 e 2", "Plano: pabellones 1 y 2"),
    "Floor plan: open space area": ("Hallenplan: Freigelände", "Plan : espace extérieur", "Planta: área exterior", "Plano: área exterior"),
    "Official event flyer 2027": ("Offizieller Messeflyer 2027", "Flyer officiel 2027", "Folheto oficial 2027", "Folleto oficial 2027"),
    "Floor plan: Halls B and C": ("Hallenplan: Hallen B und C", "Plan : halls B et C", "Planta: pavilhões B e C", "Plano: pabellones B y C"),
    "Floor plan: Gallery and Hall E": ("Hallenplan: Galerie und Halle E", "Plan : galerie et hall E", "Planta: galeria e pavilhão E", "Plano: galería y pabellón E"),
}


def main():
    for i, lang in enumerate(LOCALES):
        path = ROOT / "website" / "locale" / f"{lang}.json"
        data = json.loads(path.read_text(encoding="utf-8"))
        added = 0
        for en, tr in T.items():
            key = " ".join(en.split())
            if key not in data:
                data[key] = tr[i]
                added += 1
        path.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        print(lang, "added", added)


if __name__ == "__main__":
    main()
