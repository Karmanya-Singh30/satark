"""Hand-written training messages for the Satark text model.

Every message here was written for this project. They are modelled on the
patterns of common Indian scams and on the formats of genuine bank, delivery,
travel and government messages, but none of them is a copy of a real message.
All phone numbers, UPI IDs, account digits and links are made up.

The real-world test set (data/realworld.jsonl) is kept separate and is never
used for training.

Run: python scripts/handwritten_corpus.py  ->  data/handwritten.jsonl
"""

import json
from pathlib import Path

SCAM = [
    # KYC / account block
    ("en", "Dear customer your SBI account will be blocked today due to incomplete KYC. Update PAN now at http://sbi-kyc-online.top/verify"),
    ("en", "HDFC Bank: Your netbanking access is suspended. Re-activate by verifying your details here hdfc-reactivate.site/login within 2 hours"),
    ("en", "Your ICICI debit card has been temporarily blocked. To unblock, share the OTP sent to your number with our executive on 9123400001"),
    ("en", "Alert! Your bank KYC has expired. Your account will be frozen in 24 hrs. Click bit.ly/kyc-upd8 to complete KYC"),
    ("en", "Dear user, YONO access is restricted. Kindly link your Aadhaar with account immediately or it will be deactivated tonight. yono-sbi-update.xyz"),
    ("en", "Axis Bank customer: PAN not linked. Account will be closed today. Update: axisbank-pan-link.online"),
    ("en", "Your Paytm wallet KYC is pending. Wallet will be suspended. Call KYC officer 9087600012 to complete verification now"),
    ("en", "Dear Customer, your PNB account is on hold due to KYC. Download PNB KYC.apk from the link and update details: pnb-kyc.click/app"),
    ("en", "Kotak alert: unusual login detected. Verify your identity by entering card number, expiry and CVV at kotak-secure-verify.com"),
    ("en", "Bank of Baroda: Your account has been blocked for security reasons. Reply with your registered mobile OTP to restore access."),
    ("hinglish", "Aapka SBI khata aaj band ho jayega. KYC update karne ke liye turant is link pe click kare sbi-kyc.in.net"),
    ("hinglish", "Priya grahak, aapka ATM card block ho gaya hai. Card chalu karne ke liye 9123400002 par call kare aur OTP bataye"),
    ("hi", "प्रिय ग्राहक, आपका बैंक खाता आज बंद कर दिया जाएगा। केवाईसी अपडेट करने के लिए तुरंत लिंक पर क्लिक करें"),
    ("hi", "आपका एसबीआई खाता ब्लॉक हो गया है। खाता चालू करने के लिए अपना ओटीपी हमारे अधिकारी को बताएं"),
    ("en", "Dear Customer, your account is debit-frozen as per RBI guidelines. To remove freeze, complete video KYC with our officer on WhatsApp 9123400003"),
    ("en", "Y0NO SBl: your acc0unt will be bl0cked. update PAN kyc now sbi.co.in.kyc-verify.cfd"),
    ("en", "Your UPI ID will be disabled within 24 hours as per NPCI new rule. Re-register at upi-reverify.site"),
    # SIM / TRAI
    ("en", "TRAI notice: your mobile number will be disconnected in 2 hours due to illegal activity. Press 9 to speak to the officer."),
    ("en", "Dear customer your SIM card eKYC is incomplete and your number will be blocked today. Call 9123400004 to update"),
    ("en", "This is the Department of Telecom. Your Aadhaar was used to issue a SIM involved in fraud. Your number will be suspended. Stay on the line."),
    ("hinglish", "TRAI ki taraf se: aapka mobile number 2 ghante me band ho jayega. Jankari ke liye 9 dabaye"),
    # Electricity / gas
    ("en", "Dear consumer, your electricity connection will be cut tonight at 9:30 PM as your last bill is not updated. Contact electricity officer 9123400005 immediately"),
    ("en", "MSEB: Power supply to your home will be disconnected today. Pay pending amount of Rs 13 now via link to avoid disconnection."),
    ("hinglish", "Aapka bijli connection aaj raat 10 baje kat diya jayega. Bill update nahi hua hai. Turant 9123400006 par sampark kare"),
    ("hi", "प्रिय उपभोक्ता, आपका बिजली कनेक्शन आज रात 9:30 बजे काट दिया जाएगा। तुरंत बिजली अधिकारी से संपर्क करें"),
    ("en", "Your gas connection will be stopped today as KYC is pending. Download the update app and pay Rs 10 to continue supply."),
    # Digital arrest / authority
    ("en", "This is Inspector Sharma from Mumbai Cyber Crime. A case of money laundering is registered against your Aadhaar. You are under digital arrest. Do not disconnect the video call."),
    ("en", "FedEx: a parcel in your name to Taiwan has been seized by customs. It contains 5 passports and MDMA. Connect to Mumbai police for statement now."),
    ("en", "CBI officer here. Your bank account is linked to a money laundering case. Transfer your funds to the RBI verification account for checking. Keep this confidential."),
    ("en", "Non-bailable arrest warrant issued against you by the Supreme Court. Join video call verification within 1 hour or police will reach your home."),
    ("en", "Narcotics Control Bureau: illegal items found in a courier booked with your ID. Do not tell anyone about this investigation. Stay on Skype."),
    ("hinglish", "Main Delhi Police se bol raha hu. Aapke naam pe FIR darj hui hai. Giraftari se bachne ke liye abhi video call pe aaiye aur kisi ko mat batana"),
    ("hi", "आपके आधार कार्ड से मनी लॉन्ड्रिंग हुई है। आपको डिजिटल अरेस्ट किया जा रहा है। कॉल न काटें और किसी को न बताएं।"),
    ("en", "Customs department: your international parcel is held. Pay customs clearance charges of Rs 4,500 to release it or legal action will be taken."),
    ("en", "Income Tax officer: you have undisclosed income. Pay penalty today to avoid arrest. Send payment to the account shared on WhatsApp."),
    # Courier / India Post
    ("en", "India Post: your package could not be delivered due to incomplete address. Update address within 12 hours: indiapost-redeliver.top"),
    ("en", "Your parcel is on hold at our warehouse. Pay redelivery fee Rs 25 at https://speedpost-track-in.com/pay"),
    ("en", "DHL Express: shipment pending due to unpaid duty. Pay Rs 99 to receive your package today: dhl-in-pay.shop"),
    ("en", "Delhivery: we attempted delivery but address is invalid. Confirm address and pay Rs 12 handling charge: delhivery-reschedule.live"),
    ("hinglish", "Aapka courier address galat hone ki wajah se ruka hua hai. Address update kare aur Rs 10 shulk bhare: indpost-help.xyz"),
    # Prize / lottery / rewards
    ("en", "Congratulations! Your number has won Rs 25 lakh in the KBC lucky draw. Contact manager on WhatsApp 9123400007 to claim. Pay registration fee first."),
    ("en", "You are the lucky winner of a Tata Safari in our anniversary lucky draw. Pay Rs 6,500 GST to receive the car."),
    ("en", "SBI Rewardz: your 7,850 reward points worth Rs 7,850 expire today. Redeem now by installing SBI Rewards.apk from rewardz-sbi.site"),
    ("en", "Dear user, you have received a cashback of Rs 2,000 from PhonePe. To receive the money, enter your UPI PIN on the request."),
    ("en", "Amazon anniversary gift: you've been selected for a free iPhone 16. Claim at amazon-gift-claim.online before midnight"),
    ("hinglish", "Badhai ho! Aapne KBC lottery me 25 lakh jeete hai. Inaam paane ke liye processing fee Rs 12,500 jama kare"),
    ("hi", "बधाई हो! आपने 25 लाख की लॉटरी जीती है। इनाम पाने के लिए शुल्क जमा करें और इस नंबर पर संपर्क करें"),
    ("en", "Your credit card reward points of Rs 8,450 will lapse today. Convert to cash now: cc-points-redeem.co"),
    ("en", "Flipkart lucky draw: you have won a Royal Enfield bike. Send Rs 3,999 delivery charges to receive it."),
    # UPI tricks
    ("en", "I have sent Rs 5,000 by mistake to your number. Please approve the request I sent to return it. Just enter your PIN to accept."),
    ("en", "Scan this QR code to receive your refund of Rs 1,499 from the seller."),
    ("en", "Your OLX buyer here. I am paying via QR code, scan it and enter UPI PIN to get the money in your account."),
    ("hinglish", "Refund lene ke liye bheji gayi request approve kare aur apna UPI PIN dale, paisa turant account me aa jayega"),
    ("en", "Army officer here, I want to buy your sofa. I will send money, first you send Rs 1 to verify then you will receive the full amount."),
    # Remote access / apps
    ("en", "To process your refund please install AnyDesk and share the 9-digit code with our support executive."),
    ("en", "Customer care: your complaint is registered. Download QuickSupport app so we can fix the issue on your phone."),
    ("en", "Your electricity bill refund is approved. Install the BSES Bill Update.apk sent on WhatsApp to receive it."),
    ("en", "Wedding invitation for you. Please open the file wedding_card.apk to see the details."),
    ("hinglish", "Refund ke liye TeamViewer app download karo aur screen share karo, hum process kar denge"),
    # Task / job
    ("en", "Part time job offer: earn Rs 3,000 to 8,000 daily by liking YouTube videos. Contact HR on WhatsApp wa.me/919123400008"),
    ("en", "Hello! We are hiring for work from home. Simple task of rating hotels on Google, Rs 150 per review. Join our Telegram group."),
    ("en", "You have been selected for a data entry job. Pay registration fee of Rs 2,000 for your ID card and training kit."),
    ("en", "Prepaid task available: invest Rs 1,000 and get Rs 1,300 back in 30 minutes. VIP tasks give 40% commission."),
    ("hinglish", "Ghar baithe kamaye Rs 5000 roz. Sirf videos like karna hai. Abhi join kare telegram pe"),
    ("hi", "घर बैठे पार्ट टाइम नौकरी, रोज़ ₹3000 कमाएं। सिर्फ वीडियो लाइक करने हैं। अभी जुड़ें"),
    ("en", "Amazon is hiring part-time online workers. Salary Rs 2,000 to 6,000 per day. Reply YES to the HR manager."),
    # Investment
    ("en", "Join our VIP stock tips group and get guaranteed returns of 30% monthly. Limited seats, register now."),
    ("en", "Double your money in 15 days with our crypto trading bot. 100% safe and assured profit."),
    ("en", "IPO allotment guaranteed through our institutional account. Transfer funds to the account below to book your shares."),
    ("hinglish", "Sirf 30 din me paisa double. Guaranteed return, koi risk nahi. Abhi invest kare"),
    ("en", "Earn 5% daily returns on our forex platform. Withdraw anytime. Minimum deposit Rs 10,000."),
    # Family emergency
    ("en", "Hi mom, this is my new number. My phone fell in water. Need Rs 15,000 urgently for college fees, please send to this UPI quick"),
    ("en", "Papa this is my new number, I had an accident and I'm in hospital. Please transfer 20000 now, don't call, I can't talk"),
    ("hinglish", "Bhaiya mera naya number hai ye. Bahut urgent hai, 10,000 bhej do abhi, baad me baat karta hu"),
    ("en", "Uncle, your son met with an accident. I am the doctor. Send Rs 50,000 immediately for the operation."),
    # Refund / tax / schemes
    ("en", "Income Tax Refund of Rs 15,490 approved. Verify your account number to receive it: incometax-refund-in.site"),
    ("en", "Under PM Yojana you are eligible for Rs 5,000. Register with your Aadhaar and bank details at pm-yojana-apply.online"),
    ("en", "Free recharge of Rs 299 for 3 months for all Indian users under Digital India scheme. Click now: free-recharge-india.xyz"),
    ("en", "Your EPF claim is pending. Share your UAN password and OTP with the EPFO officer to release the amount."),
    ("en", "Traffic challan of Rs 2,000 is pending against your vehicle. Pay now to avoid court case: echallan-parivahan.cc/pay"),
    ("en", "Your FASTag will be blacklisted today. Recharge via the link to avoid penalty: fastag-kyc-update.top"),
    ("en", "Your loan of Rs 5,00,000 is pre-approved without documents. Pay Rs 3,500 processing fee to get disbursal today."),
    ("en", "Your Netflix payment failed. Update your card details within 24 hours to keep watching: netflix-billing-help.com"),
    ("en", "WhatsApp will be paid from next month. Forward this to 10 groups and click the link to keep it free: whatsapp-free-gold.site"),
    ("en", "Your Aadhaar is suspended due to misuse. Call UIDAI officer immediately on 9123400009 to avoid legal action"),
    ("en", "Dear user, verify your Instagram account to avoid deletion: insta-verify-badge.com/login"),
    ("hinglish", "PM Kisan ki agli kist paane ke liye link par apna aadhaar aur bank detail bhare, last date aaj hai"),
    ("hi", "आयकर रिफंड स्वीकृत हुआ है। राशि पाने के लिए अपना बैंक विवरण और ओटीपी भेजें"),
    ("en", "Sextortion warning: we have recorded your video call. Pay Rs 30,000 or we will send it to your contacts."),
    ("en", "Your Google Pay account is under review. Share the OTP you receive to keep your account active."),
    ("en", "Dear customer, your LIC policy has matured. Pay a release fee of Rs 2,999 to get your bonus of Rs 1,20,000."),
    ("en", "Hello sir, I am calling from Airtel. Your 5G upgrade needs SIM swap. Tell me the 20-digit number on your new SIM card."),
    ("en", "Electricity bill pending. Your meter will be removed today. Call this number: 9123400010"),
    ("en", "Exclusive offer only for you, get 90% off on iPhone. Pay booking amount via UPI to reserve: deals-iphone-sale.shop"),
    ("en", "Your account is linked to illegal transactions. Transfer all your balance to the safe RBI account for verification, it will be returned in 2 hours."),
    ("en", "Your parcel contains illegal drugs. Your Aadhaar number has been flagged. Press 1 to talk to the customs officer."),
    ("en", "Dear Customer, Rs 9,999 debited from your account for Amazon purchase. If not done by you, call 9123400011 to cancel."),
    ("en", "Your credit card limit increase is approved. Confirm by sharing the OTP and card expiry date."),
    ("en", "You won a Rs 1 crore lottery from Coca-Cola UK. Send your name, address and bank details to claim."),
]

GENUINE = [
    # OTPs (hard negatives: mention OTP and "do not share")
    ("en", "483920 is your OTP for login to HDFC Bank NetBanking. Valid for 5 mins. Do not share this OTP with anyone. -HDFC Bank"),
    ("en", "Your OTP for transaction of Rs 1,250.00 at AMAZON on card ending 4321 is 702114. Do not share OTP with anyone. -ICICI Bank"),
    ("en", "Use 551203 as your one time password to verify your Swiggy account. Never share your OTP with anyone."),
    ("en", "OTP for your Flipkart order delivery is 8812. Share it with the delivery agent only at the time of delivery."),
    ("en", "Dear customer, OTP to reset your SBI YONO MPIN is 339012. SBI never asks for OTP over call. Do not share."),
    ("en", "Your Aadhaar authentication OTP is 210984. Valid for 10 minutes. Do not share this with anyone. -UIDAI"),
    ("en", "IRCTC: OTP for your booking is 990213. Do not share it with anyone."),
    ("en", "Your verification code for WhatsApp is 123-456. Don't share this code with others."),
    ("hi", "आपका ओटीपी 552198 है। यह 10 मिनट के लिए मान्य है। कृपया इसे किसी के साथ साझा न करें। -एसबीआई"),
    ("en", "Your Uber code is 4412. Never share this code."),
    # Bank alerts
    ("en", "Rs 2,500.00 debited from A/c XX4521 on 18-12-26 to UPI/raju@oksbi. Avl Bal Rs 12,340.50. Not you? Call 1800 1234 -SBI"),
    ("en", "Your A/c XX8812 is credited with INR 45,000.00 on 01-Dec-26 by NEFT from ACME TECH PVT LTD. Avl bal INR 67,200.10 -HDFC Bank"),
    ("en", "Dear Customer, your ICICI Bank Credit Card XX1234 statement is generated. Total due Rs 8,450, due date 05-Jan-27. Pay via iMobile app."),
    ("en", "Your debit card ending 6650 has been blocked as requested by you. A new card will be sent to your registered address. -Axis Bank"),
    ("en", "Your FD of Rs 50,000 has been renewed for 1 year at 7.1% p.a. Maturity date 12-Dec-27. -Kotak Mahindra Bank"),
    ("en", "Dear customer, your cheque no 000123 for Rs 10,000 has been cleared. -Bank of Baroda"),
    ("en", "Reminder: EMI of Rs 6,210 for loan a/c XX9012 is due on 05-Jan. Please keep sufficient balance. -HDFC Bank"),
    ("en", "Dear Customer, your KYC is due for periodic update. Please visit your nearest branch or update through the official app. -SBI"),
    ("en", "Your card ending 7781 was used for Rs 799 at NETFLIX.COM. If not done by you, block the card from the app or call the number on the back of your card."),
    ("en", "Login to SBI YONO detected on a new device on 20-Dec-26 at 10:42. If this wasn't you, call 1800 1234."),
    ("en", "Your UPI PIN has been set successfully for A/c XX4521. If not done by you, contact your bank immediately."),
    ("hi", "आपके खाते XX4521 से ₹500 डेबिट हुए हैं। उपलब्ध शेष ₹8,240। यदि यह आपने नहीं किया है तो बैंक से संपर्क करें।"),
    ("en", "Visit www.hdfc.bank.in for the latest updates on our services. HDFC Bank will never ask for your password or OTP."),
    ("en", "Your request to update your mobile number has been received. It will be updated within 2 working days. -Canara Bank"),
    # Deliveries
    ("en", "Your Amazon order #402-1234567 has been shipped and will be delivered by Tuesday. Track at amazon.in/orders"),
    ("en", "Out for delivery: your Flipkart package will arrive today by 9 PM. Delivery agent Ramesh will call you."),
    ("en", "Your Swiggy order from Paradise Biryani is on the way. Arriving in 25 mins."),
    ("en", "Delhivery: your shipment AWB 123456789 from Myntra is out for delivery today."),
    ("en", "India Post: Speed Post article EK123456789IN booked on 18/12 has been delivered. Thank you."),
    ("en", "Blue Dart: shipment 50123456781 will be delivered today. Track on bluedart.com"),
    ("en", "Your Zomato order was delivered. Rate your experience and help others choose."),
    ("en", "Your BigBasket order is confirmed. Delivery slot: tomorrow 7-9 AM."),
    # Travel / utilities / telecom
    ("en", "PNR 4512345678 Train 12951 dt 24-12-26 CNF B2 34. Chart prepared. Happy journey. -IRCTC"),
    ("en", "Your IndiGo flight 6E 512 to Pune departs at 18:40 from T2. Web check-in is open."),
    ("en", "Your electricity bill of Rs 1,240 for Nov-26 is generated. Due date 10-Dec-26. Pay via the official app or website. -MSEDCL"),
    ("en", "Thank you for paying your electricity bill of Rs 980. Transaction ID 1234567. -BESCOM"),
    ("en", "Your Jio plan expires on 25-Dec-26. Recharge with the MyJio app to continue enjoying services."),
    ("en", "Airtel: 75% of your daily data is used. Recharge with Rs 19 data pack on the Airtel Thanks app."),
    ("en", "Your LPG cylinder booking is confirmed. Booking no 12345. Delivery within 2 days. -HP Gas"),
    ("en", "Your FASTag has been recharged with Rs 500. Available balance Rs 740. -Paytm Payments Bank"),
    ("en", "Your traffic e-challan of Rs 500 has been paid. Receipt available on echallan.parivahan.gov.in"),
    ("en", "DigiLocker: your Class 12 marksheet has been issued to your account."),
    ("en", "Your PAN-Aadhaar linking is complete. -Income Tax Department"),
    ("en", "Your ITR for AY 2026-27 has been processed. No demand, no refund. -CPC Income Tax"),
    ("hi", "आपका बिजली बिल ₹1,240 जारी हुआ है। अंतिम तिथि 10 दिसंबर। आधिकारिक ऐप से भुगतान करें।"),
    # Promotions from known brands (genuine marketing)
    ("en", "Big Billion Days are live! Up to 80% off on fashion. Shop on the Flipkart app. T&C apply."),
    ("en", "Flat 50% off on your next 3 orders. Use code TRYNEW on the Zomato app."),
    ("en", "Myntra End of Reason Sale starts tomorrow. Early access for Insiders tonight."),
    ("en", "Get 10% cashback on electricity bill payments this weekend on the PhonePe app. T&C apply."),
    ("en", "New arrivals at Decathlon! Visit your nearest store this weekend."),
    ("en", "Congratulations! You have earned 120 reward points on your last purchase. View them in the app. -Shoppers Stop"),
    ("en", "Your Amazon Pay cashback of Rs 50 has been credited to your Amazon Pay balance."),
    ("en", "Happy birthday from Domino's! Enjoy a free Choco Lava Cake with your next order today."),
    # Personal and work chat
    ("en", "Hey, are we still meeting at 6 for dinner? I'll book the table."),
    ("en", "Bro send me the notes for tomorrow's DBMS exam please"),
    ("en", "Mom: reached home safely, call me when you are free"),
    ("hinglish", "Kal college jaldi aana, lab submission hai 10 baje"),
    ("hinglish", "Bhai party ka plan kya hai, kitne log aa rahe hai?"),
    ("en", "Meeting moved to 3 PM tomorrow. Please update the slides before that."),
    ("en", "Can you transfer my share of the Goa trip, Rs 4,200? I've sent the Splitwise link."),
    ("en", "Hi uncle, I reached Pune. Hostel room is fine. Will call tonight."),
    ("hinglish", "Papa maine fees bhar di hai, receipt email pe aa gayi"),
    ("en", "Your interview with Infosys is scheduled for 22 Dec at 11 AM. Joining link will be shared by the recruiter from the official domain."),
    ("en", "Reminder: your dental appointment is tomorrow at 4 PM at Smile Clinic."),
    ("en", "Library: the book 'Deep Learning' is due for return on 24-Dec."),
    ("en", "Your Ola ride with driver Suresh is arriving in 3 mins. Vehicle MH12 AB 1234."),
    ("en", "Thanks for donating blood today. You saved lives. -Red Cross Pune"),
    ("hi", "कल सुबह 8 बजे मंदिर चलेंगे, तैयार रहना"),
    ("en", "Group: please don't share this exam schedule outside the class group until the teacher confirms."),
    ("en", "Hackathon reminder: submissions close on 27 Dec at 10:30 PM IST. Good luck!"),
    ("en", "Your Google account was signed in from a new Windows device. If this was you, you don't need to do anything."),
    ("en", "Your Microsoft verification code is 774521."),
    ("en", "Dear student, fee payment for semester 6 is open till 31 Dec on the college ERP portal."),
    ("en", "Electricity will be off in Sector 5 tomorrow 10 AM to 2 PM for maintenance work. -Society Committee"),
    ("en", "Water supply will be shut on Sunday for tank cleaning. Please store water. -Building Secretary"),
    ("en", "Police verification for your passport is scheduled. The officer will visit your address on Monday with ID."),
    ("en", "Mumbai Police advisory: police never conduct a digital arrest. If someone threatens you on video call, hang up and dial 1930."),
    ("en", "Cyber Dost: never share OTP, PIN or CVV with anyone. Report fraud at cybercrime.gov.in or call 1930."),
    ("en", "SBI: Beware of fraud messages asking you to update KYC through links. SBI never sends such links."),
    ("en", "Your parcel from Amazon could not be delivered as the address was locked. We will try again tomorrow."),
    ("en", "Delivery attempt failed: customer not available. Your package will be re-attempted on the next working day. -Ekart"),
    ("en", "Dear customer, your Airtel number will be barred for outgoing calls as the bill of Rs 499 is unpaid. Pay on the Airtel Thanks app."),
    ("en", "Your Netflix membership will renew on 28 Dec. Manage your plan in Account settings."),
    ("en", "Congratulations, you've been selected for the next round of the Google Summer of Code mentoring program. Check the official portal for details."),
    ("en", "Your account statement for November is attached to your registered email. -Kotak"),
    ("en", "Amazon: refund of Rs 1,299 for your returned item has been processed to your original payment method. It will reflect in 5-7 days."),
    ("en", "Your UPI payment of Rs 120 to CHAI POINT was successful. UPI Ref 4123456789."),
    ("en", "Dad: I sent you 2000 for the books, check your account"),
    ("hinglish", "Mummy ka phone kharab hai, unka naya number 98xxxxxx21 save kar lo"),
]


def main() -> None:
    out = Path(__file__).resolve().parent.parent / "data" / "handwritten.jsonl"
    rows = [{"text": t, "label": 1, "lang": lang} for lang, t in SCAM]
    rows += [{"text": t, "label": 0, "lang": lang} for lang, t in GENUINE]
    with out.open("w", encoding="utf-8") as f:
        for r in rows:
            f.write(json.dumps(r, ensure_ascii=False) + "\n")
    print(f"wrote {len(rows)} messages ({len(SCAM)} scam, {len(GENUINE)} genuine) to {out}")


if __name__ == "__main__":
    main()
