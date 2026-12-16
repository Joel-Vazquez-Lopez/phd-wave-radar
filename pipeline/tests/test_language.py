from radar.extract.language import detect_lang

SV = "Vi söker en doktorand till vår forskargrupp. Du kommer att arbeta med att utveckla nya metoder och ska ha en examen på avancerad nivå."
EN = "We are looking for a PhD student to join our research group. You will work on developing new methods and should have a master's degree."


def test_swedish():
    assert detect_lang(SV) == "sv"


def test_english():
    assert detect_lang(EN) == "en"


def test_bilingual():
    assert detect_lang(SV + " " + EN) == "sv+en"
