"""Official web domains of brands and agencies that Indian scams most often copy.

Each brand has the registrable domains it really uses, and the words a scammer
would put in a fake link to borrow its name. Keep this list to domains you can
check on the brand's own site; a wrong entry here would mark a fake as genuine.
"""

from __future__ import annotations

BRANDS: dict[str, dict] = {
    "Google": {"domains": ["google.com", "google.co.in", "youtube.com", "gmail.com", "android.com", "g.co"],
               "keywords": ["google", "gmail"]},
    "Microsoft": {"domains": ["microsoft.com", "live.com", "outlook.com", "office.com", "microsoftonline.com",
                              "windows.com", "bing.com"],
                  "keywords": ["microsoft", "outlook", "office365", "windows"]},
    # Electricity companies (domains from a state-wise discom guide, Dec 2026; the
    # .gov.in ones are trusted as government sites anyway).
    "BESCOM": {"domains": ["bescom.karnataka.gov.in"], "keywords": ["bescom"]},
    "MSEDCL (Mahavitaran)": {"domains": ["mahadiscom.in"], "keywords": ["mahadiscom", "msedcl", "mahavitaran"]},
    "BSES Delhi": {"domains": ["bsesdelhi.com"], "keywords": ["bses", "bsesdelhi"]},
    "Tata Power-DDL": {"domains": ["tatapower-ddl.com"], "keywords": ["tatapowerddl"]},
    "TANGEDCO": {"domains": ["tangedco.gov.in"], "keywords": ["tangedco", "tneb"]},
    "WBSEDCL": {"domains": ["wbsedcl.in"], "keywords": ["wbsedcl"]},
    "State Bank of India": {
        "domains": ["sbi.co.in", "onlinesbi.sbi", "sbi.bank.in", "sbicard.com", "yonobusiness.sbi"],
        "keywords": ["sbi", "onlinesbi", "yono", "sbicard", "statebank"],
    },
    "HDFC Bank": {
        "domains": ["hdfcbank.com", "hdfc.bank.in", "hdfc.com"],
        "keywords": ["hdfc", "hdfcbank", "hdfcbk"],
    },
    "ICICI Bank": {
        "domains": ["icicibank.com", "icici.bank.in"],
        "keywords": ["icici", "icicibank"],
    },
    "Axis Bank": {
        "domains": ["axisbank.com", "axis.bank.in"],
        "keywords": ["axisbank"],
    },
    "Kotak Mahindra Bank": {
        "domains": ["kotak.com"],
        "keywords": ["kotak"],
    },
    "Punjab National Bank": {
        "domains": ["pnbindia.in", "pnb.bank.in"],
        "keywords": ["pnb", "pnbindia"],
    },
    "Bank of Baroda": {
        "domains": ["bankofbaroda.in", "bankofbaroda.com", "bankofbaroda.bank.in"],
        "keywords": ["bankofbaroda", "barodabank"],
    },
    "Canara Bank": {
        "domains": ["canarabank.com"],
        "keywords": ["canarabank", "canara"],
    },
    "Yes Bank": {
        "domains": ["yesbank.in", "yes.bank.in"],
        "keywords": ["yesbank"],
    },
    "Bandhan Bank": {
        "domains": ["bandhanbank.com", "bandhan.bank.in"],
        "keywords": ["bandhan"],
    },
    "Reserve Bank of India": {
        "domains": ["rbi.org.in"],
        "keywords": ["rbi", "reservebank"],
    },
    "NPCI / UPI": {
        "domains": ["npci.org.in", "bhimupi.org.in"],
        "keywords": ["npci", "bhimupi"],
    },
    "India Post": {
        "domains": ["indiapost.gov.in"],
        "keywords": ["indiapost", "indianpost", "speedpost"],
    },
    "Income Tax Department": {
        "domains": ["incometax.gov.in", "incometaxindia.gov.in"],
        "keywords": ["incometax", "itrefund", "taxrefund"],
    },
    "EPFO": {
        "domains": ["epfindia.gov.in"],
        "keywords": ["epfo", "epfindia"],
    },
    "UIDAI (Aadhaar)": {
        "domains": ["uidai.gov.in"],
        "keywords": ["uidai", "aadhaar", "aadhar"],
    },
    "Parivahan (traffic challan)": {
        "domains": ["parivahan.gov.in"],
        "keywords": ["parivahan", "echallan", "e-challan", "challan"],
    },
    "TRAI / DoT": {
        "domains": ["trai.gov.in", "dot.gov.in", "sancharsaathi.gov.in"],
        "keywords": ["trai", "sancharsaathi"],
    },
    "IRCTC": {
        "domains": ["irctc.co.in"],
        "keywords": ["irctc"],
    },
    "LIC": {
        "domains": ["licindia.in"],
        "keywords": ["licindia"],
    },
    "Paytm": {
        "domains": ["paytm.com", "paytmbank.com", "paytm.me", "paytmpayments.com", "paytm.bank.in"],
        "keywords": ["paytm"],
    },
    "PhonePe": {
        "domains": ["phonepe.com"],
        "keywords": ["phonepe"],
    },
    "Google Pay": {
        "domains": ["pay.google.com"],
        "keywords": ["googlepay", "gpay"],
    },
    "Amazon": {
        "domains": ["amazon.in", "amazon.com", "amzn.in", "amzn.to"],
        "keywords": ["amazon", "amzn"],
    },
    "Flipkart": {
        "domains": ["flipkart.com", "fkrt.it"],
        "keywords": ["flipkart"],
    },
    "FedEx": {
        "domains": ["fedex.com"],
        "keywords": ["fedex"],
    },
    "DHL": {
        "domains": ["dhl.com", "dhl.co.in"],
        "keywords": ["dhl"],
    },
    "Blue Dart": {
        "domains": ["bluedart.com"],
        "keywords": ["bluedart"],
    },
    "Delhivery": {
        "domains": ["delhivery.com"],
        "keywords": ["delhivery"],
    },
    "Airtel": {
        "domains": ["airtel.in", "airtel.com"],
        "keywords": ["airtel"],
    },
    "Jio": {
        "domains": ["jio.com"],
        "keywords": ["jio"],
    },
    "WhatsApp": {
        "domains": ["whatsapp.com", "wa.me"],
        "keywords": ["whatsapp"],
    },
    "Netflix": {
        "domains": ["netflix.com"],
        "keywords": ["netflix"],
    },
    "National Cybercrime Portal": {
        "domains": ["cybercrime.gov.in"],
        "keywords": ["cybercrime"],
    },
}

# Suffixes under which a name is registered one level down.
MULTI_LEVEL_SUFFIXES = {
    "co.in", "gov.in", "nic.in", "org.in", "net.in", "ac.in", "res.in", "edu.in",
    "bank.in", "fin.in", "firm.in", "gen.in", "ind.in",
    "co.uk", "org.uk", "com.au", "co.jp",
}

# Only the Government of India can register under these.
GOVERNMENT_SUFFIXES = {"gov.in", "nic.in"}
# Brand top-level domains: only the brand itself can register under these.
BRAND_TLDS = {"sbi": "State Bank of India"}
# Only RBI-regulated banks can register under bank.in, and NBFCs under fin.in.
REGULATED_SUFFIXES = {"bank.in", "fin.in"}

SHORTENERS = {
    "bit.ly", "tinyurl.com", "cutt.ly", "rb.gy", "is.gd", "t.ly", "shorturl.at",
    "tiny.cc", "ow.ly", "goo.gl", "s.id", "rebrand.ly", "t.co", "v.gd", "shorte.st",
    "bitly.com", "tinu.be", "u.to", "clck.ru", "qr.ae",
}

# Free hosting where anyone can make a page in a minute.
FREE_HOSTS = {
    "vercel.app", "netlify.app", "web.app", "firebaseapp.com", "github.io",
    "blogspot.com", "000webhostapp.com", "weebly.com", "wixsite.com", "glitch.me",
    "ngrok.io", "ngrok-free.app", "pages.dev", "workers.dev", "onrender.com",
    "herokuapp.com", "repl.co", "sites.google.com", "docs.google.com", "drive.google.com", "forms.gle", "carrd.co",
    "webflow.io", "framer.website", "my.canva.site", "godaddysites.com",
}

# TLDs that are cheap and rarely used by Indian banks or government.
RISKY_TLDS = {
    "xyz", "top", "icu", "buzz", "cfd", "sbs", "click", "link", "live", "online",
    "site", "shop", "vip", "club", "rest", "monster", "quest", "cyou", "bond",
    "tk", "ml", "ga", "cf", "gq", "work", "support", "help", "loan", "win",
    "mom", "lol", "pw", "cc", "su", "fun", "space", "website", "store", "today",
    "info", "biz", "asia", "life", "pro", "best", "cam",
}

# A broad set of TLDs used to recognise bare domains in text ("sbi-kyc.xyz").
KNOWN_TLDS = RISKY_TLDS | {
    "com", "in", "org", "net", "gov", "edu", "io", "co", "app", "dev", "me", "ai",
    "us", "uk", "ly", "gl", "gd", "at", "to", "it", "sbi", "bank", "news", "tech",
    "page", "ink", "one", "world", "cloud", "digital", "email", "group", "team",
    "services", "solutions", "today", "money", "finance", "cash", "credit", "tax",
    "id", "ru", "cn", "pk", "bd", "np", "lk", "ae", "sg", "my", "ph", "ng",
}
