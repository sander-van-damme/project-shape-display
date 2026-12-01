# Drie aandrijfkoppen voor dezelfde drie terreinpinnen

**Print eerst [01-roller-and-base.3mf](01-roller-and-base.3mf).** Met deze ene plaat kun je ontdekken of een aangedreven siliconenrol langs drie schroeven kan rijden, de twee buitenste pinnen kan verzetten en de middelste kan laten staan. Het tweede sleufspoor keert die selectie om. Reken op circa **5 uur 55 minuten en 20 g PLA** op de X1 Carbon. Alle drie de mechanismen zijn fysiek onbeproefd.

| Print | Wat kun je ermee beslissen? | Slicerraming inclusief opstart |
|---|---|---|
| [01 · Houder en rol](01-roller-and-base.3mf) | Levert kort wrijvingscontact tijdens het rijden genoeg beweging op? | 5 u 55 · 19,9 g |
| [02 · Geïndexeerde conussen](02-indexed-cones.3mf) | Kun je met één motor en één drukbalk twee buren apart starten en stoppen? Gebruikt de houder van 01. | 2 u 52 · 8,8 g extra |
| [03 · Passerend tandwiel](03-passing-gears.3mf) | Pakt een tandwiel tijdens het rijden beter op, of slaat het vast bij de eerste tand? Gebruikt houder, sporen en handvat van 01. | 41 min · 1,1 g extra |

## Wat moet er op tafel liggen?

- **Voor 01 en 03** — vier M3×20-schroeven met gewone cilinder- of bolkop, passende sleutel, soepele siliconenslang **3 mm binnen / 5 mm buiten** (circa 25 mm voor handbedrijf), fijn kniptangetje, scherp mes om de losse slang te snijden, fijne stift, liniaal en telefoon. Een schuifmaat helpt bij de kleine uitslagen. Leg een antislipmatje of een kleine klem klaar.
- **Extra voor 02** — vier M3×25 of M3×30 voor de hogere brug, twee M3×6 voor de veervork, circa 18 mm van dezelfde slang voor het handwiel. De schroeven snijden hun draad in de geprinte pilotgaten. Draai ze met de hand vast. De geleiding draagt de bewegende delen.
- **Optioneel voor belasting of snelheid** — een bekende massa van 1–5 g, dun draadje en een omkeerbare, regelbare tafel-gearmotor met stroom- of koppelbegrenzing. De geprinte ingang is Ø3,34 mm. Gebruik een passend flexibel koppelstuk voor de werkelijke motoras en zet de motor vast. Je kunt alle basisproeven met de hand doen.

## Onderdelen op de platen

Open de 3MF rechtstreeks in **Bambu Studio**. Elk onderdeel is ook als afzonderlijke [STL in millimeters](components/) aanwezig. De onderstaande namen zijn de STL-bestandsnamen zonder extensie. In de 3MF staat achter elke naam een exemplaarnummer. Laat kleine varianten op hun plek liggen tot je ze hebt gemarkeerd.

| Plaat | Bestanden en aantallen | Herkenning |
|---|---|---|
| 01 · vaste opstelling | 1× `guide-base`, 1× `bearing-L`, 1× `bearing-R`, 3× `screw-dual-rim`, 3× `pin-10` | L is de smallere lagerhelft. Drie identieke schroeven en pinnen blijven op hun eigen plaats tijdens de vergelijking. |
| 01 · bediening | 1× `track-101`, 1× `track-010`, 1× `tyre-spindle-322`, 1× `tyre-spindle-346`, 1× `travel-grip`, 1× `handwheel` | Eén stipgat kiest de twee buitenste schroeven, twee stipgaten kiezen de middelste. De Ø3,22-mm bandzitting ligt links van Ø3,46 op de plaat. Begin met 3,22. |
| 02 | 1× `index-bridge`, 1× `common-drive`, 2× `cone-pinion`, 1× `press-bar`, 2× `selector-key`, 1× `return-fork-084`, 1× `return-fork-108` | Begin met de 0,84-mm veervork. De andere is 1,08 mm dik. De twee conussen en de twee sleutels zijn onderling gelijk. |
| 03 | 1× `gear-spindle-standard`, 1× `gear-spindle-relieved` | Standaard links op de plaat. Markeer de andere bovenop met een stip. Deze heeft dunnere tandflanken. |

**Printinstellingen.** X1 Carbon, nozzle 0,4 mm, Generic PLA, Textured PEI, 220 °C / 55 °C. Laag en eerste laag 0,12 mm, Arachne, twee wanden van nominaal 0,45 mm, 25% gyroid, vijf boven- en onderlagen. Behoud de opgeslagen oriëntatie. De bruggen liggen met hun dek op de plaat, de assen staan met externe breeksteunen, de pinnen staan rechtop. Automatische supports uit. De 3MF bevat alle instellingen en lokale brims. [Profiel en verificatie](engineering.md#digitale-verificatie)

![Externe breeksteunen voor en na het knippen](images/cleanup.png)

Knip de twee dunne verbindingen van elke toren **vanaf de zijkant**, eerst aan de torenkant. Verwijder de toren, houd de as vlak naast het restje vast en knip het restje vlak. Doe dit ook bij het grote aandrijfwiel en de getande spindels. Pel de buitenbrim weg. Inspecteer vooral de laatste schroefwinding, de smalle lagerhals en de glijvlakken. Draai een toren nooit los aan de schroefdraad. Stop bij een beschadigde winding of een vastzittende passing.

## Eenmaal monteren voor alle proeven

![Vaste houder met drie pinnen, uit elkaar en gemonteerd](images/resident.png)

1. Markeer de drie posities **A, B, C** langs de sleufrichting. Zet op elke pin een horizontaal streepje aan de zijde van het kijkvenster. Zet op elke komrand een asymmetrische stip. Film vanaf dezelfde kant, met een liniaal naast de pinnen.
2. Schuif de drie vierkante pinnen van boven in de basis, **binnendraad boven**. Ze moeten afzonderlijk kunnen schuiven. Draai een schroef met de punt omlaag in elke pin. Ondersteun de koppen voorlopig met de hand.
3. Breng beide lagerhelften van opzij rond de smalle gladde halzen, tussen onderste kraag en tandkrans. Laat de platen op de vier palen rusten. De vlakke middennaad sluit. De schroeven blijven axiaal gevangen wanneer je de platen omlaag houdt. De gekozen kop zet alles met vier schroeven vast.
4. Houd de lagerhelften vlak. Draai de drie schroeven met de hand tot de onderkanten van de pinnen circa **2 mm boven het ondervlak** staan. Meet vanaf de onderkant met de dieptestift of gebruik een 2-mm maatje. Houd tijdens alle proeven de onderkant tussen **0,5 en 3,5 mm**. Eén volledige schroefomgang is nominaal 3 mm pinverplaatsing.
5. Draai vanaf het midden elke kom afzonderlijk een kwartslag heen en terug. Verwacht circa 0,75 mm beweging en een stille buur. Herstel een stroeve passing of wissel twee identieke paren om vóór je een kop beoordeelt. Leg vast of het probleem de schroef, pin of positie volgt.

## 01 · Langsrijdende siliconenrol

![Rolkoppeling met sleufspoor, spindel, handvat en slangdelen](images/roller.png)

1. Snijd drie rechte slangstukjes van **2,6 mm** (band), **3,2 mm** (afstandring) en **10,5 mm** (handwielbus). Schuif het bandje om de onderste Ø3,22-mm zitting van de rol. Lijn de bovenkant van het bandje uit met de bovenkant van de zitting. De band hoort tegenover de gladde bovenrand van een schroef. De smalle voet glijdt over de lagerplaat.
2. Steek de lange as **van onderaf** door de sleuf van `track-101`. Laat de vier pootjes tegelijk op de lagerplaten zakken. Draai de vier M3×20 om en om handvast. Schuif bovenaan eerst de afstandring op de as, dan het losse handvat, dan de bus met het handwiel. Laat circa 0,3 mm tussen de draaiende slang en het handvat. Het handvat moet vrij blijven en de schroefkoppen passeren.
3. Begin aan het einde van de sleuf. Duw met het handvat **licht naar de drie schroeven** en volg de binnenkant van het spoor tot aan het andere einde. Houd dezelfde lichte druk aan. Doe eenmaal een passage met vrij draaiend handwiel en eenmaal met het handwiel stilgehouden. Noteer hoeveel rotatie de verplaatsing zelf veroorzaakt.
4. Blijf in één beweging rijden. Draai nu ook het handwiel, eerst ongeveer één omwenteling in twee seconden. Film 24 mm sleufslag in circa 8 seconden. Test daarna dezelfde rijrichting met omgekeerde rotatie. Herstel de middenstand zodra een pin 1 mm uit het midden is. Herhaal met het tweestipsspoor `track-010`.
5. **Beoordeling.** Film per spoor tien passages, vijf per draairichting, met vaste rijrichting. Een gekozen pin moet minstens één zichtbaar maatstreepje in de gevraagde richting bewegen in minstens 9/10 passages. Iedere ongekozen pin blijft binnen je meetgrens in alle tien. Gebruik bijvoorbeeld 0,10 mm of 12° komrotatie als je beeld dat onderscheidt. Anders vul je de werkelijke resolutie in. Treedt slip op, herhaal met hetzelfde bandje op Ø3,46. Vergelijk ook de beweging van de buur en hoe zwaar het handvat loopt.

## 02 · Twee conussen met één drukbalk

![Geïndexeerde kop met veervork, twee kegels, gedeeld tandwiel en twee selectors](images/indexed.png)

1. Neem het sleufspoor af en houd de lagerhelften op hun plaats. Leg de nieuwe brug omgekeerd neer. Voer de twee smalle conusassen door de twee naburige lagergaten, met de conussen naar je toe. Steek het grote aandrijfwiel in het grotere gat. Verdraai het bij het inzetten zodat alle tanden in elkaar vallen.
2. Leg de **0,84-mm** vork tegen de twee bevestigingsbusjes onder de brug. Elke gespleten tong schuift rond de dunne hals van één conus en draagt de onderkant van zijn tandwiel. Zet de brede voet van de vork met twee M3×6 vast. Druk beurtelings de conussen in vanaf de andere zijde. Beide moeten vanzelf terugveren.
3. Houd het grote wiel tegen, keer de brug om en zet haar poten op de lagerhelften. Zet vast met vier M3×25 of M3×30. Het kleine uiteinde van de centrale aandrijfas rust op de lagerplaat. Schuif de twee geleidepennen van de drukbalk van boven in de brug. Breng het handwiel met een slangbus van circa 18 mm boven de aandrijfas aan. Houd de onderzijde van het wiel boven de opgeheven balk.
4. Licht de balk iets op. Schuif een sleutel vanaf de lange bedieningszijde in een sleuf tot het kleine aanslagnokje de rand bereikt. **Sleutel in** sluit het gat boven de conusas. **Sleutel uit** laat die as door het gat steken. Druk recht omlaag, eerst met één vinger boven het midden tussen de kanalen. Laat zonder draaiing los. De twee conussen moeten zelfstandig vrijkomen. Bij slechte terugkeer kun je de 1,08-mm vork vergelijken.
5. Probeer **geen, alleen A, alleen B, beide**. De twee conussen bepalen welke twee posities A/B heten bij deze oriëntatie. De derde dient als extra stille getuige. Maak met ingedrukte balk **⅛ omwenteling aan het grote wiel**, daarna terug. Verwacht circa **0,90 mm** per gekozen pin. Test beide draairichtingen, tien keer per selectiestand. Bereid de volgende selectie voor terwijl de balk omhoog is.
6. **Onafhankelijk stoppen.** Begin met beide sleutels in. Draai langzaam met de hand door, trek na 1/16 ingangsomwenteling één sleutel aan het uitstekende lipje uit en draai nog 1/16 door. Film of de eerste pin stopt terwijl de andere verdergaat. Houd de neerwaartse druk zo laag dat de sleutel kan schuiven. Herhaal met de andere sleutel. Een geblokkeerde sleutel is een testresultaat.
7. **Beoordeling.** Noteer de eerste beweging na elke omkering apart vanwege de axiale speling. Beoordeel vervolgens vanaf het midden met de speling in dezelfde richting opgenomen. Een gekozen pin verplaatst per ⅛ ingangsomwenteling 0,90 ± 0,20 mm in minstens 9/10 cycli per stand. Elke ongekozen pin blijft binnen de meetgrens. Bij afzonderlijk lossen beweegt de tweede nog minstens 0,30 mm, terwijl de eerste binnen de meetgrens stopt. Elke conus laat tien keer vanzelf los. Noteer apart of beide tegelijk even goed dragen. Film vijf keer de tijd van indrukken tot eerste beweging en van loslaten tot zichtbare vrije ruimte. Heb je een keukenweegschaal, zet de houder erop, tarreer en noteer bij stilstaande aandrijving de extra gram bij juist aangrijpen met één en met twee sleutels. 100 g komt overeen met circa 0,98 N.

![Contactdetail met één ingedrukte conus en de twee loopvlakken op de schroef](images/contacts.png)

## 03 · Langsrijdend tandwiel

![Langsrijdend tandwiel in hetzelfde sleufspoor](images/gear.png)

1. Bouw de rolopstelling weer op. Vervang uitsluitend de rolspindel door `gear-spindle-standard`. De geprinte vertanding onderaan loopt op de **onderste tandkrans** van elke schroef. Zet het handvat, de afstandring en het handwiel zoals bij 01 terug. Het losse bandje vervalt.
2. Begin met uitgeschakelde motor en een vrij draaiende ingang. Schuif stapvoets langs de eerste gekozen schroef. Draai bij de volgende poging de **vrije** spindel vooraf circa een halve tandsteek verder (ongeveer 13°). Herhaal met vier verschillende beginstanden. Noteer waar hij pakt, tikt of blokkeert. Keer bij blokkeren terug langs de afgelegde weg.
3. Als de vier standen vrij doorlopen, voer dezelfde passerende proeven, beide draairichtingen en beide sporen uit als bij 01. Vergelijk het standaardwiel met de gemarkeerde, ruimere flankvariant; houd motor- en rijsnelheid gelijk.
4. **Beoordeling.** Gebruik dezelfde 9/10-keuzeproef en dezelfde grens voor de ongekozen buur als bij 01. Voor een bruikbare getande passage moeten ook alle vier langzame beginstanden zonder blokkeren in- en uitlopen. Eén harde tandbotsing beëindigt de snelheidsproef van die variant. Een goede passage op één toevallige beginstand is onvoldoende.

## Belasting, snelheid en slijtage vergelijken

- **Belasting.** Bevestig vóór montage een dun draadje met een klein stukje tape aan het onderste eindvlak van één pin. Klem de voet boven een vrije opening. Hang eerst 1 g, daarna desgewenst 5 g recht onder de pin. Het draadje en de tape moeten vrij door het geleidegat kunnen bewegen. Controleer dezelfde last eerst met rechtstreekse handbediening. Noteer de zwaarste last die de kop in beide richtingen beheerst, of waar hij slipt. Laat het gewicht nooit als eindaanslag fungeren.
- **Aangedreven proef.** Gebruik de motor alleen na vrije handmatige werking. Neem het handwiel af, verbind de aangedreven as met de vastgezette motor via een korte, soepele koppeling of buigzame as. Geef de bewegende kop genoeg vrije slag zonder zijwaartse trek. Pak alleen het stilstaande handvat. Begin bij de rol of het tandwiel op **30 rpm ingang**, rijd 24 mm in 8 s. Probeer vervolgens 60 en 120 rpm bij dezelfde rijsnelheid. Verdubbel daarna alleen de rijsnelheid. Film de streep op de as om de werkelijke rpm te bepalen. Bij de conuskop geven **2, 5 en 10 rpm ingang** beter beheersbare korte bewegingen. Beperk iedere puls tot ⅛ omwenteling.
- **Herhaling.** Doe op de beste lage instelling 20 heen-terugcycli. Noteer misgrepen, langzaam oplopende weerstand, verschoven band, tandstof, vork die blijft hangen en beweging van een ongekozen pin. Stop bij klemmen, een loskomende koppeling, zichtbare schade, een vastgehouden pin tegen zijn slaggrens of beweging van de hele houder. Verhoog dan de motorkracht niet.
- **Beslissen.** Kies voor een aandrijfprincipe pas een hoogste bruikbare snelheid als het onder dezelfde last zijn selectie- én loslaatproef haalt. Bij twee geslaagde koppen film je hoelang dezelfde gekozen pin erover doet om vanaf de middenstand 0,90 ± 0,20 mm te stijgen. Tel alle passages, omkeringen en koppelbewegingen mee. De vaste conusbrug meet de rijtijd naar een volgende kolom niet; houd die term in de vergelijking open. Een lage directe basisprestatie maakt de vergelijking van de koppen onbeslist.

Vul alleen de uitgevoerde proef in. Een filmpje van één geslaagde en één mislukte cyclus met de stilstaande buur in beeld is het informatiefst. [Kopieerbaar resultatenblad](results.md) · [Mechanische afweging en verificatie](engineering.md)
