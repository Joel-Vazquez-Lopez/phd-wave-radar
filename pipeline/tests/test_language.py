from radar.extract.language import detect_lang

SV = "Vi söker en doktorand till vår forskargrupp. Du kommer att arbeta med att utveckla nya metoder och ska ha en examen på avancerad nivå."
EN = "We are looking for a PhD student to join our research group. You will work on developing new methods and should have a master's degree."


def test_swedish():
    assert detect_lang(SV) == "sv"


def test_english():
    assert detect_lang(EN) == "en"


def test_bilingual():
    assert detect_lang(SV + " " + EN) == "sv+en"

DE = "Wir suchen eine Doktorandin oder einen Doktoranden für unser Projekt. Die Stelle ist auf drei Jahre befristet und wird nach TV-L vergütet."
NL = "Wij zoeken een promovendus voor ons onderzoeksproject. Je werkt in een internationaal team en hebt een masterdiploma in de informatica."
DA = "Vi søger en ph.d.-studerende til vores forskningsgruppe. Du skal have en kandidatgrad og være interesseret i sprogteknologi og det danske sprog."
FI = "Haemme väitöskirjatutkijaa tutkimusryhmäämme. Tehtävä on määräaikainen ja sen kesto on neljä vuotta. Hakijalla tulee olla ylempi korkeakoulututkinto."


def test_german():
    assert detect_lang(DE) == "de"


def test_dutch():
    assert detect_lang(NL) == "nl"


def test_danish():
    assert detect_lang(DA) == "da"


def test_finnish():
    assert detect_lang(FI) == "fi"


def test_english_words_shared_with_dutch_do_not_count_as_dutch():
    assert detect_lang("PhD Fellow in Arctic Microbial Ecology. We seek a PhD fellow in Arctic microbial ecology. The position is for four years.") == "en"
