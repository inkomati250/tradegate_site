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
    # 2026-11-30 round 3: SEO titles, descriptions, questions and answers (partner events)
    "Exhibiting": ("Ausstellen", "Exposer", "Expor", "Exponer"),
    "Questions and answers": ("Fragen und Antworten", "Questions et réponses", "Perguntas e respostas", "Preguntas y respuestas"),
    "Exhibit at Azerbaijan Mining Expo 2027: Stand Prices & Booking": (
        "Aussteller auf der Azerbaijan Mining Expo 2027: Standpreise & Buchung",
        "Exposer à Azerbaijan Mining Expo 2027 : prix des stands et réservation",
        "Expor na Azerbaijan Mining Expo 2027: preços de stand e reserva",
        "Exponer en Azerbaijan Mining Expo 2027: precios de stand y reserva"),
    "Book a stand at Azerbaijan Mining Expo 2027, 8–10 September, Baku Expo Center. Stands from €480 per m², floor plan, brochure and personal booking support.": (
        "Stand auf der Azerbaijan Mining Expo 2027 buchen, 8.–10. September, Baku Expo Center. Stände ab 480 € pro m², Hallenplan, Broschüre und persönliche Buchungshilfe.",
        "Réservez un stand à Azerbaijan Mining Expo 2027, 8–10 septembre, Baku Expo Center. Stands à partir de 480 € le m², plan, brochure et accompagnement personnel.",
        "Reserve um stand na Azerbaijan Mining Expo 2027, 8–10 de setembro, Baku Expo Center. Stands a partir de 480 € por m², planta, brochura e apoio pessoal à reserva.",
        "Reserve un stand en Azerbaijan Mining Expo 2027, 8–10 de septiembre, Baku Expo Center. Stands desde 480 € por m², plano, folleto y apoyo personal en la reserva."),
    "Exhibit at ECOWAS Aviana Expo 2027: Stand Prices & Booking": (
        "Aussteller auf der ECOWAS Aviana Expo 2027: Standpreise & Buchung",
        "Exposer à ECOWAS Aviana Expo 2027 : prix des stands et réservation",
        "Expor na ECOWAS Aviana Expo 2027: preços de stand e reserva",
        "Exponer en ECOWAS Aviana Expo 2027: precios de stand y reserva"),
    "Book a stand at ECOWAS Aviana West Africa International Expo 2027, 22–24 June, Ibadan, Nigeria: poultry, feed, livestock, AgriTech. Stands from US$ 2,650.": (
        "Stand auf der ECOWAS Aviana West Africa International Expo 2027 buchen, 22.–24. Juni, Ibadan, Nigeria: Geflügel, Futtermittel, Tierhaltung, AgriTech. Stände ab 2.650 US$.",
        "Réservez un stand à ECOWAS Aviana West Africa International Expo 2027, 22–24 juin, Ibadan, Nigeria : volaille, alimentation animale, élevage, AgriTech. Stands dès 2 650 US$.",
        "Reserve um stand na ECOWAS Aviana West Africa International Expo 2027, 22–24 de junho, Ibadan, Nigéria: avicultura, rações, pecuária, AgriTech. Stands desde 2.650 US$.",
        "Reserve un stand en ECOWAS Aviana West Africa International Expo 2027, 22–24 de junio, Ibadan, Nigeria: avicultura, piensos, ganadería, AgriTech. Stands desde 2.650 US$."),
    "When and where is Azerbaijan Mining Expo 2027?": ("Wann und wo findet die Azerbaijan Mining Expo 2027 statt?", "Quand et où a lieu Azerbaijan Mining Expo 2027 ?", "Quando e onde decorre a Azerbaijan Mining Expo 2027?", "¿Cuándo y dónde se celebra Azerbaijan Mining Expo 2027?"),
    "8–10 September 2027 at Baku Expo Center in Baku, Azerbaijan: three days of exhibition, conference programme and B2B meetings for mining, heavy equipment and mineral processing.": (
        "Vom 8. bis 10. September 2027 im Baku Expo Center in Baku, Aserbaidschan: drei Tage Ausstellung, Konferenzprogramm und B2B-Termine für Bergbau, Schwermaschinen und Mineralaufbereitung.",
        "Du 8 au 10 septembre 2027 au Baku Expo Center à Bakou, Azerbaïdjan : trois jours d’exposition, de conférences et de rendez-vous B2B pour l’industrie minière, les équipements lourds et le traitement des minerais.",
        "De 8 a 10 de setembro de 2027 no Baku Expo Center, em Baku, Azerbaijão: três dias de exposição, conferências e reuniões B2B para mineração, equipamento pesado e processamento mineral.",
        "Del 8 al 10 de septiembre de 2027 en el Baku Expo Center de Bakú, Azerbaiyán: tres días de exposición, conferencias y reuniones B2B para minería, maquinaria pesada y procesamiento de minerales."),
    "How much does a stand cost at Azerbaijan Mining Expo 2027?": ("Was kostet ein Stand auf der Azerbaijan Mining Expo 2027?", "Combien coûte un stand à Azerbaijan Mining Expo 2027 ?", "Quanto custa um stand na Azerbaijan Mining Expo 2027?", "¿Cuánto cuesta un stand en Azerbaijan Mining Expo 2027?"),
    "Space only costs €480 per m² indoors and €195 per m² outdoors. Built stands cost €540 (standard), €660 (premium) and €795 (show-ready) per m², each plus a €495 administration fee. Sponsorship and branding start at €1,250. These are the organiser's prices; booking through TradeGate does not add to them.": (
        "Reine Fläche kostet 480 € pro m² in der Halle und 195 € pro m² im Freigelände. Standbau kostet 540 € (Standard), 660 € (Premium) und 795 € (Show-ready) pro m², jeweils zuzüglich 495 € Verwaltungsgebühr. Sponsoring und Branding ab 1.250 €. Das sind die Preise des Veranstalters; eine Buchung über TradeGate kostet Sie nichts extra.",
        "La surface nue coûte 480 € le m² en intérieur et 195 € le m² en extérieur. Les stands équipés coûtent 540 € (standard), 660 € (premium) et 795 € (clé en main) le m², plus 495 € de frais de dossier. Sponsoring et visibilité dès 1 250 €. Ce sont les prix de l’organisateur ; réserver via TradeGate ne coûte rien de plus.",
        "Só espaço custa 480 € por m² no interior e 195 € por m² no exterior. Stands montados custam 540 € (standard), 660 € (premium) e 795 € (chave na mão) por m², mais 495 € de taxa administrativa. Patrocínio e branding desde 1.250 €. São os preços do organizador; reservar através da TradeGate não os aumenta.",
        "Solo espacio cuesta 480 € por m² en interior y 195 € por m² en exterior. Los stands montados cuestan 540 € (estándar), 660 € (premium) y 795 € (llave en mano) por m², más 495 € de tasa administrativa. Patrocinio y branding desde 1.250 €. Son los precios del organizador; reservar con TradeGate no los aumenta."),
    "How do I book a stand at Azerbaijan Mining Expo 2027?": ("Wie buche ich einen Stand auf der Azerbaijan Mining Expo 2027?", "Comment réserver un stand à Azerbaijan Mining Expo 2027 ?", "Como reservo um stand na Azerbaijan Mining Expo 2027?", "¿Cómo reservo un stand en Azerbaijan Mining Expo 2027?"),
    "Request the brochure or ask about a stand on this page. We check availability, explain the options, send you the application form and exhibitor contract and submit them to the organiser for you.": (
        "Fordern Sie auf dieser Seite die Broschüre an oder fragen Sie nach einem Stand. Wir prüfen die Verfügbarkeit, erklären die Optionen, senden Ihnen Anmeldeformular und Ausstellervertrag und reichen beides für Sie beim Veranstalter ein.",
        "Demandez la brochure ou un stand sur cette page. Nous vérifions la disponibilité, expliquons les options, vous envoyons le formulaire et le contrat exposant et les transmettons pour vous à l’organisateur.",
        "Peça a brochura ou pergunte por um stand nesta página. Verificamos a disponibilidade, explicamos as opções, enviamos o formulário e o contrato de expositor e entregamo-los ao organizador por si.",
        "Solicite el folleto o pregunte por un stand en esta página. Comprobamos la disponibilidad, le explicamos las opciones, le enviamos el formulario y el contrato de expositor y los presentamos al organizador por usted."),
    "Can companies from Germany exhibit at Azerbaijan Mining Expo 2027?": ("Können Unternehmen aus Deutschland auf der Azerbaijan Mining Expo 2027 ausstellen?", "Les entreprises allemandes peuvent-elles exposer à Azerbaijan Mining Expo 2027 ?", "Empresas da Alemanha podem expor na Azerbaijan Mining Expo 2027?", "¿Pueden exponer empresas de Alemania en Azerbaijan Mining Expo 2027?"),
    "Yes. Sales activities for companies based in Germany start on 1 January 2027. Until then we are happy to answer your questions and prepare your participation. Companies from other countries can book now.": (
        "Ja. Der Verkauf an Unternehmen mit Sitz in Deutschland beginnt am 1. Januar 2027. Bis dahin beantworten wir gern Ihre Fragen und bereiten Ihre Teilnahme vor. Unternehmen aus anderen Ländern können schon jetzt buchen.",
        "Oui. Les ventes aux entreprises établies en Allemagne débutent le 1er janvier 2027. D’ici là, nous répondons volontiers à vos questions et préparons votre participation. Les entreprises d’autres pays peuvent réserver dès maintenant.",
        "Sim. As vendas a empresas sediadas na Alemanha começam a 1 de janeiro de 2027. Até lá, respondemos às suas perguntas e preparamos a sua participação. Empresas de outros países podem reservar já.",
        "Sí. Las ventas a empresas con sede en Alemania comienzan el 1 de enero de 2027. Hasta entonces respondemos a sus preguntas y preparamos su participación. Las empresas de otros países pueden reservar ya."),
    "Who should exhibit at Azerbaijan Mining Expo 2027?": ("Wer sollte auf der Azerbaijan Mining Expo 2027 ausstellen?", "Qui devrait exposer à Azerbaijan Mining Expo 2027 ?", "Quem deve expor na Azerbaijan Mining Expo 2027?", "¿Quién debería exponer en Azerbaijan Mining Expo 2027?"),
    "Makers of mining machinery and heavy equipment, suppliers for drilling, crushing and mineral processing, automation and mine safety providers, and engineering companies that want to reach Azerbaijan's 2027–2030 mining programme and buyers from the Caspian region.": (
        "Hersteller von Bergbaumaschinen und Schwermaschinen, Zulieferer für Bohren, Brechen und Mineralaufbereitung, Anbieter von Automatisierung und Grubensicherheit sowie Ingenieurunternehmen, die Aserbaidschans Bergbauprogramm 2027–2030 und Käufer aus der Kaspischen Region erreichen wollen.",
        "Fabricants de machines minières et d’équipements lourds, fournisseurs de forage, de concassage et de traitement des minerais, spécialistes de l’automatisation et de la sécurité minière, et sociétés d’ingénierie qui veulent toucher le programme minier 2027–2030 de l’Azerbaïdjan et les acheteurs de la région caspienne.",
        "Fabricantes de máquinas de mineração e equipamento pesado, fornecedores de perfuração, britagem e processamento mineral, empresas de automação e segurança mineira e de engenharia que querem chegar ao programa mineiro 2027–2030 do Azerbaijão e aos compradores da região do Cáspio.",
        "Fabricantes de maquinaria minera y equipo pesado, proveedores de perforación, trituración y procesamiento de minerales, empresas de automatización y seguridad minera, e ingenierías que quieren llegar al programa minero 2027–2030 de Azerbaiyán y a los compradores de la región del Caspio."),
    "When and where is ECOWAS Aviana Expo 2027?": ("Wann und wo findet die ECOWAS Aviana Expo 2027 statt?", "Quand et où a lieu ECOWAS Aviana Expo 2027 ?", "Quando e onde decorre a ECOWAS Aviana Expo 2027?", "¿Cuándo y dónde se celebra ECOWAS Aviana Expo 2027?"),
    "22–24 June 2027 at the International Conference Centre of the University of Ibadan in Ibadan, Nigeria. 2027 is the 11th edition of the expo.": (
        "Vom 22. bis 24. Juni 2027 im International Conference Centre der University of Ibadan in Ibadan, Nigeria. 2027 ist die 11. Ausgabe der Messe.",
        "Du 22 au 24 juin 2027 à l’International Conference Centre de l’Université d’Ibadan, à Ibadan, Nigeria. 2027 est la 11e édition du salon.",
        "De 22 a 24 de junho de 2027 no International Conference Centre da Universidade de Ibadan, em Ibadan, Nigéria. 2027 é a 11.ª edição da feira.",
        "Del 22 al 24 de junio de 2027 en el International Conference Centre de la Universidad de Ibadan, en Ibadan, Nigeria. 2027 es la 11.ª edición de la feria."),
    "How much does a stand cost at ECOWAS Aviana Expo 2027?": ("Was kostet ein Stand auf der ECOWAS Aviana Expo 2027?", "Combien coûte un stand à ECOWAS Aviana Expo 2027 ?", "Quanto custa um stand na ECOWAS Aviana Expo 2027?", "¿Cuánto cuesta un stand en ECOWAS Aviana Expo 2027?"),
    "International exhibitors pay US$ 2,650 for a 9 m² built-up stand, US$ 3,600 for 12 m² and US$ 5,300 for 18 m² in Halls B, C, E and the Gallery (Hall A costs slightly more). Sponsorship packages cost US$ 9,500 to 18,500. These are the organiser's prices; booking through TradeGate does not add to them.": (
        "Internationale Aussteller zahlen 2.650 US$ für einen gebauten Stand mit 9 m², 3.600 US$ für 12 m² und 5.300 US$ für 18 m² in den Hallen B, C, E und der Galerie (Halle A etwas mehr). Sponsoring-Pakete kosten 9.500 bis 18.500 US$. Das sind die Preise des Veranstalters; eine Buchung über TradeGate kostet Sie nichts extra.",
        "Les exposants internationaux paient 2 650 US$ pour un stand équipé de 9 m², 3 600 US$ pour 12 m² et 5 300 US$ pour 18 m² dans les halls B, C, E et la galerie (le hall A coûte un peu plus). Les formules de sponsoring coûtent de 9 500 à 18 500 US$. Ce sont les prix de l’organisateur ; réserver via TradeGate ne coûte rien de plus.",
        "Os expositores internacionais pagam 2.650 US$ por um stand montado de 9 m², 3.600 US$ por 12 m² e 5.300 US$ por 18 m² nos pavilhões B, C, E e na galeria (o pavilhão A custa um pouco mais). Os pacotes de patrocínio custam de 9.500 a 18.500 US$. São os preços do organizador; reservar através da TradeGate não os aumenta.",
        "Los expositores internacionales pagan 2.650 US$ por un stand montado de 9 m², 3.600 US$ por 12 m² y 5.300 US$ por 18 m² en los pabellones B, C, E y la galería (el pabellón A cuesta algo más). Los paquetes de patrocinio cuestan de 9.500 a 18.500 US$. Son los precios del organizador; reservar con TradeGate no los aumenta."),
    "Which sectors exhibit at ECOWAS Aviana Expo?": ("Welche Branchen stellen auf der ECOWAS Aviana Expo aus?", "Quels secteurs exposent à ECOWAS Aviana Expo ?", "Que setores expõem na ECOWAS Aviana Expo?", "¿Qué sectores exponen en ECOWAS Aviana Expo?"),
    "Poultry, livestock, animal feed, dairy, aquaculture, agricultural machinery, AgriTech, food processing, seeds and fertiliser, and veterinary products.": (
        "Geflügel, Tierhaltung, Futtermittel, Milchwirtschaft, Aquakultur, Landmaschinen, AgriTech, Lebensmittelverarbeitung, Saatgut und Dünger sowie Veterinärprodukte.",
        "Volaille, élevage, alimentation animale, produits laitiers, aquaculture, machines agricoles, AgriTech, transformation alimentaire, semences et engrais, et produits vétérinaires.",
        "Avicultura, pecuária, rações, lacticínios, aquacultura, máquinas agrícolas, AgriTech, processamento alimentar, sementes e fertilizantes, e produtos veterinários.",
        "Avicultura, ganadería, piensos, lácteos, acuicultura, maquinaria agrícola, AgriTech, procesamiento de alimentos, semillas y fertilizantes, y productos veterinarios."),
    "How do I book a stand at ECOWAS Aviana Expo 2027?": ("Wie buche ich einen Stand auf der ECOWAS Aviana Expo 2027?", "Comment réserver un stand à ECOWAS Aviana Expo 2027 ?", "Como reservo um stand na ECOWAS Aviana Expo 2027?", "¿Cómo reservo un stand en ECOWAS Aviana Expo 2027?"),
    "Why exhibit at ECOWAS Aviana Expo?": ("Warum auf der ECOWAS Aviana Expo ausstellen?", "Pourquoi exposer à ECOWAS Aviana Expo ?", "Porquê expor na ECOWAS Aviana Expo?", "¿Por qué exponer en ECOWAS Aviana Expo?"),
    "Nigeria is the largest agricultural market in West Africa. The expo brings producers, buyers, distributors and agencies from across the ECOWAS region to one place: a fast way to find importers and distributors in Nigeria and West Africa.": (
        "Nigeria ist der größte Agrarmarkt Westafrikas. Die Messe bringt Erzeuger, Einkäufer, Händler und Behörden aus der ganzen ECOWAS-Region an einen Ort: ein schneller Weg zu Importeuren und Vertriebspartnern in Nigeria und Westafrika.",
        "Le Nigeria est le plus grand marché agricole d’Afrique de l’Ouest. Le salon réunit producteurs, acheteurs, distributeurs et agences de toute la région CEDEAO : un moyen rapide de trouver importateurs et distributeurs au Nigeria et en Afrique de l’Ouest.",
        "A Nigéria é o maior mercado agrícola da África Ocidental. A feira reúne produtores, compradores, distribuidores e agências de toda a região da CEDEAO: uma forma rápida de encontrar importadores e distribuidores na Nigéria e na África Ocidental.",
        "Nigeria es el mayor mercado agrícola de África Occidental. La feria reúne a productores, compradores, distribuidores y agencias de toda la región de la CEDEAO: una forma rápida de encontrar importadores y distribuidores en Nigeria y África Occidental."),
    # 2026-11-30 round 4: right-hand hero cards (calendar, About, FAQ, Contact)
    "Coming up next": ("Als Nächstes", "Prochainement", "Brevemente", "Próximamente"),
    "Full calendar ↓": ("Ganzer Kalender ↓", "Calendrier complet ↓", "Calendário completo ↓", "Calendario completo ↓"),
    "TBA": ("offen", "à venir", "a definir", "por definir"),
    "Based in": ("Sitz", "Basés à", "Sede", "Sede"),
    "Languages": ("Sprachen", "Langues", "Idiomas", "Idiomas"),
    "English and German": ("Englisch und Deutsch", "Anglais et allemand", "Inglês e alemão", "Inglés y alemán"),
    "One named person, first call to final report": ("Eine feste Person, vom ersten Gespräch bis zum Abschlussbericht", "Une seule personne, du premier appel au rapport final", "Uma pessoa fixa, do primeiro contacto ao relatório final", "Una persona fija, de la primera llamada al informe final"),
    "Trade fairs, partner search, EU presence": ("Messen, Partnersuche, EU-Präsenz", "Salons, recherche de partenaires, présence UE", "Feiras, procura de parceiros, presença na UE", "Ferias, búsqueda de socios, presencia en la UE"),
    "Clients": ("Kunden", "Clients", "Clientes", "Clientes"),
    "International companies, B2B only": ("Internationale Unternehmen, nur B2B", "Entreprises internationales, B2B uniquement", "Empresas internacionais, apenas B2B", "Empresas internacionales, solo B2B"),
    "Question not answered here?": ("Frage nicht beantwortet?", "Pas de réponse à votre question ?", "Não encontrou a resposta?", "¿No encuentra su respuesta?"),
    "Ask us directly.": ("Fragen Sie uns direkt.", "Demandez-nous directement.", "Pergunte-nos diretamente.", "Pregúntenos directamente."),
    "We reply within 24–48 hours, in English or German.": ("Wir antworten innerhalb von 24–48 Stunden, auf Englisch oder Deutsch.", "Nous répondons sous 24 à 48 heures, en anglais ou en allemand.", "Respondemos em 24–48 horas, em inglês ou alemão.", "Respondemos en 24–48 horas, en inglés o alemán."),
    "Send a request →": ("Anfrage senden →", "Envoyer une demande →", "Enviar um pedido →", "Enviar una solicitud →"),
    "Chat on WhatsApp": ("Per WhatsApp schreiben", "Écrire sur WhatsApp", "Conversar no WhatsApp", "Escribir por WhatsApp"),
    "Write to us ↓": ("Schreiben Sie uns ↓", "Écrivez-nous ↓", "Escreva-nos ↓", "Escríbanos ↓"),
    "Other ways to reach us": ("Weitere Kontaktwege", "Autres moyens de nous joindre", "Outras formas de contacto", "Otras formas de contacto"),
    "Reply time": ("Antwortzeit", "Délai de réponse", "Tempo de resposta", "Tiempo de respuesta"),
    "Within 24–48 hours": ("Innerhalb von 24–48 Stunden", "Sous 24 à 48 heures", "Em 24–48 horas", "En 24–48 horas"),
    "Office": ("Büro", "Bureau", "Escritório", "Oficina"),
    "Jan": ("Jan", "janv", "jan", "ene"), "Feb": ("Feb", "févr", "fev", "feb"), "Mar": ("Mär", "mars", "mar", "mar"),
    "Apr": ("Apr", "avr", "abr", "abr"), "Jun": ("Jun", "juin", "jun", "jun"), "Jul": ("Jul", "juil", "jul", "jul"),
    "Aug": ("Aug", "août", "ago", "ago"), "Sep": ("Sep", "sept", "set", "sep"), "Oct": ("Okt", "oct", "out", "oct"),
    "Nov": ("Nov", "nov", "nov", "nov"), "Dec": ("Dez", "déc", "dez", "dic"),
}


TITLE_PATTERN = "^Exhibit at (.+): Stand Prices & Booking \\| TradeGate Consultants$"
TITLE_REPLACEMENT = {
    "de": "Aussteller auf der \\1: Standpreise & Buchung | TradeGate Consultants",
    "fr": "Exposer à \\1 : prix des stands et réservation | TradeGate Consultants",
    "pt": "Expor na \\1: preços de stand e reserva | TradeGate Consultants",
    "es": "Exponer en \\1: precios de stand y reserva | TradeGate Consultants",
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
        patterns = data.setdefault("__patterns", [])
        if not any(p[0] == TITLE_PATTERN for p in patterns):
            patterns.append([TITLE_PATTERN, TITLE_REPLACEMENT[lang]])
            added += 1
        path.write_text(json.dumps(data, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
        print(lang, "added", added)


if __name__ == "__main__":
    main()
