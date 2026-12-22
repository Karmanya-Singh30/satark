from satark.urls import find_links


def codes(msg):
    links = find_links(msg)
    assert links, f"no link found in {msg!r}"
    return links[0], {f.code for f in links[0].findings}


def test_official_domains_are_recognised():
    for msg, brand in [("visit https://www.onlinesbi.sbi", "State Bank of India"),
                       ("see www.hdfc.bank.in", "HDFC Bank"),
                       ("pay at https://echallan.parivahan.gov.in/index", "Parivahan (traffic challan)")]:
        link, c = codes(msg)
        assert link.official_for == brand and not c


def test_any_gov_in_or_bank_in_domain_is_trusted():
    assert codes("https://www.epfindia.gov.in/site")[0].official_for == "EPFO"
    assert "RBI-registered" in codes("https://www.examplebank.bank.in")[0].official_for


def test_brand_name_on_someone_elses_domain():
    link, c = codes("Update KYC: http://sbi-kyc-update.xyz/login")
    assert "brand_mismatch" in c and "risky_tld" in c and link.official_for is None


def test_official_name_used_as_a_subdomain_decoy():
    _, c = codes("Login hxxps://icicibank[.]com-secure[.]top/verify")
    assert "brand_mismatch" in c


def test_typosquats():
    assert "typosquat" in codes("go to hdfcbnak.com")[1]
    assert {"typosquat", "brand_mismatch"} & codes("go to lcicibank.com")[1]
    assert "brand_mismatch" in codes("Update your card at amaz0n-billing.com")[1]
    assert "brand_mismatch" in codes("Update at netfIix-billing.com")[1]  # capital I for l


def test_lookalike_letters_copying_an_official_site():
    link, c = codes("https://www.\u043enlinesbi.sbi/kyc")  # Cyrillic о
    assert "homograph_of_official" in c and link.official_for is None


def test_userinfo_trick_raw_ip_and_apk():
    assert {"userinfo_trick", "raw_ip"} <= codes("http://sbi.co.in@192.168.1.5/login")[1]
    assert "apk_download" in codes("get it: https://cdn-files.site/SBI_Rewards.apk")[1]
    assert "shortener" in codes("claim at bit.ly/3xYz")[1]


def test_ordinary_text_is_not_a_link():
    assert find_links("Pay Rs.500 by 10.30 a.m. e.g. tomorrow") == []
    assert find_links("आई.टी.आर. सत्यापन लम्बित है") == []
    assert find_links("training.com is a fine site")[0].findings == []
