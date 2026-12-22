from satark.normalize import evasion_report, fold


def test_homoglyphs_and_invisible_characters_fold_to_plain_text():
    msg = "Updаte yоur ac\u200bcount"  # Cyrillic а and о, zero-width space
    assert fold(msg).text == "update your account"


def test_digits_inside_words_are_read_as_letters():
    assert fold("Y0ur acc0unt w1ll be bl0cked, sh4re 0TP").text == "your account will be blocked, share otp"


def test_numbers_times_and_amounts_are_left_alone():
    text = fold("Pay Rs 500 at 10am, 4G pack, ref 2fa, 3rd floor").text
    assert "500" in text and "10am" in text and "4g" in text and "3rd" in text


def test_spaced_out_letters_are_joined_and_word_gaps_kept():
    assert fold("D e a r  c u s t o m e r").text == "dear customer"


def test_offsets_map_back_to_the_original_message():
    msg = "Hello, ac\u200bc0unt BL0CKED now"
    f = fold(msg)
    start = f.text.index("account blocked")
    s, e = f.span(start, start + len("account blocked"))
    assert msg[s:e] == "ac\u200bc0unt BL0CKED"


def test_evasion_report_names_tricks_in_plain_words():
    found = evasion_report("Updаte y0ur ac\u200bcount")
    assert any("another alphabet" in x for x in found)
    assert any("invisible" in x for x in found)
    assert any("digits" in x for x in found)


def test_hindi_text_is_not_mistaken_for_tricks():
    assert evasion_report("नि.व.25-26 के लिए आपका आई.टी.आर. सत्यापन लम्बित है") == []
    assert evasion_report("क्\u200dष") == []  # ZWJ is normal inside Devanagari
