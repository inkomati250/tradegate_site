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
    # 2026-11-30 round 2: tabs, image viewer, protected brochure request
    "Overview": ("Überblick", "Aperçu", "Visão geral", "Resumen"),
    "Packages and prices": ("Pakete und Preise", "Formules et tarifs", "Pacotes e preços", "Paquetes y precios"),
    "Brochure and floor plan": ("Broschüre und Hallenplan", "Brochure et plan", "Brochura e planta", "Folleto y plano"),
    "Click the price list to open it full size.": ("Klicken Sie auf die Preisliste, um sie in voller Größe zu öffnen.", "Cliquez sur la liste de prix pour l’ouvrir en grand.", "Clique na lista de preços para a abrir em tamanho real.", "Haga clic en la lista de precios para abrirla a tamaño completo."),
    "We confirm availability and the final price before you book.": ("Vor der Buchung bestätigen wir Verfügbarkeit und Endpreis.", "Nous confirmons la disponibilité et le prix final avant votre réservation.", "Confirmamos a disponibilidade e o preço final antes da reserva.", "Confirmamos la disponibilidad y el precio final antes de que reserve."),
    "Organiser's 2027 prices for international exhibitors, in US dollars. Our fee is paid by the organiser, so booking through us does not add to your price.": (
        "Preise des Veranstalters 2027 für internationale Aussteller, in US-Dollar. Unser Honorar zahlt der Veranstalter, eine Buchung über uns kostet Sie also nichts extra.",
        "Tarifs 2027 de l’organisateur pour les exposants internationaux, en dollars US. Notre commission est payée par l’organisateur : réserver via nous ne vous coûte rien de plus.",
        "Preços do organizador para 2027 para expositores internacionais, em dólares americanos. A nossa comissão é paga pelo organizador, por isso reservar connosco não aumenta o seu preço.",
        "Precios del organizador para 2027 para expositores internacionales, en dólares estadounidenses. Nuestra comisión la paga el organizador, así que reservar con nosotros no aumenta su precio."),
    "Organiser's 2027 prices in euros, before any applicable taxes. Our fee is paid by the organiser, so booking through us does not add to your price.": (
        "Preise des Veranstalters 2027 in Euro, zuzüglich eventuell anfallender Steuern. Unser Honorar zahlt der Veranstalter, eine Buchung über uns kostet Sie also nichts extra.",
        "Tarifs 2027 de l’organisateur en euros, hors taxes éventuelles. Notre commission est payée par l’organisateur : réserver via nous ne vous coûte rien de plus.",
        "Preços do organizador para 2027 em euros, antes de eventuais impostos. A nossa comissão é paga pelo organizador, por isso reservar connosco não aumenta o seu preço.",
        "Precios del organizador para 2027 en euros, antes de los impuestos aplicables. Nuestra comisión la paga el organizador, así que reservar con nosotros no aumenta su precio."),
    "Get the full brochure and application form →": ("Vollständige Broschüre und Anmeldeformular erhalten →", "Recevoir la brochure complète et le formulaire →", "Receber a brochura completa e o formulário →", "Recibir el folleto completo y el formulario →"),
    "Exhibitor brochure (PDF): request it here →": ("Ausstellerbroschüre (PDF): hier anfordern →", "Brochure exposants (PDF) : la demander ici →", "Brochura para expositores (PDF): peça aqui →", "Folleto para expositores (PDF): solicítelo aquí →"),
    "Official material from the organiser, shared with permission. Click the image to view it full screen.": (
        "Offizielle Unterlagen des Veranstalters, mit Genehmigung veröffentlicht. Klicken Sie auf das Bild für die Vollbildansicht.",
        "Documents officiels de l’organisateur, publiés avec son accord. Cliquez sur l’image pour l’afficher en plein écran.",
        "Material oficial do organizador, partilhado com autorização. Clique na imagem para a ver em ecrã inteiro.",
        "Material oficial del organizador, compartido con su permiso. Haga clic en la imagen para verla a pantalla completa."),
    "View full screen": ("Vollbild anzeigen", "Afficher en plein écran", "Ver em ecrã inteiro", "Ver a pantalla completa"),
    "Previous image": ("Vorheriges Bild", "Image précédente", "Imagem anterior", "Imagen anterior"),
    "Next image": ("Nächstes Bild", "Image suivante", "Imagem seguinte", "Imagen siguiente"),
    "Full brochure (PDF)": ("Vollständige Broschüre (PDF)", "Brochure complète (PDF)", "Brochura completa (PDF)", "Folleto completo (PDF)"),
    "Brochure and price list": ("Broschüre und Preisliste", "Brochure et liste de prix", "Brochura e lista de preços", "Folleto y lista de precios"),
    "We send it to you by personal link, together with current stand availability.": ("Wir senden sie Ihnen per persönlichem Link, zusammen mit der aktuellen Standverfügbarkeit.", "Nous vous l’envoyons par lien personnel, avec la disponibilité actuelle des stands.", "Enviamo-la por link pessoal, com a disponibilidade atual de stands.", "Se lo enviamos por enlace personal, junto con la disponibilidad actual de stands."),
    "Get the brochure →": ("Broschüre erhalten →", "Recevoir la brochure →", "Receber a brochura →", "Recibir el folleto →"),
    "Application form and exhibitor contract": ("Anmeldeformular und Ausstellervertrag", "Formulaire d’inscription et contrat exposant", "Formulário de inscrição e contrato de expositor", "Formulario de inscripción y contrato de expositor"),
    "We send them to you, help you fill them in and submit them to the organiser for you.": ("Wir senden sie Ihnen zu, helfen beim Ausfüllen und reichen sie für Sie beim Veranstalter ein.", "Nous vous les envoyons, vous aidons à les remplir et les transmettons pour vous à l’organisateur.", "Enviamo-los, ajudamos a preenchê-los e entregamo-los ao organizador por si.", "Se los enviamos, le ayudamos a rellenarlos y los presentamos al organizador por usted."),
    "Thank you": ("Vielen Dank", "Merci", "Obrigado", "Gracias"),
    "We have emailed you a personal download link. Please also check your spam folder. We will be in touch about stands and availability.": (
        "Wir haben Ihnen einen persönlichen Download-Link gesendet. Bitte prüfen Sie auch Ihren Spam-Ordner. Wir melden uns zu Ständen und Verfügbarkeit.",
        "Nous vous avons envoyé un lien de téléchargement personnel. Vérifiez aussi vos spams. Nous reviendrons vers vous au sujet des stands et des disponibilités.",
        "Enviámos-lhe um link pessoal de download. Verifique também a pasta de spam. Entraremos em contacto sobre stands e disponibilidade.",
        "Le hemos enviado un enlace de descarga personal. Revise también la carpeta de spam. Nos pondremos en contacto sobre stands y disponibilidad."),
    "We have your request and will send you the brochure, prices and application form personally within one working day.": (
        "Wir haben Ihre Anfrage erhalten und senden Ihnen Broschüre, Preise und Anmeldeformular innerhalb eines Werktages persönlich zu.",
        "Nous avons bien reçu votre demande et vous enverrons personnellement la brochure, les tarifs et le formulaire sous un jour ouvré.",
        "Recebemos o seu pedido e enviaremos pessoalmente a brochura, os preços e o formulário no prazo de um dia útil.",
        "Hemos recibido su solicitud y le enviaremos personalmente el folleto, los precios y el formulario en un día laborable."),
    "Ask about a stand now →": ("Jetzt nach einem Stand fragen →", "Demander un stand maintenant →", "Pedir um stand agora →", "Preguntar por un stand ahora →"),
    "Ask us about stands, packages and availability.": ("Fragen Sie uns nach Ständen, Paketen und Verfügbarkeit.", "Interrogez-nous sur les stands, formules et disponibilités.", "Pergunte-nos sobre stands, pacotes e disponibilidade.", "Pregúntenos por stands, paquetes y disponibilidad."),
    "Free information pack": ("Kostenloses Infopaket", "Dossier d’information gratuit", "Pacote de informação gratuito", "Paquete informativo gratuito"),
    "Get the full brochure": ("Vollständige Broschüre erhalten", "Recevoir la brochure complète", "Receber a brochura completa", "Recibir el folleto completo"),
    "Brochure, floor plan and prices, sent to your inbox.": ("Broschüre, Hallenplan und Preise direkt in Ihr Postfach.", "Brochure, plan et tarifs, directement dans votre boîte mail.", "Brochura, planta e preços, enviados para o seu e-mail.", "Folleto, plano y precios, directamente en su correo."),
    "Booking through us does not add to your price.": ("Eine Buchung über uns kostet Sie nichts extra.", "Réserver via nous ne vous coûte rien de plus.", "Reservar connosco não aumenta o seu preço.", "Reservar con nosotros no aumenta su precio."),
    "Country where your company is based": ("Land, in dem Ihr Unternehmen sitzt", "Pays où votre entreprise est établie", "País onde a sua empresa está sediada", "País donde tiene su sede la empresa"),
    "What are you interested in?": ("Wofür interessieren Sie sich?", "Qu’est-ce qui vous intéresse ?", "Em que está interessado?", "¿Qué le interesa?"),
    "Select": ("Bitte wählen", "Choisir", "Selecionar", "Seleccionar"),
    "Not sure yet": ("Noch unklar", "Pas encore décidé", "Ainda não sei", "Aún no lo sé"),
    "Small stand (9–12 m²)": ("Kleiner Stand (9–12 m²)", "Petit stand (9–12 m²)", "Stand pequeno (9–12 m²)", "Stand pequeño (9–12 m²)"),
    "Medium stand (18–36 m²)": ("Mittlerer Stand (18–36 m²)", "Stand moyen (18–36 m²)", "Stand médio (18–36 m²)", "Stand mediano (18–36 m²)"),
    "Large stand or space only (36 m² and more)": ("Großer Stand oder reine Fläche (ab 36 m²)", "Grand stand ou surface nue (36 m² et plus)", "Stand grande ou só espaço (36 m² ou mais)", "Stand grande o solo espacio (36 m² o más)"),
    "Sponsorship or branding": ("Sponsoring oder Branding", "Sponsoring ou visibilité", "Patrocínio ou branding", "Patrocinio o branding"),
    "Visiting only": ("Nur Besuch", "Visite uniquement", "Apenas visitar", "Solo visitar"),
    "I agree that TradeGate Consultants stores these details and contacts me about this event. The brochure is for my company's own use.": (
        "Ich bin einverstanden, dass TradeGate Consultants diese Angaben speichert und mich zu dieser Messe kontaktiert. Die Broschüre ist für die eigene Nutzung meines Unternehmens bestimmt.",
        "J’accepte que TradeGate Consultants conserve ces informations et me contacte au sujet de cet événement. La brochure est destinée à l’usage interne de mon entreprise.",
        "Concordo que a TradeGate Consultants guarde estes dados e me contacte sobre este evento. A brochura destina-se ao uso interno da minha empresa.",
        "Acepto que TradeGate Consultants guarde estos datos y me contacte sobre este evento. El folleto es para uso interno de mi empresa."),
    "Please agree so that we can send you the brochure.": ("Bitte stimmen Sie zu, damit wir Ihnen die Broschüre senden können.", "Veuillez accepter afin que nous puissions vous envoyer la brochure.", "Concorde para que possamos enviar-lhe a brochura.", "Acepte para que podamos enviarle el folleto."),
    "Please enter your name.": ("Bitte geben Sie Ihren Namen ein.", "Veuillez indiquer votre nom.", "Indique o seu nome.", "Indique su nombre."),
    "Please choose what you are interested in.": ("Bitte wählen Sie aus, wofür Sie sich interessieren.", "Veuillez choisir ce qui vous intéresse.", "Escolha o que lhe interessa.", "Elija lo que le interesa."),
    "Send me the brochure →": ("Broschüre zusenden →", "Recevoir la brochure →", "Enviar-me a brochura →", "Enviarme el folleto →"),
    "No newsletter. Your details stay with us.": ("Kein Newsletter. Ihre Daten bleiben bei uns.", "Pas de newsletter. Vos données restent chez nous.", "Sem newsletter. Os seus dados ficam connosco.", "Sin boletín. Sus datos se quedan con nosotros."),
    "Personal download link": ("Persönlicher Download-Link", "Lien de téléchargement personnel", "Link pessoal de download", "Enlace de descarga personal"),
    "This link has expired": ("Dieser Link ist abgelaufen", "Ce lien a expiré", "Este link expirou", "Este enlace ha caducado"),
    "Brochure links are personal and valid for a limited time. Request a new link in a few seconds, or write to us and we send it to you directly.": (
        "Broschüren-Links sind persönlich und nur begrenzt gültig. Fordern Sie in wenigen Sekunden einen neuen Link an oder schreiben Sie uns, dann senden wir ihn direkt.",
        "Les liens de brochure sont personnels et valables pour une durée limitée. Demandez un nouveau lien en quelques secondes, ou écrivez-nous et nous vous l’envoyons directement.",
        "Os links das brochuras são pessoais e válidos por tempo limitado. Peça um novo link em segundos, ou escreva-nos e enviamo-lo diretamente.",
        "Los enlaces de folletos son personales y válidos durante un tiempo limitado. Solicite un nuevo enlace en segundos, o escríbanos y se lo enviamos directamente."),
    "Request a new link →": ("Neuen Link anfordern →", "Demander un nouveau lien →", "Pedir um novo link →", "Solicitar un nuevo enlace →"),
    "Download link expired": ("Download-Link abgelaufen", "Lien de téléchargement expiré", "Link de download expirado", "Enlace de descarga caducado"),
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
