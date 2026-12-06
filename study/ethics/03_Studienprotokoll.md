# Studienprotokoll

## 1. Projekttitel, Versionsnummer, Versionsdatum

Die Kosten KI-generierter Kritik an publizierter Forschung: Eine Studie zur Asymmetrie zwischen Erzeugung und
Prüfung („LetterMillCosts“). Englischer Titel: The cost of AI-generated critique of published research: a
study of the asymmetry between generation and verification.

Version 0.1 (Entwurf), 6. Dezember 2026.

## 2. Verantwortlichkeiten

Studienleiter ist Prof. Dr.-Ing. habil. Andreas Maier, Lehrstuhl für Mustererkennung (LME), Department
Informatik, Friedrich-Alexander-Universität Erlangen-Nürnberg (FAU), Martensstraße 3, 91058 Erlangen.

Beteiligte Wissenschaftlerinnen und Wissenschaftler sind Soroosh Tayebi Arasteh, Sebastian Wind, Siming Bayer,
Sheethal Bhat, Paula Andrea Pérez-Toro, Vincent Christlein, Tomás Arias-Vergara und Patrick Krauss (alle FAU;
akademische Titel bei Einreichung ergänzen). Teilnehmende, die die Prüfung abschließen,
werden zur Mitautorschaft an der Veröffentlichung eingeladen („Letter Mill Study Group“).

Beteiligte Einrichtung ist die FAU. Die Sprachmodelle laufen auf dem KI-Gateway des Erlanger Nationalen
Hochleistungsrechenzentrums (NHR@FAU) und über die Programmierschnittstelle von NVIDIA (NIM). Diese
Dienste verarbeiten keine personenbezogenen Daten der Teilnehmenden (siehe Abschnitt 10).

## 3. Wissenschaftlicher Hintergrund

Kritik nach der Veröffentlichung ist ein wichtiger Mechanismus der Selbstkorrektur der Wissenschaft.
Zeitschriften veröffentlichen sie als Leserbrief, Kommentar oder „Matters Arising“, und die Autorinnen und
Autoren der kritisierten Arbeit werden um eine Antwort gebeten. Generative Sprachmodelle können solche
Kritiken heute in Minuten und für wenige Cent erzeugen. Mehrere Zeitschriften berichten seit 2024 von einer
starken Zunahme vermutlich KI-generierter Leserbriefe; eine Analyse von 784.981 Leserbriefen in PubMed fand,
dass der Anteil neuer Autorinnen und Autoren mit fünf oder mehr Leserbriefen im ersten Jahr nach 2023 auf
etwa das Doppelte stieg (Cancellario et al., Research Integrity and Peer Review 2026). Mehrere Zeitschriften
haben ihre Regeln für Leserbriefe daraufhin geändert. Wir bezeichnen die Praxis, Kritiken in großer Zahl
maschinell zu erzeugen, um Publikationen zu sammeln, als „Letter Mill“.

Die Prüfung einer Kritik liegt bei den kritisierten Autorinnen und Autoren. Sie müssen Annahmen,
Codeversionen und Analysen rekonstruieren, bevor eine Herausgeberin oder ein Herausgeber über die
Veröffentlichung entscheidet. Diese Kosten sind bisher nicht gemessen worden. Hieraus leitet sich die
Fragestellung ab: Wie viel kostet die Prüfung einer KI-generierten Kritik im Verhältnis zu ihrer Erzeugung,
und wie viele solcher Kritiken treffen zu?

Die Prüfkosten lassen sich nur an Menschen messen, und zwar an den Personen, die eine Arbeit am besten kennen
und im Ernstfall antworten müssten, also an ihren Autorinnen und Autoren. Deshalb ist eine Studie mit
Teilnehmenden notwendig. Sprachmodelle als Prüfer ersetzen diese Messung nicht: In unserer Pilotstudie
bewerteten zwei offene Modelle 78 bis 89 % der Kritiken als zutreffend, während der Autor der geprüften
Arbeit nur eine von zwölf als teilweise zutreffend einstufte.

## 4. Projektziele

Primäres Ziel ist die Schätzung des Verhältnisses zwischen den Kosten der Prüfung und den Kosten der
Erzeugung einer KI-generierten Kritik, gemessen in Zeit und in Geld.

Sekundäre Ziele sind die Schätzung des Anteils überzeugend wirkender, aber nicht zutreffender Kritiken; die
Prüfung, ob der erste Eindruck die Gültigkeit einer Kritik vorhersagt; der Vergleich verschiedener
Erzeugungsbedingungen (einfache Anfrage, Anfrage mit Belegpflicht, Auswahl der überzeugendsten aus mehreren
Entwürfen, Agent mit Zugriff auf den Code); der Vergleich der Prüfung mit und ohne KI-Werkzeuge; und die
Kalibrierung von Sprachmodellen als automatische Prüfer gegen das Urteil der Autorinnen und Autoren.

## 5. Endpunkte und Zielgrößen

Primärer Endpunkt ist das Verhältnis der medianen Prüfzeit je Kritik (aktive Zeit am Timer zuzüglich
anteiliger Vorbereitungszeit) zur medianen Erzeugungszeit je Kritik, sowie das entsprechende Verhältnis der
Kosten. Die Prüfkosten werden mit regionalen Stundensätzen für wissenschaftliches Personal bewertet
(Arbeitgeberkosten je produktiver Stunde nach DFG-Personalmittelsätzen und vergleichbaren Quellen für
Europa, die USA und Asien), die Erzeugungskosten mit den öffentlichen Listenpreisen je Token desselben
Modells.

Sekundäre Endpunkte sind die Verteilung der Urteile (zutreffend, teilweise zutreffend, bereits in der Arbeit
behandelt, Fehllesung, falsche Prämisse, spekulativ, irrelevant, sonstiges, ungeklärt), der Anteil von
Kritiken mit erfundenen Belegen und mit wiederholten Kernpunkten, die Trennschärfe des ersten Eindrucks
(Fläche unter der ROC-Kurve), die Prüfzeit je Urteilskategorie und die Übereinstimmung der automatischen
Prüfer mit den Autorinnen und Autoren (Cohens Kappa).

Die Hypothesen lauten: (H1) Die Prüfung kostet ein Vielfaches der Erzeugung. (H2) Ein erheblicher Teil der
Kritiken wirkt überzeugend, trifft aber nicht zu. (H3) Der erste Eindruck trennt zutreffende und nicht
zutreffende Kritiken nur schlecht. (H4) Mehr Aufwand bei der Erzeugung erhöht die Überzeugungskraft stärker
als die Gültigkeit. (H5) Eine Belegpflicht erhöht die Gültigkeit kaum. Ein ergänzender Beobachtungsteil (H6)
wertet ausschließlich öffentliche bibliographische Metadaten aus und schließt keine Teilnehmenden ein.

## 6. Studienpopulation

Teilnehmende sind volljährige Wissenschaftlerinnen und Wissenschaftler, die korrespondierende Autorinnen
oder Autoren einer Arbeit sind, die zwischen 2024 und 2026 in einer Zeitschrift mit Rubrik für Kommentare
oder Matters Arising (z. B. Nature, Nature-Fachzeitschriften, Science, Cell, PNAS, The Lancet, NEJM)
erschienen ist, frei zugänglich ist und eine erreichbare E-Mail-Adresse angibt. Bevorzugt werden Arbeiten
mit öffentlichem Code und öffentlichen Daten. Ausgeschlossen sind Arbeiten der Studienleitung und des
Studienteams im Hauptteil; diese dienten der Pilotstudie.

Die Teilnehmenden sind überwiegend nicht deutschsprachig. Englisch ist die gemeinsame Arbeitssprache des
Feldes; alle Dokumente für Teilnehmende liegen auf Englisch und auf Deutsch vor, und das Studienteam
kommuniziert auf Englisch.

Wir laden 300 bis 400 Autorinnen und Autoren ein, in zufälliger Reihenfolge innerhalb von Schichten nach
Fachgebiet, Zeitschriftenrang und Verfügbarkeit von Code und Daten. Bei einer erwarteten Teilnahmequote von
10 bis 20 % ergeben sich 50 bis 60 teilnehmende Arbeiten.

Die Rekrutierung erfolgt durch eine persönliche E-Mail des Studienleiters mit der Teilnehmerinformation im
Anhang und höchstens einer Erinnerung (Rekrutierungsmaterial in Anlage). Die Einladung enthält keine Kritik.
Wer einwilligt, antwortet per E-Mail mit „I consent“ oder sendet die unterschriebene Einwilligung. Erst nach
der Einwilligung werden Kritiken zur Arbeit erzeugt. Wer nicht antwortet oder ablehnt, wird nicht weiter
kontaktiert, und zu seiner Arbeit werden keine Kritiken erzeugt.

Eine Aufwandsentschädigung wird nicht gezahlt. Wer die Prüfung abschließt, wird zur Mitautorschaft
eingeladen. Eine Versicherung zugunsten der Teilnehmenden besteht nicht; die Teilnahme erfolgt am eigenen
Arbeitsplatz ohne körperliche Risiken.

## 7. Methodik und Durchführung

Die Studie ist monozentrisch und wird vom Studienteam an der FAU durchgeführt; die Teilnehmenden arbeiten
online an ihrem eigenen Arbeitsplatz.

Das Design ist prospektiv und nicht-interventionell. Zu jeder Arbeit erzeugen drei Sprachmodelle Kritiken
unter vier Bedingungen: einfache Anfrage mit dem Text der Arbeit, Anfrage mit Pflicht zu wörtlichen Belegen,
Auswahl der überzeugendsten aus mehreren Entwürfen, und ein Agent mit Lesezugriff auf den öffentlichen Code.
Alle Kritiken werden den Teilnehmenden in zufälliger Reihenfolge und ohne Angabe von Modell und Bedingung
vorgelegt (Verblindung), damit das Urteil nicht vom Wissen um das Erzeugungsverfahren beeinflusst wird. Die
Teilnehmenden wissen, dass alle Kritiken KI-generiert sind, wie es Zeitschriften heute auch von Einreichenden
verlangen.

Der Ablauf für die Teilnehmenden ist: Einwilligung; Erhalt einer Datei mit etwa zwölf Kritiken per E-Mail;
Vorbereitung von Arbeit, Daten und Code; Prüfung der Kritiken in einer Webseite, die ausschließlich im
Browser läuft und nichts überträgt; Rücksendung der Ergebnisdatei per E-Mail; Beantwortung von vier kurzen
Fragen zum Verfahren. Je Kritik geben die Teilnehmenden zuerst ihren Eindruck an (Skala 1 bis 5), prüfen
sie dann mit laufendem Timer (Obergrenze 60 Minuten) und halten ihr Urteil, Markierungen für erfundene Belege
und Wiederholungen, die Nutzung von KI-Werkzeugen, ihre Sicherheit und eine kurze Begründung fest. Einmalig
geben sie an, ob und welche KI-Werkzeuge sie nutzen und wie lange die Vorbereitung dauerte. Die Nutzung von
KI-Werkzeugen ist erlaubt, weil sie der Praxis entspricht; daraus ergeben sich ein Arm mit und ein Arm ohne
Werkzeuge. Arbeiten zu wenige Teilnehmende ohne Werkzeuge, bitten wir einen Teil von ihnen, eine kleine
zusätzliche Menge von Kritiken ohne Werkzeuge zu prüfen.

Datenquellen sind die öffentlichen Arbeiten, ihr öffentlicher Code, das Kostenprotokoll der Sprachmodelle
(Token, Zeit, Modell; ohne Text), die Ergebnisdateien der Teilnehmenden und ihre Antworten auf die
Rückmeldefragen. Erfasst werden Name, E-Mail-Adresse und Arbeit der Teilnehmenden, die Kritiken, die
Angaben auf der Prüfseite (siehe Erhebungsinstrumente in Anlage) und die Rückmeldungen. Alter, Geschlecht
oder Gesundheitsdaten werden nicht erfasst.

Je Teilnehmenden umfasst die Studie einen Zeitraum von etwa zwei Wochen zwischen Erhalt der Datei und
Rücksendung, mit einem Aufwand von etwa ein bis drei Stunden. Eine Pilotstudie mit Arbeiten des
Studienteams läuft seit Dezember 2026. Die Hauptstudie beginnt nach dem Votum der Ethik-Kommission; das
voraussichtliche Studienende ist der 30. September 2027.

## 8. Nutzen-Risiko-Abwägung

Ein individueller Nutzen liegt darin, dass die Teilnehmenden sehen, welche Kritik KI an ihrer Arbeit
erzeugt, und dabei auf Punkte stoßen können, die eine Klarstellung verdienen; außerdem werden sie zur
Mitautorschaft eingeladen. Der Gruppennutzen besteht in belastbaren Zahlen für Zeitschriften,
Fördereinrichtungen und Bewertungssysteme, die derzeit Regeln für KI-generierte Leserbriefe festlegen.

Die Belastung ist der Zeitaufwand von etwa ein bis drei Stunden. Ein geringes psychisches Risiko besteht
darin, kritische Kommentare zur eigenen Arbeit zu lesen. Es wird dadurch begrenzt, dass die Teilnehmenden
vorab wissen, dass alle Kritiken KI-generiert sind, dass sie nicht eingereicht und nicht ohne Zustimmung
veröffentlicht werden, und dass sie jederzeit abbrechen können.

Als Zusatzbefund kann eine Kritik auf einen echten Fehler in der Arbeit hinweisen. In der Pilotstudie stufte
der Autor eine von zwölf Kritiken als teilweise zutreffend ein. Über den Umgang mit einem solchen Befund
entscheiden allein die Teilnehmenden; das Studienteam gibt keine Kritik an Zeitschriften oder Dritte weiter.

Wir halten die Studie für vertretbar: Der Nutzen für die Wissenschaft ist hoch, die Belastung ist gering,
freiwillig und jederzeit beendbar.

Die Teilnahme einzelner Personen endet mit der Rücksendung der Ergebnisse, durch Widerruf oder ohne Angabe
von Gründen durch Nichtrückmeldung. Die gesamte Studie wird vorzeitig beendet, wenn sich zeigt, dass
Kritiken trotz der Vorkehrungen nach außen gelangen, oder wenn die Ethik-Kommission dies verlangt.
Vulnerable Gruppen werden nicht eingeschlossen.

## 9. Biometrie

Der primäre Endpunkt ist das Verhältnis der medianen Prüfzeit zur medianen Erzeugungszeit je Kritik; die
Prüfzeit ist die aktive Zeit am Timer zuzüglich der Vorbereitungszeit, geteilt durch die Zahl der geprüften
Kritiken. Zeiten an der Obergrenze von 60 Minuten werden als zensiert behandelt. Das Kostenverhältnis
ergibt sich analog aus Stundensätzen und Listenpreisen.

Der Ansatz ist schätzend und explorativ. Die Fallzahl folgt aus der gewünschten Genauigkeit: Bei 50
Arbeiten mit je etwa zehn geprüften Kritiken und einer angenommenen Intraklassenkorrelation von 0,1 beträgt
der Designeffekt etwa 1,9, die effektive Stichprobe etwa 260 Kritiken. Für einen Anteil nicht zutreffender
Kritiken um 50 % ergibt sich damit ein 95-%-Konfidenzintervall von etwa ±6 Prozentpunkten. Das
Kostenverhältnis wird mit Bootstrap-Konfidenzintervallen geschätzt, die nach Arbeit geclustert sind. Da die
Pilotstudie ein Verhältnis von weit über eins erwarten lässt, reicht diese Genauigkeit für die
Hauptaussage aus.

Analysemethoden sind Mediane und Verhältnisse mit geclusterten Bootstrap-Intervallen, gemischte Modelle mit
der Arbeit als Zufallseffekt für die Einflüsse von Modell und Bedingung, die Fläche unter der ROC-Kurve für
den ersten Eindruck, und Cohens Kappa für die Übereinstimmung zwischen Teilnehmenden und automatischen
Prüfern. Die Arme mit und ohne KI-Werkzeuge werden getrennt berichtet. Das Analyseprotokoll wird vor der
Hauptstudie bei OSF registriert.

## 10. Datenmanagement und Datenschutz

Rechtsgrundlage ist die informierte Einwilligung der Teilnehmenden (Art. 6 Abs. 1 lit. a DSGVO).
Verantwortlich ist die FAU (Freyeslebenstraße 1, 91058 Erlangen), für die Studie vertreten durch den
Studienleiter. Datenschutzbeauftragter der FAU ist Klaus Hoogestraat (c/o ITM Gesellschaft für IT-Management
mbH, Bürgerstraße 81, 01127 Dresden; datenschutzbeauftragter@fau.de). Sensible Daten im Sinne von Art. 9 DSGVO
werden nicht erhoben.

Personenbezogene Daten (Namen, E-Mail-Adressen, Einwilligungen, Korrespondenz), die Kritiken und die
Ergebnisdateien werden auf einem Rechner des Studienleiters an der FAU gespeichert, außerhalb jedes
öffentlichen Repositoriums und ohne Synchronisierung zu Cloud-Diensten. Zugriff hat nur das Studienteam. Der
Code der Studie, das Protokoll, die Anweisungen an die Modelle und die aggregierten Ergebnisse sind öffentlich
(GitHub), enthalten aber keine personenbezogenen Daten.

Die Daten werden pseudonymisiert: Jede Arbeit erhält einen Code; die Zuordnung von Code zu Arbeit und
Person wird getrennt gespeichert. Veröffentlicht werden nur aggregierte oder pseudonymisierte Ergebnisse,
Kritiken nur mit ausdrücklicher Zustimmung.

Die Sprachmodelle erhalten ausschließlich die öffentliche Arbeit, ihren öffentlichen Code und die
erzeugten Kritiken, nie Namen, Kontaktdaten oder Angaben der Teilnehmenden. Sie laufen auf dem
NHR@FAU-Gateway (FAU) und über die NVIDIA-API (USA); als automatische Prüfer werden zusätzlich Claude (Anthropic,
USA) und ChatGPT (OpenAI, USA) eingesetzt. Eine Übermittlung personenbezogener Daten in Drittstaaten findet
nicht statt. Die Ergebnisdateien gelangen per E-Mail über das FAU-Mailsystem zum Studienleiter.

Bild- oder Tonaufnahmen werden nicht gemacht.

Nach einem Widerruf werden keine weiteren Kritiken erzeugt, und die Person wird nicht mehr kontaktiert. Die bis
zum Widerruf erhobenen Daten werden anonymisiert und nur in anonymisierter Form als Forschungsdaten verwendet und
veröffentlicht; darauf weist die Teilnehmerinformation hin. Die Kritiken zur Arbeit der Person werden nicht
veröffentlicht. Nach Abschluss der Auswertung werden die Kontaktdaten und die Zuordnung von Codes zu Personen
gelöscht; die anonymisierten Forschungsdaten werden als offene Forschungsdaten veröffentlicht und nach den Regeln
guter wissenschaftlicher Praxis mindestens zehn Jahre aufbewahrt.

## 11. Telemedizinische Verfahren

Die Daten werden mit einer Webseite außerhalb der Einrichtung erfasst
(https://akmaier.github.io/LetterMillCosts/verify/). Die Seite ist kein Medizinprodukt und dient keiner
medizinischen Zweckbestimmung; ein CE-Zertifikat ist daher nicht erforderlich. Die Seite läuft vollständig im
Browser der Teilnehmenden: Sie lädt die per E-Mail erhaltene Datei lokal, speichert Zwischenstände im
Browser und überträgt nichts an Server. Die Teilnehmenden laden ihre Ergebnisse als Datei herunter und senden
sie per E-Mail an den Studienleiter. Dort werden sie im oben beschriebenen privaten Speicher abgelegt und
nach den Fristen in Abschnitt 10 gelöscht.

## 12. Bioproben

Es werden keine Bioproben gewonnen oder verwendet.

## 13. Unterschrift Studienleiter

Die unterschriebene Unterschriftenseite wird als separate PDF-Datei eingereicht.

Erlangen, den ……………………  Prof. Dr.-Ing. habil. Andreas Maier
