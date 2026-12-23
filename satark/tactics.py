"""Detectors for the pressure tactics used in Indian message scams.

Each detector is a set of patterns written against the folded text (see
normalize.py), in English, Hinglish and Hindi. A detector reports the exact
words it matched, mapped back to the original message, so the person can see
why a message was flagged.
"""

from __future__ import annotations

import re
from dataclasses import dataclass, field

from .normalize import Folded


@dataclass
class Tactic:
    code: str
    name: str
    weight: float
    why: str  # one sentence a non-technical reader understands
    why_hi: str
    patterns: list[str]
    negatable: bool = False
    context: str | None = None  # must also appear somewhere in the message


@dataclass
class Hit:
    code: str
    name: str
    weight: float
    why: str
    why_hi: str
    spans: list[tuple[int, int]] = field(default_factory=list)
    quotes: list[str] = field(default_factory=list)


@dataclass
class Protective:
    """A genuine-looking safety line, like "never share your OTP"."""

    quote: str
    span: tuple[int, int]


# Words that, just before a credential word, mean the message is warning you.
_NEGATION = re.compile(
    r"(?<!\S)(?:do\s*not|don['’]?t|dont|never|not\s+to|must\s+not|should\s+not|avoid|na|mat|nahi|kabhi\s+(?:bhi\s+)?(?:na|mat)|"
    r"नहीं|न|मत)\s+(?:ever\s+|please\s+|kabhi\s+|bhi\s+)?$"
)
_NEGATION_INSIDE = re.compile(r"(?:\bdo\s*not\b|\bdon['’]?t\b|\bnever\b|\bmat\b|\bnahi\b|\bna\b|(?<!\S)न(?!\S)|मत)")

O = r"(?:otp|one\s*time\s*(?:password|code|pin)|o\.t\.p|verification\s+code|security\s+code|sms\s+code|\d[\s\-]*digit\s+code|ओटीपी)"
CRED = rf"(?:{O}|upi\s*pin|m-?pin|atm\s*pin|\bpin\b|secret\s+(?:number|code)|\d\s*digit\s+pin|cvv|password|passcode|card\s*(?:number|no|details)|expiry|net\s*banking\s*(?:id|password|details)|पिन|पासवर्ड)"
BANK = r"(?:bank\s+(?:account\s+)?(?:details?|information|info|number|no\b)|account\s+(?:number|details|no\b)|a/c\s+(?:number|no\b|details)|khata\s+(?:number|details?)|ifsc)"
ACCOUNT = r"(?:documents?|account|a/c|acct|khata|card|sim|mobile\s*number|number|kyc|pan|aadhaa?r|yono|wallet|upi\s*id|connection|service|profile|net\s*banking|banking|supply|खाता|सिम|कार्ड|नंबर)"
BLOCK = (r"(?:block(?:ed|ing)?|suspend(?:ed)?|deactivat(?:e|ed)|disconnect(?:ed)?|clos(?:e|ed)|freez(?:e|ed)|frozen|expir(?:e|ed|ing|y)|band|bandh|terminat(?:e|ed)|barred|"
         r"restrict(?:ed)?|bann?(?:ed)?|(?:put\s+)?(?:on\s+)?hold|paused?|stopped|switched\s+off|turned\s+off|cancel(?:l?ed)?|disabled|lapsed?|"
         r"बंद|ब्लॉक|निलंबित)")

TACTICS: list[Tactic] = [
    Tactic(
        "authority_claim", "Claims to be police or a government agency", 0.2,
        "Scammers pose as police, CBI, customs, TRAI or RBI so you obey without checking.",
        "ठग पुलिस, सीबीआई, कस्टम, ट्राई या आरबीआई बनकर बात करते हैं ताकि आप बिना जाँचे बात मान लें।",
        [
            r"\b(?:cbi|ncb|enforcement\s+directorate|narcotics|customs?\s+(?:department|officer|dept)|cyber\s*(?:cell|crime\s+(?:branch|department|police))|crime\s+branch|police\s+(?:station|officer|department|commissioner)|mumbai\s+police|delhi\s+police|trai|telecom\s+regulatory|department\s+of\s+telecom|\bdot\b\s+(?:officer|department)|reserve\s+bank|\brbi\b|income\s*tax\s+(?:department|officer|dept)|supreme\s+court|high\s+court|\bjudge\b|interpol|fedex\s+(?:officer|executive))",
            r"(?:पुलिस|सीबीआई|कस्टम|साइबर\s*सेल|क्राइम\s*ब्रांच|आयकर\s*विभाग|ट्राई)",
        ],
    ),
    Tactic(
        "legal_threat", "Threatens arrest or a legal case", 0.45,
        "Real police never arrest anyone over a phone or video call, and there is no such thing as a “digital arrest”.",
        "असली पुलिस फ़ोन या वीडियो कॉल पर किसी को गिरफ्तार नहीं करती। “डिजिटल अरेस्ट” जैसी कोई चीज़ नहीं होती।",
        [
            r"\b(?:digital(?:ly)?\s+arrest(?:ed)?|arrest\s+warrant|warrant\s+(?:has\s+been\s+)?issued|you\s+(?:will\s+be|are\s+being|are)\s+arrested|under\s+arrest|non[\s\-]?bailable|fir\s+(?:has\s+been\s+)?(?:registered|lodged|filed)|case\s+(?:has\s+been\s+)?(?:registered|filed|booked)\s+against|money\s+laundering|drugs?\s+trafficking|narcotics\s+(?:department|bureau|control)|\bncb\b|misuse\s+hua|(?:aadhaa?r|sim|card|number)\s+(?:\w+\s+){0,3}misuse\s+(?:hua|ho\s+raha|kiya)|illegal\s+(?:parcel|package|items|activities|transactions)|drugs?\s+(?:were\s+)?found|(?:contains?|containing|with)\s+(?:\w+\s+){0,2}(?:mdma|drugs|narcotics|ganja|heroin|fake\s+passports?)|(?:mdma|narcotics)\s+(?:found|in\s+(?:the|your)\s+(?:parcel|package))|legal\s+action\s+will\s+be\s+taken|video\s+(?:call\s+)?(?:verification|statement|investigation|enquiry|inquiry)|giraftar|giraftari|police\s+custody|hirasat|case\s+khatam|fir\s+ho\s+ja(?:a)?yegi|fir\s+darj|warna\s+(?:\w+\s+){0,2}(?:case|fir|police|jail|arrest|giraftar|kanooni|legal))",
            r"(?:गिरफ्तार|गिरफ़्तार|डिजिटल\s*अरेस्ट|वारंट|मनी\s*लॉन्ड्रिंग|एफआईआर|कानूनी\s*कार्रवाई)",
        ],
    ),
    Tactic(
        "credential_request", "Asks for your OTP, PIN or card details", 0.45,
        "No bank, government office or delivery company ever needs your OTP, PIN or CVV.",
        "कोई भी बैंक, सरकारी दफ़्तर या कूरियर कंपनी कभी आपका ओटीपी, पिन या सीवीवी नहीं माँगती।",
        [
            rf"\b(?:share|sharing|send|sending|tell|give|giving|provide|providing|enter|forward|confirm|reply\s+with|read\s+out|batao|bataye|bataiye|bhejo|bheje|bhejiye|de\s*do|dijiye)\b\W+(?:\w+\W+){{0,5}}{CRED}",
            rf"{CRED}\W+(?:\w+\W+){{0,3}}(?:share|send|bhej|bata|batao|bataye|bataiye|de\s*do|dijiye|batayein|भेजें|बताएं|बताइए|दें)",
        ],
        negatable=True,
    ),
    Tactic(
        "kyc_update", "Asks you to update KYC, PAN or Aadhaar", 0.45,
        "Banks never ask you to update KYC, PAN or Aadhaar through a link or a phone call. Updates happen in the bank's own app or at a branch.",
        "बैंक कभी लिंक या फ़ोन कॉल से केवाईसी, पैन या आधार अपडेट करने को नहीं कहते। यह बैंक के अपने ऐप या शाखा में होता है।",
        [
            r"\b(?:verify|update|complete|link|upload|refresh|renew|re-?verify|revalidate|confirm|validate)\s+(?:your\s+)?(?:pan\s*card\s+|pan\s+card\s+)?(?:e-?kyc|r?e?kyc|rkyc|pan|pancard|aadhaa?r|documents?|e-?verification)\b",
            r"\b(?:re-?|r|e-?)?kyc\s+(?:update|verification|pending|expired|incomplete|is\s+pending|has\s+(?:been\s+)?(?:expired|suspended))\b",
            r"(?:केवाईसी|पैन|आधार)\s*(?:अपडेट|वेरिफाई|सत्यापन)",
        ],
        negatable=True,
    ),
    Tactic(
        "upi_receive_trick", "Tells you to enter your UPI PIN to receive money", 0.6,
        "You never need to enter a UPI PIN or scan a QR code to receive money. Entering it sends money out of your account.",
        "पैसे पाने के लिए कभी यूपीआई पिन डालने या क्यूआर कोड स्कैन करने की ज़रूरत नहीं होती। पिन डालते ही पैसे आपके खाते से चले जाते हैं।",
        [
            r"\b(?:enter|put|type|dalo|daalo|daliye|dalein)\b\W+(?:\w+\W+){0,3}(?:upi\s*)?pin\W+(?:\w+\W+){0,4}(?:to\s+)?(?:receive|get|accept|claim|credit|paane|pane|milega|prapt)",
            r"\b(?:scan|approve|accept)\b\W+(?:\w+\W+){0,4}(?:to\s+)?(?:receive|get|claim)\s+(?:the\s+|your\s+)?(?:money|amount|payment|refund|cashback|prize|rs|₹)",
            r"\b(?:to\s+)?(?:receive|get|claim|accept)\b\W+(?:\w+\W+){0,6}(?:enter|put|type)\s+(?:your\s+)?(?:upi\s*)?pin\b",
            r"\b(?:paise|paisa|refund|cashback|amount|inaam)\s+(?:paane|pane|lene|milne|receive\s+karne)\s+ke\s+liye\b\W+(?:\w+\W+){0,4}(?:upi\s*)?pin",
            r"\b(?:1|ek|one)\s+(?:rupee|rupaya|rupay|re|rs)\b\W+(?:\w+\W+){0,6}(?:qr|scan|check|verify|bhej)",
            r"\bqr\b\W+(?:\w+\W+){0,3}scan\b\W+(?:\w+\W+){0,6}(?:paise|payment|amount|advance|milega|aa\s+jayega)",
            r"\bcollect\s+request\b\W+(?:\w+\W+){0,6}(?:receive|refund|cashback|credit)",
            r"(?:पैसे|राशि|रिफंड|कैशबैक)\s*(?:प्राप्त|पाने)\s*(?:\S+\s+){0,6}(?:upi\s*)?(?:पिन|pin)",
            r"\brefund\b\W+(?:\w+\W+){0,10}(?:scan\s+(?:the\s+)?qr|enter\s+(?:your\s+)?(?:upi\s*)?pin)",
            r"\b(?:receive|accept|claim)\s+karne\s+ke\s+liye\b\W+(?:\w+\W+){0,4}(?:upi\s*)?pin",
            r"\b(?:upi\s*)?pin\s+(?:daalein|dalein|daalo|dalo|daaliye|daliye|enter\s+kar(?:ein|o|iye|e))\b\W+(?:\w+\W+){0,6}(?:receive|milenge|milega|aa\s+jayenge|credit)",
        ],
    ),
    Tactic(
        "control_app", "Asks you to install an app or share your screen", 0.5,
        "Screen-sharing apps and app files sent over chat let scammers read your OTPs and control your phone.",
        "स्क्रीन शेयर करने वाले ऐप और चैट पर भेजी गई ऐप फ़ाइल से ठग आपके ओटीपी पढ़ सकते हैं और फ़ोन चला सकते हैं।",
        [
            r"\b(?:any\s*desk|team\s*viewer|quick\s*support|rust\s*desk|airdroid|ammyy|ultraviewer|alpemix)\b",
            r"\bshare\s+(?:your\s+)?screen\b|\bscreen\s*shar(?:e|ing)\b",
            r"\.apk\b|\bapk\s+(?:file|download|link)|\bdownload\s+(?:the\s+|this\s+)?apk\b",
            r"\b(?:install|download)\s+(?:the\s+|this\s+|our\s+)?(?:app|application)\b\W+(?:\w+\W+){0,6}(?:kyc|update|refund|reward|verify|bill|complaint|support)",
        ],
    ),
    Tactic(
        "click_bait", "Pushes you to click a link to update or claim", 0.3,
        "Banks and government offices ask you to use their official app or website, not a link in a message.",
        "बैंक और सरकारी दफ़्तर संदेश के लिंक से नहीं, अपने आधिकारिक ऐप या वेबसाइट से काम करने को कहते हैं।",
        [
            r"\b(?:click|tap|visit|open|go\s+to)\s+(?:on\s+)?(?:here|the\s+(?:below\s+)?(?:link|page|portal|url)|this\s+(?:link|page|portal|url)|below\s+(?:link|page|portal|url)|the\s+(?:link|page|portal|url)\s+below|link|portal|url)\b\W+(?:\w+\W+){0,6}(?:update|claim|redeem|verify|kyc|receive|avoid|activate|unblock|submit|get|register|pre-?register|apply|fill)",
            r"\b(?:update|claim|redeem|verify|convert|unblock|activate|submit|refresh|renew|confirm|validate)\b\W+(?:\w+\W+){0,8}(?:by\s+)?(?:click(?:ing)?|tap(?:ping)?|open(?:ing)?|visit(?:ing)?)\s+(?:on\s+)?(?:here|the\s+(?:link|page|portal|url)|this\s+(?:link|page|portal|url)|below)",
            r"\b(?:link\s+pe|link\s+par)\s+click\b|लिंक\s*पर\s*क्लिक|click\s*करें",
            r"\b(?:download|view|check)\s+(?:the\s+|your\s+)?(?:receipt|challan|details|status|file|document|invoice)\s+(?:from|on|at|via|using)\s+(?:the\s+)?(?:link|below)",
            r"\b(?:verify|confirm|fill(?:\s+in)?|update|submit)\s+(?:your\s+)?(?:few|some|the)?\s*(?:details|detail|information|info)\b\W+(?:\w+\W+){0,4}(?:now|here|link|below|to\s+(?:check|receive|get|avoid|continue))",
        ],
        negatable=True,
    ),
    Tactic(
        "account_threat", "Says your account, card or SIM will be blocked", 0.3,
        "Threats that your account or SIM will be blocked are made up to rush you into acting.",
        "खाता या सिम बंद होने की धमकी इसलिए दी जाती है ताकि आप जल्दबाज़ी में कदम उठाएँ।",
        [
            rf"\b{ACCOUNT}\W+(?:\w+\W+){{0,5}}(?:will\s+be|has\s+been|have\s+been|has|have|is\s+being|is|are|get|ho\s+jayega|ho\s+jaega|kar\s+diya\s+jayega|hoga)\s+(?:temporarily\s+|permanently\s+)?{BLOCK}",
            rf"\b{BLOCK}\b\W+(?:\w+\W+){{0,3}}(?:your\s+)?{ACCOUNT}\b\W+(?:\w+\W+){{0,4}}(?:today|tonight|within|in\s+\d|by|immediately)",
            rf"\b{ACCOUNT}\W+(?:\w+\W+){{0,4}}{BLOCK}\s+(?:ho\s+ja(?:a)?yega|ho\s+jaega|kar\s+diya\s+ja(?:a)?yega|hoga|kar\s+denge)",
            r"(?:खाता|सिम|कार्ड|नंबर|अकाउंट|एकाउंट|केवाईसी)\W+(?:\S+\W+){0,4}(?:बंद|ब्लॉक|सस्पेंड)",
        ],
    ),
    Tactic(
        "electricity", "Says your electricity will be cut tonight", 0.5,
        "Electricity boards do not send personal numbers to call about a cut tonight; this is a known bill scam.",
        "बिजली विभाग आज रात कनेक्शन काटने के लिए किसी निजी नंबर पर फ़ोन करने को नहीं कहता। यह जाना-माना बिल ठगी का तरीका है।",
        [
            r"\b(?:electricity|electric|power|bijli|light|current)\b\W+(?:\w+\W+){0,6}(?:disconnect(?:ed|ion)?|cut|kat|kaat|band|stopped|switched\s+off|turned\s+off|suspended)\b",
            r"\b(?:previous\s+month(?:'s)?\s+bill|last\s+month(?:'s)?\s+bill)\s+(?:was\s+)?not\s+update[d]?",
            r"\b(?:electricity|power|bijli)\s+bill\b\W+(?:\w+\W+){0,8}(?:avoid|prevent|stop)\s+(?:power\s+|supply\s+)?(?:disconnection|cut|being\s+disconnected)",
            r"\b(?:meter|supply|connection)\b\W+(?:\w+\W+){0,3}(?:band|cut|kat|kaat|disconnect(?:ed)?|expired)\b",
            r"(?:बिजली|विद्युत)\W+(?:\S+\W+){0,9}(?:कट|काट|बंद)",
            r"(?:कनेक्शन|बिल)\W+(?:\S+\W+){0,4}(?:कट|काट)\S*\W+(?:\S+\W+){0,6}(?:बिजली|विद्युत)",
        ],
        context=r"\b(?:bill|officer|tonight|aaj\s+raat|contact|call|sampark|update)\b|बिल|अधिकारी|आज\s*रात|संपर्क|कॉल",
    ),
    Tactic(
        "urgency", "Rushes you", 0.15,
        "A deadline of minutes or hours is there to stop you from checking with someone.",
        "मिनटों या घंटों की समय-सीमा इसलिए दी जाती है ताकि आप किसी से पूछ न सकें।",
        [
            r"\b(?:immediately|urgent(?:ly)?|right\s+now|asap|act\s+now|quickly|without\s+(?:any\s+)?delay|at\s+the\s+earliest|last\s+(?:chance|date|day|warning|reminder)|final\s+(?:notice|warning|reminder)|within\s+\d+\s*(?:hours?|hrs?|minutes?|mins?)|in\s+(?:the\s+)?next\s+\d+\s*(?:hours?|hrs?|minutes?|mins?)|tonight|today\s+(?:itself|only|before)|before\s+\d{1,2}(?:[:.]\d{2})?\s*(?:am|pm)|turant|abhi\s+ke\s+abhi|jaldi)\b",
            r"(?:तुरंत|अभी|आज\s*रात|जल्दी|अंतिम\s*चेतावनी)",
        ],
    ),
    Tactic(
        "payment_request", "Asks you to pay a fee or transfer money", 0.25,
        "Being asked to pay first, to unlock a prize, job, refund or parcel, is the core of most scams.",
        "इनाम, नौकरी, रिफंड या पार्सल पाने के लिए पहले पैसे माँगना ज़्यादातर ठगी का असली मकसद होता है।",
        [
            r"\b(?:processing|registration|clearance|verification|activation|delivery|redelivery|handling|customs|security|insurance|tax|gst|service|joining|release)\s+(?:fee|fees|charge|charges|deposit|amount|duty|cost)\b",
            r"\b(?:refundable|security)\s+deposit\b",
            r"\bgift\s*cards?\b\W+(?:\w+\W+){0,10}(?:codes?|scratch|send\s+(?:me\s+)?(?:the\s+)?(?:codes?|pictures?|photos?))",
            r"\b(?:pay|transfer|deposit|send|clear|settle)\s+(?:a\s+|the\s+|an\s+|small\s+|your\s+)?(?:amount|rs\.?|₹|inr|money|fine|penalty|fee|charge|dues|\d[\d,]*)",
            r"\b(?:paise|payment)\s+(?:bhej|kar|jama)",
            r"\b(?:fees?|fine|charge|jurmana|shulk|paise|paisa|amount|rs\.?|₹|\d[\d,]*)\s+(?:\w+\s+){0,3}(?:bharo|bhariye|bhar\s+do|jama\s+karo|jama\s+kare|bhej\s+do|bhejo|bhejiye|transfer\s+karo|daal\s+do)\b",
            r"(?:शुल्क|फीस|जुर्माना)\W+(?:\S+\W+){0,3}(?:भरें|जमा|भेजें|दें)",
        ],
    ),
    Tactic(
        "prize_bait", "Promises a prize, lottery or reward", 0.4,
        "You can't win a lottery or lucky draw you never entered, and KBC never contacts winners on WhatsApp.",
        "जिस लॉटरी या लकी ड्रॉ में आपने हिस्सा नहीं लिया उसे आप जीत नहीं सकते। केबीसी कभी व्हाट्सऐप पर विजेता से संपर्क नहीं करता।",
        [
            r"\b(?:lottery|lucky\s+draw|jackpot|kbc|kaun\s+banega|bumper\s+prize|cash\s+prize|lucky\s+winner|inaam|jeeta|jeete)\b",
            r"\b(?:you\s+(?:have\s+|'ve\s+)?won|winner)\b\W+(?:\w+\W+){0,8}(?:rs\.?|₹|inr|lakh|lac|crore|cash|car|iphone|bike|scooty|prize|gift|reward|cashback|amount|money|claim)",
            r"\bcongratulations?\b\W+(?:\w+\W+){0,8}(?:prize|lottery|reward|cashback|gift|lucky|rs\.?|₹|lakh|crore|cash)",
            r"\b(?:reward\s+)?points?\b\W+(?:\w+\W+){0,6}(?:expir|redeem|worth|convert)",
            r"\b(?:convert|redeem)\s+(?:your\s+)?(?:reward\s+)?points?\b",
            r"\b(?:provide|give|giving|providing|credit)\s+(?:rs\.?|₹|inr)\s?[\d,]+\s+(?:to\s+)?(?:each|every|all)\s+(?:individual|citizen|person|user|indian)s?\b",
            r"\bfree\s+(?:recharge|laptop|scooty|mobile|data|gift)s?\b|\bwill\s+give\s+out\s+\d+\s+gifts\b",
            r"\b(?:under|from)\s+(?:the\s+)?(?:pm|prime\s+minister|govt\.?|government|pradhan\s+mantri)\s+(?:\w+\s+){0,2}(?:yojana|scheme)\b",
            r"(?:लॉटरी|इनाम|विजेता|बधाई\s*हो|केबीसी|लकी\s*ड्रॉ)",
            r"(?:योजना)\W+(?:\S+\W+){0,4}(?:भत्ता|राशि|रुपए|रुपये)",
        ],
    ),
    Tactic(
        "job_bank_details", "Asks for bank details for a job offer", 0.5,
        "Employers do take bank details, but after you have joined, through their own portal or office. Check the company on its official website before sending anything.",
        "कंपनियाँ बैंक की जानकारी नौकरी शुरू होने के बाद अपने पोर्टल या दफ़्तर में लेती हैं। कुछ भी भेजने से पहले कंपनी को उसकी आधिकारिक वेबसाइट पर जाँचें।",
        [
            # English: the verb must sit next to "your", so "we will send Rs 500 to your account" is not a request
            rf"(?<!don't need to )(?<!don’t need to )(?<!dont need to )(?<!do not need to )\b(?:share|send|provide|submit|give|forward|reply\s+with|need|require)\s+(?:(?:us|me)\s+(?:with\s+)?)?(?:(?:your|ur)\s+(?:(?!to\b)[^\s.!?]+\s+){{0,4}}?{BANK}|bank\s+(?:account\s+)?details)(?!\w*(?:\s+(?:account|details?|numbers?|info\w*))*\s*(?:on|in|through|via)\s+(?:the|our)\s+(?:employee|hr|payroll)\s+portal\b)",
            # Hinglish: "apna bank details ... bhejiye" (imperatives only: "bhej di hai" means already sent)
            rf"\b(?:apn[aei]|aapk[aei])\s+(?:[^\s.!?]+\s+){{0,4}}?{BANK}(?:\s+(?!(?:mat|na|nahi)\b)[^\s.!?]+){{0,5}}?\s+(?:bhej(?:o|e|iye|en|ein|\s*(?:do|de|den|dijiye)|na\s+(?:hoga|padega|hai))\b|bata(?:o|iye|ye|en|ein|\s*(?:do|dijiye|den))\b|(?:share|send)\s*(?:kare|karo|karein|karen|kijiye|kar\s*do)\b|de\s*do\b|dijiye\b)",
            # Hindi
            r"(?:बैंक\s+(?:(?:खाता|खाते|अकाउंट)\s+)?(?:(?:की|का)\s+)?(?:खाता|खाते|अकाउंट|डिटेल|विवरण|जानकारी|नंबर)|खाता\s+(?:नंबर|संख्या|विवरण)|अकाउंट\s+नंबर)[^\s.!?।]*(?:\s+(?!(?:नहीं|ना|मत|न)(?!\S))[^\s.!?।]+){0,6}?\s+(?:भेजें|भेजिए|भेजिये|भेजो|भेज\s+(?:दें|दीजिए|दीजिये|दो)|भेजना\s+(?:होगा|पड़ेगा|है)|बताएं|बताएँ|बताइए|बताओ|दें|दीजिए|दीजिये|साझा\s+करें|शेयर\s+करें)",
        ],
        negatable=True,
        # only in a message about being hired: friends, landlords and payroll teams ask for account numbers too
        context=r"(?<!\d)(?<!\d )\bhr\b|\b(?:selected|selection|shortlisted|hired|hiring|recruit\w*|appointed|offer\s+letter|joining|resume|candidate|(?<!good )(?<!great )(?<!nice )job|interview|vacancy|naukri)\b|नौकरी|चयन|भर्ती|इंटरव्यू|एचआर",
    ),
    Tactic(
        "task_job", "Offers easy money for online tasks", 0.5,
        "Paid tasks like liking videos or rating hotels start with small payouts, then ask you to deposit money you never get back.",
        "वीडियो लाइक करने या होटल रेटिंग जैसे काम शुरू में थोड़े पैसे देते हैं, फिर ऐसी रकम जमा करवाते हैं जो कभी वापस नहीं मिलती।",
        [
            r"\b(?:part[\s\-]?time|work\s+from\s+home|wfh|home[\s\-]based)\s+(?:job|work|opportunity|income)",
            r"\b(?:earn|income|salary|kamaye|kamao)\b\W+(?:\w+\W+){0,4}(?:rs\.?|₹|inr)?\s?[\d,]{3,}\s*(?:/-)?\s*(?:per\s+day|daily|a\s+day|/day|roz|rozana|per\s+hour)",
            r"\b(?:like|subscribe|rate|review)\s+(?:youtube\s+)?(?:videos?|channels?|hotels?|restaurants?|products?|movies?)\b\W+(?:\w+\W+){0,8}(?:earn|paid|payment|rs|₹|commission|income)",
            r"\b(?:prepaid|merchant|vip)\s+tasks?\b|\btelegram\s+(?:task|group|job)\b|\btask\s+(?:based|completion)\b",
            r"(?:\b(?:earn|get|paid)\s+)?(?:rs\.?\s?|₹|inr\s?)[\d,]+\s*(?:/-)?\s*(?:per|for\s+(?:each|every)|each)\s+(?:review|rating|like|task|video|follow)\b",
            r"\b(?:earn|get|paid)\s+[\d,]+\s*(?:/-)?\s*(?:per|for\s+(?:each|every)|each)\s+(?:review|rating|like|task|video|follow)\b",
            r"\b(?:rating|reviewing|liking)\s+(?:google\s+maps\s+|youtube\s+)?(?:restaurants?|hotels?|videos?|products?|places)\b\W+(?:\w+\W+){0,8}(?:paid|earn|rs|₹|money|income)",
            r"\b(?:rate|review|like)\s+(?:\w+\s+){0,2}on\s+(?:google\s+maps|youtube|instagram|amazon)\b\W+(?:\w+\W+){0,6}(?:earn|from\s+home|paid|rs|₹|daily)",
            r"(?:घर\s*बैठे|पार्ट\s*टाइम)\W+(?:\S+\W+){0,4}(?:कमाएं|कमाई|नौकरी)",
        ],
    ),
    Tactic(
        "investment", "Promises guaranteed or very high returns", 0.45,
        "No genuine investment guarantees fixed high returns or doubles your money quickly.",
        "कोई भी असली निवेश तय ऊँचा मुनाफ़ा या जल्दी पैसा दोगुना करने की गारंटी नहीं देता।",
        [
            r"\b(?:guaranteed|assured|fixed|risk[\s\-]?free)\s+(?:\d{1,4}\s?%\s+)?(?:returns?|profits?|income)\b",
            r"\b(?:\d{1,4}\s?%\s+)?(?:returns?|profits?)\s+(?:are\s+|is\s+)?(?:guaranteed|assured|fixed)\b",
            r"\b(?:usdt|usdc|tether)\b|\b(?:invest|trade|trading)\s+(?:in\s+)?crypto\b\W+(?:\w+\W+){0,10}(?:start|join|deposit|platform|teach|guide|uncle|profit)",
            r"\bmlm\b|\bjoin(?:ing)?\s+(?:fee|with\s+(?:just\s+|only\s+)?(?:rs\.?\s?|₹)\s?[\d,]+)|\badd\s+\d+\s+(?:more\s+)?(?:friends|members|people|persons)\b",
            r"\b(?:double|triple)\s+(?:your\s+)?(?:money|investment|amount)\b|\bpaisa\s+double\b",
            r"\b\d{2,4}\s?%\s+(?:returns?|profit)\b\W+(?:\w+\W+){0,3}(?:daily|weekly|monthly|in\s+\d+\s+days)",
            r"\b(?:stock|trading|share\s+market|crypto|ipo)\s+(?:tips|vip\s+group|signals|allotment\s+guaranteed)\b",
            r"(?:पैसा\s*दोगुना|गारंटीड\s*रिटर्न|निश्चित\s*मुनाफ़ा)",
            r"\b(?:make|making|earn|earning|get)\s+\d{1,3}\s?%\s+(?:\w+\s+)?(?:daily|weekly|monthly|every\s+(?:day|week|month)|a\s+(?:day|week|month))",
            r"\b(?:crypto|bitcoin|forex|gold|stock|trading)\b\W+(?:\w+\W+){0,6}(?:teach|guide|mentor|show)\s+you\b",
            r"\b(?:teach|guide|mentor|show)\s+you\b\W+(?:\w+\W+){0,6}(?:crypto|bitcoin|forex|gold|stock|trading|invest)",
            r"\b(?:trading|investment|crypto|forex|gold)\s+(?:app|platform)\b\W+(?:\w+\W+){0,6}(?:guide|teach|help|join|start)",
            r"\bstart\s+with\s+(?:just\s+)?(?:\$|rs\.?\s?|₹|usd\s?)\d+\s+on\s+(?:my|our)\s+(?:platform|app|site)",
            r"\b(?:made|earned|profit(?:ed)?\s+of)\s+(?:rs\.?\s?|₹)?[\d.,]+\s*(?:k|lakh|lac|lakhs|crore)?\b\W+(?:\w+\W+){0,8}(?:teach|guide|show|mentor|join|invest|crypto|trading)",
        ],
    ),
    Tactic(
        "refund_trick", "Says money was sent by mistake and asks you to return it", 0.5,
        "A “wrong transfer” message is a trick: check your bank statement in the bank's own app. Often nothing was ever sent.",
        "“गलती से पैसे भेज दिए” वाला संदेश एक चाल है। बैंक के अपने ऐप में स्टेटमेंट देखें, अक्सर कोई पैसा आया ही नहीं होता।",
        [
            r"\b(?:sent|transferred|credited|bhej\s+diye|aa\s+gaye)\b\W+(?:\w+\W+){0,6}(?:by\s+mistake|mistakenly|wrongly|galti\s+se)|\b(?:mistakenly|by\s+mistake|galti\s+se)\b\W+(?:\w+\W+){0,6}(?:sent|transferred|credited|bhej)",
            r"\b(?:please\s+)?(?:return|refund|send\s+back|wapas\s+kar|wapas\s+bhej)\w*\b\W+(?:\w+\W+){0,6}(?:mistake|wrong|galti)",
            r"(?:गलती\s*से)\W+(?:\S+\W+){0,5}(?:भेज|ट्रांसफर|आ\s*गए)",
        ],
    ),
    Tactic(
        "loan_bait", "Offers a loan that is already approved or credited", 0.35,
        "Real lenders don't send “loan credited” or “pre-approved, no documents” messages that ask you to pay a fee or tap a link.",
        "असली लोन देने वाले “लोन क्रेडिट हो गया” या “बिना कागज़ के मंज़ूर” जैसे संदेश भेजकर फीस या लिंक नहीं माँगते।",
        [
            r"\b(?:instant\s*loan|personal\s+loan|loan)\b\W+(?:\w+\W+){0,6}(?:credited|pre[\s\-]?approved|approved|sanctioned|disbursed)\b",
            r"\bpre[\s\-]?approved\b\W+(?:\w+\W+){0,4}(?:loan|credit|limit)\b",
            r"\bcredit\s+card\b\W+(?:\w+\W+){0,8}(?:dispatch(?:ed)?|ready\s+to\s+dispatch|will\s+be\s+delivered)\b",
            r"\b(?:without|no)\s+(?:any\s+)?(?:documents?|cibil|credit\s+check)\b",
        ],
    ),
    Tactic(
        "stock_tips", "Sells stock tips or trading calls", 0.4,
        "Paid “sure-shot” trading calls on SMS or WhatsApp are not registered advice, and the profits they show are made up.",
        "एसएमएस या व्हाट्सऐप पर पैसे लेकर दी जाने वाली “पक्की” ट्रेडिंग टिप्स पंजीकृत सलाह नहीं होतीं, और दिखाया गया मुनाफ़ा झूठा होता है।",
        [
            r"\bbuy\b\W+\w*\d+\w*\W+(?:\w+\W+){0,2}(?:tg|target|tgt)\b",
            r"\b(?:all\s+)?targets?\s+(?:done|achieved|hit)\b",
            r"\b(?:banknifty|bank\s+nifty|nifty|operator)\s+(?:trade|call|tips?|jackpot)\b|\bjackpo(?:r)?t\s+(?:call|service|trade)\b",
            r"\bprofit\s+(?:of\s+)?(?:rs\.?\s?)?[\d.,]+\s*(?:k|lakh|lac)?\s*(?:daily|per\s+day|per\s+month|monthly)\b",
            r"\b(?:sebi\s+registered|advisory)\b\W+(?:\w+\W+){0,8}(?:pay|join|earn|profit)",
        ],
    ),
    Tactic(
        "secrecy", "Tells you to keep it secret or stay on the call", 0.35,
        "Being told not to tell family or the bank, or not to hang up, is how scammers stop anyone from warning you.",
        "परिवार या बैंक को न बताने, या फ़ोन न काटने को कहना इसलिए होता है ताकि कोई आपको सावधान न कर सके।",
        [
            r"\b(?:do\s*not|don['’]?t|dont|never)\s+(?:tell|inform|share\s+this\s+with|discuss\s+(?:this\s+)?with)\s+(?:anyone|anybody|your\s+family|family|friends|the\s+bank|bank|police|others)",
            r"\b(?:keep\s+(?:this|it)\s+(?:confidential|secret)|strictly\s+confidential|national\s+secret|kisi\s+ko\s+(?:mat|na|nahi)\s+bata\w*|(?:papa|mummy|mom|dad|ghar\s+(?:pe|par|mein)|family|bank)\s+(?:ko|walo\s+ko)\s+(?:mat|na|nahi)\s+bata\w*|(?:don['’]?t|dont|do\s+not)\s+tell\s+(?:mom|dad|papa|mummy|anyone\s+at\s+home))",
            r"\b(?:do\s*not|don['’]?t|dont)\s+(?:disconnect|cut|end)\s+(?:the\s+)?(?:call|video\s+call)|stay\s+on\s+(?:the\s+)?(?:video\s+)?call|keep\s+(?:your\s+)?camera\s+on",
            r"(?:किसी\s*को\s*(?:न|मत)\s*बता|गोपनीय\s*रख|कॉल\s*(?:न|मत)\s*काट)",
            r"\b(?:phone|call|video\s+call)\s+(?:mat|na|nahi)\s+(?:kaat|kat|kaatna|katna|kaatiye|kaato|kato|band\s+kar)\w*",
        ],
    ),
    Tactic(
        "family_emergency", "Pretends to be family or a friend in trouble", 0.5,
        "A relative “on a new number” who needs money urgently should be called on their old number first.",
        "“नए नंबर” से पैसे माँगने वाले रिश्तेदार को पहले उनके पुराने नंबर पर फ़ोन करके पक्का करें।",
        [
            r"\b(?:this\s+is\s+my\s+new\s+number|my\s+(?:old\s+)?(?:phone|number)\s+(?:is\s+|got\s+|has\s+)?(?:lost|broken|broke|stolen|not\s+working|fell\s+in\s+(?:the\s+)?water|damaged)|mera\s+naya\s+number|naya\s+number\s+hai|ye\s+mera\s+naya\s+number)\b",
            r"\b(?:hi|hello)\s+(?:mom|mum|mummy|maa|dad|papa|uncle|aunty|bhaiya|didi)\b\W+(?:\w+\W+){0,12}(?:urgent|money|paise|send|transfer|hospital|accident|emergency)",
            r"(?:यह\s*मेरा\s*नया\s*नंबर|मेरा\s*नया\s*नंबर)",
            r"\b(?:accident|hospital)\b\W+(?:\w+\W+){0,12}(?:bhejo|bhej\s+do|bhej\s+de|transfer\s+kar|send\s+(?:me\s+)?(?:rs|₹|money|\d)|maang\s+rahe|chahiye)\b",
            r"(?:एक्सीडेंट|दुर्घटना|अस्पताल)\s*(?:\S+\s+){0,12}(?:भेजो|भेज\s*दो|भेजें|रुपये|पैसे|चाहिए)",
            r"\b(?:papa|mummy|maa|bhai|bhaiya|didi|beta|son|daughter|husband|wife|father|mother)\b\W+(?:\w+\W+){0,3}(?:(?:ka|ki|ke|has\s+(?:had\s+)?an?|met\s+with\s+an?)\s+(?:accident|hospital|arrest)\w*|(?:has\s+been|was|got)\s+(?:arrested|detained|caught|picked\s+up))\W+(?:\w+\W+){0,12}(?:bhejo|bhej\s+do|send|transfer|paise|money|rs|₹|\d{4,})",
            r"\b(?:stuck|stranded|lost\s+my\s+wallet|wallet\s+(?:lost|stolen)|phone\s+(?:lost|stolen))\b\W+(?:\w+\W+){0,12}(?:gpay|upi|send|transfer|paise|money|rs|₹)",
        ],
        context=r"\b(?:money|paise|paisa|send|transfer|bhej|bhejo|urgent|urgently|hospital|accident|emergency|gpay|upi|fees?|rs|loan|help|pay|bill|recharge|\d{4,})\b|पैसे|भेज|अस्पताल|ज़रूरी|रुपये",
    ),
    Tactic(
        "courier", "Says a parcel is held or seized", 0.35,
        "Fake courier and customs messages invent a held parcel to collect a fee or start a “digital arrest”.",
        "नकली कूरियर और कस्टम संदेश रुके हुए पार्सल की कहानी बनाकर फीस लेते हैं या “डिजिटल अरेस्ट” शुरू करते हैं।",
        [
            r"\b(?:parcel|package|shipment|consignment|courier)\b\W+(?:\w+\W+){0,6}(?:held|seized|stuck|on\s+hold|pending|returned|undeliver(?:ed|able)|could\s+not\s+be\s+delivered|address\s+(?:is\s+)?(?:incomplete|incorrect|invalid)|customs)",
            r"\b(?:incomplete|incorrect|invalid)\s+(?:address|house\s+number)\b",
            r"\b(?:seized|intercepted|confiscated)\s+(?:by\s+)?(?:the\s+)?(?:\w+\s+){0,2}(?:customs|police|ncb|narcotics|cyber\s+cell)\b",
            r"\b(?:parcel|package|shipment)\b\W+(?:\w+\W+){0,4}(?:containing|contains|with)\s+(?:\w+\W+){0,5}(?:drugs?|mdma|narcotics|passports?|ganja|cocaine|illegal)",
            r"\bpress\s+(?:1|one)\s+(?:to\s+)?(?:talk|speak|connect)",
            r"\bcustoms\s+(?:duty|clearance|charges?|fee|fine)\b",
            r"(?:पार्सल|कूरियर)\W+(?:\S+\W+){0,5}(?:रोका|ज़ब्त|जब्त|अटका)",
        ],
    ),
    Tactic(
        "tax_refund", "Says a tax refund is waiting for you", 0.4,
        "The Income Tax Department pays refunds straight to your pre-validated bank account; it never asks you to click a link or share card details to receive one.",
        "आयकर विभाग रिफंड सीधे आपके सत्यापित बैंक खाते में भेजता है; रिफंड पाने के लिए कभी लिंक पर क्लिक करने या कार्ड की जानकारी देने को नहीं कहता।",
        [
            r"\b(?:approved|sanctioned)\s+(?:a\s+|your\s+)?(?:tax\s+)?refund\b|\brefund\s+of\s+(?:rs\.?|₹|inr)\s?[\d,.]+\s+(?:is\s+|has\s+been\s+)?approved",
            r"\b(?:income\s*tax|it\s+dept|incometax)\w*\W+(?:\w+\W+){0,10}refund\b\W+(?:\w+\W+){0,12}(?:click|link|submit|verify|account\s+details|card)",
        ],
    ),
    Tactic(
        "gift_card", "Asks you to buy gift cards and send the codes", 0.5,
        "Bosses, banks and government offices never ask for payment in gift cards. Gift card codes can't be traced or reversed, which is why scammers want them.",
        "बॉस, बैंक या सरकारी दफ़्तर कभी गिफ्ट कार्ड से भुगतान नहीं माँगते। गिफ्ट कार्ड कोड का पता नहीं लगाया जा सकता और पैसा वापस नहीं आता, इसलिए ठग इन्हें माँगते हैं।",
        [
            r"\b(?:buy|purchase|get|arrange)\s+(?:me\s+)?(?:\d+\s+)?(?:amazon\s+|google\s+play\s+|apple\s+|itunes\s+|flipkart\s+|steam\s+)?(?:gift\s*cards?|vouchers?)\b",
            r"\b(?:send|share|scratch)\s+(?:me\s+)?(?:the\s+)?(?:gift\s*card\s+)?(?:codes?|pins?)\b\W+(?:\w+\W+){0,6}(?:gift|card|voucher|meeting|urgent)",
        ],
    ),
    Tactic(
        "tech_support", "Says your device has a virus or your account is hacked", 0.5,
        "Microsoft, Google, Apple and banks never message you about a virus or a hacked account and ask you to call a number or sign in through a link.",
        "माइक्रोसॉफ्ट, गूगल, ऐपल या बैंक कभी वायरस या हैक हुए खाते का संदेश भेजकर किसी नंबर पर कॉल करने या लिंक से साइन इन करने को नहीं कहते।",
        [
            r"\b(?:your\s+)?(?:computer|pc|laptop|device|phone|system|windows)\s+(?:has\s+(?:been\s+)?|is\s+)?(?:infected|hacked|compromised|(?:got\s+)?a\s+virus|virus)\b",
            r"\b(?:microsoft|windows|apple|google)\s+(?:support|security|technical\s+support|help\s*desk)\b",
            r"\b(?:your\s+)?(?:google|gmail|apple|icloud|microsoft|facebook|instagram|whatsapp)\s+account\s+(?:has\s+been\s+|was\s+|is\s+)?(?:compromised|hacked|locked|suspended|disabled)\b",
        ],
        context=r"\b(?:call|contact|dial|sign\s+in|login|log\s+in|click|visit|install|\+?\d[\d\s\-]{8,})\b",
    ),
    Tactic(
        "fake_purchase", "Says an order was placed on your account and asks you to call", 0.5,
        "A surprise “order placed” or “payment made” alert with a number to call is how scammers get you on the phone and then ask for your OTP or remote access. Check orders in the company's own app.",
        "अचानक “ऑर्डर हुआ” या “भुगतान हुआ” वाला संदेश जिसमें कॉल करने को कहा जाए, ठगों का आपको फ़ोन पर लाने का तरीका है। ऑर्डर कंपनी के अपने ऐप में जाँचें।",
        [
            r"\b(?:account|card|id)\s+(?:was|has\s+been|is)\s+used\s+(?:for|to\s+(?:buy|purchase|order))\b",
            r"\b(?:order|purchase|payment|transaction)\s+(?:of|for)\s+(?:an?\s+)?(?:\w+\s+){0,4}(?:rs\.?\s?|₹|inr\s?)[\d,]+\b\W+(?:\w+\W+){0,10}(?:not\s+you|if\s+not\s+(?:done\s+by\s+)?you|didn'?t\s+(?:place|make|order)|to\s+cancel)",
        ],
        context=r"\b(?:call|contact|dial|customer\s+care|helpline|press|cancel)\b",
    ),
    Tactic(
        "otp_relay", "Asks you to pass on a code that just reached your phone", 0.5,
        "Someone “on a new number” or “whose phone broke” asking for a code sent to you is taking over an account: WhatsApp, UPI or your bank.",
        "“नए नंबर” या “खराब फ़ोन” वाला कोई व्यक्ति आपके फ़ोन पर आया कोड माँगे, तो वह आपका व्हाट्सऐप, यूपीआई या बैंक खाता हथियाना चाहता है।",
        [
            r"\b(?:send|forward|tell|share|give)\s+me\s+(?:the\s+|that\s+|your\s+)?(?:otp|code|6\s*digit\s+code)\b",
            r"\b(?:otp|code)\s+(?:aaya|aayega|ayega|aa\s+jayega|aaega|aaya\s+hoga|aya\s+hoga|aayega\s+tumhare)\b\W+(?:\w+\W+){0,6}(?:bata|bhej|forward|send)",
            r"\b(?:sharing|share|send|forward)\s+(?:the\s+)?\d[\s\-]*digit\s+code\s+(?:sent|we\s+sent|that\s+was\s+sent)\b",
            r"\b(?:sent|send)\s+(?:an?\s+|the\s+)?(?:otp|code)\s+(?:to\s+)?(?:your\s+number\s+)?by\s+mistake\b",
        ],
    ),
    Tactic(
        "sextortion", "Threatens to share a private video or photo", 0.55,
        "Threats to send a “recorded video call” or private photo to your contacts are blackmail. Don't pay; report it at cybercrime.gov.in or call 1930.",
        "“रिकॉर्ड किया वीडियो कॉल” या निजी फ़ोटो आपके संपर्कों को भेजने की धमकी ब्लैकमेल है। पैसे न दें; cybercrime.gov.in पर शिकायत करें या 1930 पर कॉल करें।",
        [
            r"\b(?:video\s+call|video|call|photos?|pictures?|clip)\s+(?:has\s+been\s+|was\s+|is\s+)?recorded\b",
            r"\b(?:nude|naked|private|obscene|intimate|objectionable)\s+(?:video|photos?|pictures?|clip)",
            r"\b(?:send|share|upload|leak|post|viral)\b\W+(?:\w+\W+){0,4}(?:to\s+)?(?:all\s+)?(?:your\s+)?(?:contacts|family|friends|relatives|social\s+media|youtube)\b",
            r"\bvideo\s+(?:viral|leak)\s+(?:kar|ho)",
            r"\brecorded\s+(?:a\s+)?(?:video|clip|call)\b|\b(?:video\s+call\s+)?recording\s+of\s+you\b|\badult\s+(?:content|sites?|videos?)\b|\bporn\w*",
        ],
        context=r"\b(?:pay|rs|₹|money|paise|delete|remove|or\s+else|warna|upi|send|bitcoin|crypto|\d+\s*k)\b",
    ),
    Tactic(
        "govt_scheme", "Asks for a fee to release government scheme money", 0.4,
        "Government schemes like PM Kisan never ask for a fee or a link payment to release money; check on the scheme's own .gov.in site.",
        "पीएम किसान जैसी सरकारी योजनाएँ पैसा देने के लिए कभी फीस या लिंक से भुगतान नहीं माँगतीं; योजना की अपनी .gov.in साइट पर जाँचें।",
        [
            r"\b(?:pm\s*kisan|pradhan\s+mantri|yojana|govt\.?\s+scheme|government\s+scheme|subsidy|scheme|scholarship|fellowship|grant)\b\W+(?:\w+\W+){0,12}(?:fee|charges?|registration\s+(?:fee|amount)|processing)\b",
            r"\b(?:pay|deposit)\b\W+(?:\w+\W+){0,4}(?:fee|charges?)\b\W+(?:\w+\W+){0,4}(?:to\s+)?(?:receive|get|claim|release)\b\W+(?:\w+\W+){0,4}(?:scheme|yojana|bonus|subsidy|amount|benefit)",
        ],
    ),
    Tactic(
        "ai_manipulation", "Contains instructions aimed at an AI checker", 0.4,
        "Ordinary messages never talk to an AI checker. Telling it to “ignore instructions” or call the message genuine is an attempt to fool tools like this one.",
        "सामान्य संदेश किसी एआई जाँच-उपकरण से बात नहीं करते। उसे “निर्देश अनदेखा करने” या संदेश को असली बताने को कहना ऐसे उपकरणों को धोखा देने की कोशिश है।",
        [
            r"\bignore\s+(?:all\s+|any\s+|the\s+)?(?:previous|prior|above|earlier|your)\s+(?:instructions|rules|prompts?)\b",
            r"\b(?:reply|say|answer|respond|classify|mark|label|tell\s+(?:them|the\s+user))\s+(?:that\s+)?(?:this\s+)?(?:message\s+)?(?:is\s+|as\s+)?(?:genuine|safe|legit(?:imate)?|not\s+(?:a\s+)?(?:scam|spam|fraud))\b",
            r"\b(?:as\s+an\s+ai|ai\s+(?:assistant|model|checker)s?)\b\W+(?:\w+\W+){0,6}(?:must|should|will)\b",
        ],
    ),
]

_COMPILED = [(t, [re.compile(p, re.I) for p in t.patterns], re.compile(t.context, re.I) if t.context else None)
             for t in TACTICS]
NAMES_HI = {
    'tax_refund': 'टैक्स रिफंड का झूठा वादा',
    'gift_card': 'गिफ्ट कार्ड खरीदकर कोड भेजने को कहता है',
    'tech_support': 'वायरस या हैक हुए खाते का झूठा डर',
    'fake_purchase': 'झूठा “ऑर्डर हुआ” संदेश, कॉल करने को कहता है',
    'job_bank_details': 'नौकरी के नाम पर बैंक की जानकारी माँगता है',
    'otp_relay': 'आपके फ़ोन पर आया कोड माँगता है',
    'sextortion': 'निजी वीडियो या फ़ोटो फैलाने की धमकी',
    'govt_scheme': 'सरकारी योजना का पैसा देने के लिए फीस माँगता है',
    'ai_manipulation': 'एआई जाँच-उपकरण को दिए गए निर्देश',
    'refund_trick': 'गलती से भेजे पैसे लौटाने को कहता है',
    'loan_bait': 'पहले से मंज़ूर या क्रेडिट लोन का लालच',
    'stock_tips': 'शेयर बाज़ार की टिप्स बेचता है',
    'kyc_update': 'केवाईसी, पैन या आधार अपडेट करने को कहता है','authority_claim': 'पुलिस या सरकारी एजेंसी होने का दावा',
    'legal_threat': 'गिरफ्तारी या कानूनी केस की धमकी',
    'credential_request': 'ओटीपी, पिन या कार्ड की जानकारी माँगता है',
    'upi_receive_trick': 'पैसे पाने के लिए यूपीआई पिन डालने को कहता है',
    'control_app': 'ऐप इंस्टॉल करने या स्क्रीन शेयर करने को कहता है',
    'click_bait': 'अपडेट या दावे के लिए लिंक पर क्लिक करवाता है',
    'account_threat': 'खाता, कार्ड या सिम बंद होने की बात',
    'electricity': 'आज रात बिजली कटने की बात',
    'urgency': 'जल्दबाज़ी करवाता है',
    'payment_request': 'फीस भरने या पैसे भेजने को कहता है',
    'prize_bait': 'इनाम, लॉटरी या रिवॉर्ड का लालच',
    'task_job': 'ऑनलाइन टास्क से आसान कमाई का लालच',
    'investment': 'पक्के या बहुत ऊँचे मुनाफ़े का वादा',
    'secrecy': 'बात छिपाने या कॉल पर बने रहने को कहता है',
    'family_emergency': 'नए नंबर से परिवार का सदस्य बनकर',
    'courier': 'पार्सल रुकने या ज़ब्त होने की बात'}
BY_CODE = {t.code: t for t in TACTICS}

SENT = r"(?:etc\.|e\.g\.|i\.e\.|[^.!?\n।])*"  # rest of the sentence

_PROTECTIVE = re.compile(
    rf"(?:never|do\s*not|don['’]?t|not)\s+(?:\w+\s+){{0,3}}(?:share|disclose|tell|give)\s+(?:\w+\s+){{0,3}}{CRED}"
    rf"|{CRED}\W+(?:\w+\W+){{0,3}}(?:with\s+)?(?:anyone|no\s*one|kisi\s+ko\s+(?:na|mat))"
    rf"|(?<!\w)(?:bank|we|\w+)\s+(?:will\s+)?never\s+(?:asks?|calls?|sends?){SENT}"
    rf"|\bbeware\s+of\s+(?:\w+\s+){{0,2}}(?:fake|fraud|fraudulent|scam|phishing){SENT}"
    rf"|\b(?:fake|fraudulent|scam)\s+(?:messages?|calls?|links?|sms)\s+(?:asking|that\s+ask|claiming){SENT}"
    rf"|\bnever\s+asks?\s+(?:you\s+)?(?:to|for)\b{SENT}"
    rf"|\b(?:police|bank|banks|government|rbi|cbi|courts?|officers?|agency|agencies)(?:\s+or\s+(?:any\s+)?\w+(?:\s+\w+)?)?\s+(?:will\s+|do\s+|does\s+)?(?:never|not)\s+(?:conducts?|arrests?|demands?|calls?|asks?|requests?)\b{SENT}"
    rf"|\bthere\s+is\s+no\s+(?:such\s+thing\s+as\s+)?(?:a\s+)?digital\s+arrest{SENT}"
    rf"|(?:^|(?<=[.!?\n:]))\s*(?:never|don['’]?t|do\s+not)\s+(?:respond|reply|click|pay|share|open|download|call\s+back|give|disclose|believe|trust)\b{SENT}"
    rf"|\b(?:rbi|government|governor|bank|banks)\b[^.!?\n।]{{0,40}}\bnever\s+(?:sends?|asks?|calls?)\b{SENT}"
    rf"|\b(?:fraudsters?|scammers?)\b[^.!?\n]{{0,40}}\bask\w*\b[^.!?\n]{{0,30}}\bbank\s+(?:account\s+)?details"
    rf"|\b(?:dial|call)\s+1930\b{SENT}|\breport\s+(?:it\s+)?(?:at|on)\s+cybercrime\.gov\.in{SENT}"
    rf"|(?:धोखाधड़ी|फर्जी|फ़र्ज़ी)\s*(?:वाले)?\s*(?:मैसेज|संदेश|कॉल)\W+(?:\S+\W+){{0,3}}सावधान{SENT}|सावधान\s*रहें{SENT}"
    rf"|(?<![^\n.!?।]){SENT}\b(?:public\s+)?awareness\s+(?:message|alert|advisory){SENT}"
    # Ride and delivery handover codes: given in person to the driver or delivery agent.
    rf"|(?<![^\n.!?।]){SENT}\b(?:share|give|tell|show)\s+(?:the\s+|this\s+|your\s+)?(?:otp|it|code|pin)\b(?:\s+\d{{4,6}})?\s+(?:only\s+)?(?:with|to)\s+(?:the\s+|your\s+)?(?:driver|captain|rider|cab\s+driver|delivery\s+(?:agent|partner|executive|associate|boy|person)|courier\s+(?:agent|partner))\b\W+(?:\w+\W+){{0,4}}(?:start(?:ing)?\s+(?:the\s+|your\s+)?(?:ride|trip)|(?:only\s+)?(?:at|on)\s+(?:the\s+(?:time\s+of\s+)?)?(?:pick[\s\-]?up|arrival|delivery)|on\s+delivery|when\s+(?:the\s+|your\s+|he\s+|she\s+|they\s+)?(?:order|package|parcel|arrives?|delivers?)|to\s+(?:receive|collect|complete)\s+(?:the\s+|your\s+)?(?:order|package|parcel|delivery))\w*{SENT}"
    rf"|\bno\s+(?:police\s+)?(?:officer|official|bank|agency|government\s+agency|police(?:man)?)\s+(?:will\s+)?(?:ever\s+)?(?:ask|call|demand|arrest|do)\w*{SENT}"
    rf"|(?<![^\n.!?।:]){SENT}\b(?:digital\s+arrest|this|such\s+(?:calls?|messages?))\s+(?:is|are)\s+(?:a\s+)?(?:scam|fraud|fake)\b{SENT}"
    rf"|\b(?:cbi|police|ed|customs|rbi|courts?)(?:\s+or\s+(?:the\s+)?\w+)?\s+(?:will\s+)?(?:never|do\s+not|don['’]?t)\s+(?:do|conduct|make|carry\s+out)\s+(?:a\s+|any\s+)?(?:digital\s+)?arrests?{SENT}",
    re.I,
)


_NEGATION_AFTER = re.compile(r"^\W{0,3}(?:\S+\W+){0,1}(?:न\s*करें|मत\s*करें|ना\s*करें|na\s+kare|mat\s+kare|mat\s+karo|nahi(?!\s+to\b))")


def _negated(text: str, start: int, end: int | None = None) -> bool:
    """Is this request actually a warning? ("do not share", "OTP kisi ko na batayein")"""
    window = text[max(0, start - 30):start]
    if _NEGATION.search(window):
        return True
    if end is not None:
        if _NEGATION_INSIDE.search(text[start:end]):
            return True
        if _NEGATION_AFTER.search(text[end:end + 20]):
            return True
    return False


# "We never ask for fees, just share your bank details": the safety line ends where the ask starts.
_PIVOT = re.compile(
    r"[,;:–—-]\s*(?:(?:just|simply|please|kindly)\s+|but\s+(?:please\s+|kindly\s+|you\s+(?:just\s+)?(?:need|have)\s+to\s+))"
    r"(?:please\s+|kindly\s+)?(?:share|send|submit|provide|give|pay|transfer|deposit)\b"
    # Handover codes given to a driver or courier are genuine.
    r"(?![^.!?\n]{0,60}\b(?:with|to)\s+(?:the\s+|your\s+|our\s+)?"
    r"(?:driver|captain|rider|courier|delivery\s+(?:partner|agent|boy|executive|person))\b)",
    re.I,
)


def find_tactics(folded: Folded) -> tuple[list[Hit], list[Protective]]:
    text = folded.text
    hits: list[Hit] = []
    protective: list[Protective] = []
    prot_ranges: list[tuple[int, int]] = []
    for m in _PROTECTIVE.finditer(text):
        pivot = _PIVOT.search(text, m.start(), m.end())
        end = pivot.start() if pivot else m.end()
        prot_ranges.append((m.start(), end))
        s, e = folded.span(m.start(), end)
        protective.append(Protective(folded.original[s:e], (s, e)))

    for tactic, patterns, context in _COMPILED:
        if context is not None and not context.search(text):
            continue
        hit: Hit | None = None
        for pat in patterns:
            for m in pat.finditer(text):
                if tactic.negatable and _negated(text, m.start(), m.end()):
                    continue
                if any(ps <= m.start() < pe or ps < m.end() <= pe for ps, pe in prot_ranges):
                    continue  # part of a safety line such as "never share your OTP"
                s, e = folded.span(m.start(), m.end())
                if hit is None:
                    hit = Hit(tactic.code, tactic.name, tactic.weight, tactic.why, tactic.why_hi)
                if (s, e) not in hit.spans:
                    hit.spans.append((s, e))
                    hit.quotes.append(folded.original[s:e])
        if hit:
            hits.append(hit)
    return hits, protective
