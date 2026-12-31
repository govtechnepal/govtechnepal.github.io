"""What the Ask helper knows, written once for both languages into ask.js.

Nothing here is a new fact: every number is taken from data/services.json, data/stats.json and data/budget.json when the
site is built, and every other sentence repeats what those files, data/direct.json or data/faq.json already show on a page
with its source. A question the site has no answer for is written down as such (key "no"), so the helper says it plainly.

A topic:
  id    its name in the code            n     its name for the reader, [English, Nepali]
  k     the words people use for it, comma separated; a phrase of several words counts only when all of them were typed
  o     the office to turn to (an id of offices.js)
  A     answers by aspect: about, how, docs, fee, time, status, lost, renew, count, child, limit, banks, password, hours ...
        p = one or two sentences, li = list, ol = numbered steps, tb = [columns, rows], more = [label, one more part],
        go = [kind, target, label], src = sources, on = the day it was read
  no    aspects the site has nothing on, with what to say
  sp    special words inside the topic that need an answer of their own (a foreign visa, a fast track passport)
  nx    the aspects offered as next questions
"""
DEV = str.maketrans("0123456789", "०१२३४५६७८९")


def en_n(n):
    return f"{n:,}"


def ne_n(n):
    s = str(n)
    if len(s) > 3:
        head, tail = s[:-3], s[-3:]
        parts = []
        while len(head) > 2:
            parts.insert(0, head[-2:])
            head = head[:-2]
        if head:
            parts.insert(0, head)
        s = ",".join(parts + [tail])
    return s.translate(DEV)


def T(x):
    return [x["en"], x["ne"]]


LABEL = {"farmer-listing": ["Open the farmer form", "किसान दर्ता फारम खोल्नुहोस्"], "passport": ["Open the online form", "अनलाइन फाराम खोल्नुहोस्"], "enid": ["Open the Citizen Portal", "Citizen Portal खोल्नुहोस्"], "voter": ["Start registration", "दर्ता सुरु गर्नुहोस्"],
         "ntc-esim": ["Open the eSIM portal", "eSIM पोर्टल खोल्नुहोस्"], "nagarik-app": ["Open the app's site", "एपको साइट खोल्नुहोस्"], "police-report": ["Open the police portal", "प्रहरीको पोर्टल खोल्नुहोस्"],
         "pan": ["Open the Taxpayer Portal", "Taxpayer Portal खोल्नुहोस्"], "noc": ["Open the NOC portal", "NOC पोर्टल खोल्नुहोस्"], "loksewa": ["Open the application system", "दरखास्त प्रणाली खोल्नुहोस्"]}


# the words people use for each official form (the form's own title and use come from data/forms/forms.json)
FORM_K = {
    "nagarikta-bansaj": "citizenship by descent, first citizenship, bansaj, bansaj nagarikta, new citizenship certificate, वंशज, वंशजको नागरिकता, पहिलो नागरिकता, pahilo nagarikta",
    "nabalak-parichayapatra": "minor identity card, minor id card, identity card for a minor, child identity card, nabalak parichayapatra, nabalak parichaya patra, nabalak, नाबालक, नाबालक परिचयपत्र",
    "nid-sachyaune": "correct national id, national id correction, wrong national id, national id mistake, national id wrong name, change national id name, nid correction, nid sachyaune, parichayapatra sachyaune, राष्ट्रिय परिचयपत्र सच्याउने, परिचयपत्र सच्याउने, परिचयपत्र गल्ती",
    "nid-adyawadhik": "update national id, national id update, nid update, parichayapatra adyawadhik, राष्ट्रिय परिचयपत्र अद्यावधिक, परिचयपत्र अद्यावधिक",
    "nid-pratilipi": "copy national id, national id copy, national id replacement, nid copy, parichayapatra pratilipi, राष्ट्रिय परिचयपत्र प्रतिलिपि, परिचयपत्र प्रतिलिपि, damaged national id",
    "ghatana-darta-nakkal": "birth certificate copy, copy birth certificate, lost birth certificate, birth certificate lost, marriage certificate copy, lost marriage certificate, death certificate copy, janma darta nakkal, janmadarta nakkal, janma darta harayo, bibaha darta nakkal, जन्मदर्ता नक्कल, जन्म दर्ता नक्कल, जन्मदर्ता हरायो, विवाह दर्ता नक्कल, जन्मदर्ता प्रतिलिपि",
    "ghatana-darta-sachyaune": "birth certificate correction, correct birth certificate, birth certificate wrong name, birth certificate mistake, birth certificate name change, marriage certificate correction, janma darta sachyaune, janmadarta sachyaune, janma darta galti, bibaha darta sachyaune, जन्मदर्ता सच्याउने, जन्म दर्ता सच्याउने, जन्मदर्ता गल्ती, जन्मदर्ता नाम गल्ती, विवाह दर्ता सच्याउने",
    "samajik-suraksha": "social security allowance, old age allowance, elderly allowance, senior citizen allowance, widow allowance, single woman allowance, disability allowance, child allowance, allowance, bhatta, vatta, briddha bhatta, bridha bhatta, samajik suraksha, samajik surakshya bhatta, भत्ता, वृद्ध भत्ता, वृद्धभत्ता, सामाजिक सुरक्षा भत्ता, एकल महिला भत्ता, अपाङ्गता भत्ता, ज्येष्ठ नागरिक भत्ता",
    "suchana-mag": "request information, ask for information, get information office, get information government office, suchana mag, suchana magne, सूचना माग, सूचना माग्ने",
    "nagarikta-abhilekh": "certified citizenship record, citizenship record, nagarikta abhilekh, नागरिकता अभिलेख",
    "shaikshik-sansodhan": "school certificate correction, correct school certificate, slc certificate name, see certificate name, academic certificate correction, shaikshik praman patra sachyaune, शैक्षिक प्रमाणपत्र, शैक्षिक प्रमाणपत्र सच्याउने",
    "shanti-suraksha": "request for protection, police protection, someone threatens me, threat, threatened, threatening, dhamki, shanti suraksha, धम्की, शान्ति सुरक्षा, सुरक्षा माग्ने",
    "rahadani-hulak": "passport by post, passport home delivery, passport delivery, passport hulak, rahadani hulak, राहदानी हुलाक, पासपोर्ट हुलाक",
    "nagarikta-maiti": "citizenship after divorce, remove husband name, husband name remove citizenship, maiti nagarikta, maiti bata nagarikta, माइती नागरिकता, पतिको नाम हटाउने",
    "nagarikta-pati": "citizenship after marriage, add husband name, husband name citizenship, pati ko naam nagarikta, bibaha pachi nagarikta, पतिको नाम नागरिकता, विवाहपछि नागरिकता",
    "eutai-byakti": "same person certificate, same person, two names same person, eutai byakti, eutai byakti pramanit, एउटै व्यक्ति, नाम फरक",
    "samabeshi-pramanit": "inclusion certificate, inclusion group, janajati certificate, dalit certificate, madhesi certificate, khas arya certificate, janajati pramanit, dalit pramanit, madhesi pramanit, samabeshi, samabeshi pramanit, जनजाति प्रमाणित, दलित प्रमाणित, मधेशी प्रमाणित, समावेशी, समावेशी प्रमाणित",
    "nagarikta-hal-pati": "citizenship after remarriage, remarriage citizenship, पुनः विवाह नागरिकता",
    "nata-pramanit": "relationship certificate, certify relationship, family relation, nata pramanit, nata pramanpatra, नाता प्रमाणित, नाता प्रमाणपत्र, सम्बन्ध प्रमाणित",
    "gharbato-pramanit": "house and road certificate, road access certificate, ghar bato, gharbato pramanit, घरबाटो प्रमाणित, बाटो प्रमाणित, घर बाटो",
    "charkilla-pramanit": "four boundaries, char killa, boundary certificate, charkilla, चारकिल्ला, चार किल्ला प्रमाणित, साँध प्रमाणित",
    "sthayi-basobas": "permanent residence, proof of address, residence certificate, sthayi basobas, basobas pramanit, स्थायी बसोबास, बसोबास प्रमाणित, ठेगाना प्रमाणित",
    "bidyut-meter": "electricity meter, new power connection letter, bijuli meter, bidyut meter, बिजुलीको मिटर, विद्युत मिटर, मिटर जडान",
    "abibahit-pramanit": "unmarried certificate, single status, abibahit pramanit, avivahit, अविवाहित प्रमाणित, विवाह नभएको",
    "bibaha-pramanit": "marriage certificate from ward, certify marriage, bibaha pramanit, vivah pramanit, विवाह प्रमाणित",
    "janma-pramanit": "certify birth date, date of birth letter, janma miti pramanit, जन्म मिति प्रमाणित, जन्म प्रमाणित",
    "mrityu-pramanit": "certify death, mrityu pramanit, मृत्यु प्रमाणित",
    "byabasaya-sifaris": "business registration letter, open a shop, private firm, byabasaya darta, pasal darta, firm darta, व्यवसाय दर्ता सिफारिस, पसल दर्ता, फर्म दर्ता",
    "aayasrot-pramanit": "income certificate, source of income, proof of income, aaya srot, aayasrot, amdani, आयस्रोत, आय प्रमाणित, आम्दानी प्रमाणित",
    "pariwarik-bibaran": "family details certificate, family members, pariwarik bibaran, पारिवारिक विवरण, परिवारको विवरण",
    "eutai-byakti-wada": "same person letter, name differs, different spelling, eutai byakti, naam farak, एउटै व्यक्ति सिफारिस, नाम फरक, फरक नाम",
    "lalpurja-pratilipi-sifaris": "lost lalpurja, copy of land ownership certificate, lalpurja harayo, lalpurja pratilipi, लालपुर्जा हरायो, लालपुर्जा प्रतिलिपि, जग्गाधनी पुर्जा",
    "ghar-naksa-sifaris": "house map approval, building plan, ghar naksa, naksa pass, घरनक्सा पास, नक्सा पास, घर अभिलेखीकरण",
    "bhatta-rahalpahal": "allowance after death, unpaid allowance, bhatta rahal pahal, भत्ता पाउने मान्छेको मृत्यु, रहल पहल भत्ता",
    "jatjati-pramanit": "caste certificate, community certificate, jati pramanit, jatjati, जातजाति प्रमाणित, जाति प्रमाणित",
    "krishi-meter": "farm meter, irrigation electricity, krishi meter, कृषि मिटर, सिँचाइको मिटर",
    "rukh-katan": "cut a tree, tree cutting permission, rukh katne, rukh katan, रुख काट्ने, रुख कटान",
    "pati-namthar-sifaris": "ward letter husband's name citizenship, pati ko naam sifaris, नागरिकतामा पतिको नाम राख्ने सिफारिस",
    "naya-lagat-sifaris": "citizenship record not found, new citizenship record, naya lagat, नागरिकताको नयाँ लगत, नागरिकताको अभिलेख भेटिएन",
    "bipannata-sifaris": "low income letter, poor household letter, bipanna sifaris, garibi, विपन्नता सिफारिस, गरिबी सिफारिस, आर्थिक अवस्था कमजोर",
    "napi-rekhankan": "mark land boundary, measure my land, jagga napne, rekhankan, जग्गा रेखाङ्कन, साँध छुट्याउने, जग्गा नाप्ने",
    "napi-kitta-ekikaran": "merge plots, join land plots, kitta ekikaran, kitta jodne, कित्ता एकीकरण, कित्ता जोड्ने",
    "napi-fieldbook-utar": "field book copy, plot register, fieldbook, फिल्डबुक उतार, प्लट रजिस्टर",
    "napi-punah-napi-darta": "resurvey land registration, punah napi, पुनः नापी, नयाँ नापीको जग्गा दर्ता",
    "napi-tayal-check": "trial check, land area is wrong, chhetrafal, ट्रायल चेक, क्षेत्रफल फरक, क्षेत्रफल संशोधन",
    "napi-naksa-sudhar": "correct land map, map is wrong, naksa sudhar, नक्सा सुधार, कित्ताकाट गल्ती",
    "napi-muchulka-pratilipi": "survey field report copy, muchulka, फिल्ड मुचुल्का, मुचुल्काको प्रतिलिपि",
    "sawari-namsari": "transfer bike ownership, sell a car, vehicle transfer, bike namsari, gadi namsari, गाडी नामसारी, बाइक नामसारी, सवारी नामसारी",
    "sawari-namsari-mrityu": "vehicle transfer after death, inherit bike, mrityu pachhi gadi namsari, मृतकको गाडी नामसारी, सवारी धनीको मृत्यु",
    "bluebook-pratilipi": "lost bluebook, bluebook copy, billbook harayo, bluebook harayo, बिलबुक हरायो, ब्लुबुक प्रतिलिपि",
    "suchana-punarabedan": "appeal to information commission, RTI appeal, suchana aayog, punarabedan, सूचना आयोग पुनरावेदन, सूचना दिएनन्",
    "suchana-ujuri": "complain information officer, RTI complaint, suchana ujuri, सूचना नदिएको उजुरी, सूचना अधिकारी विरुद्ध",
    "rahat-rakam": "disaster relief money, flood relief, house burned, rahat rakam, badhi pahiro rahat, राहत रकम, बाढी पहिरो राहत, घर जल्यो",
    "nagarikta-naam-thegana": "correct name on citizenship, citizenship address wrong, nagarikta naam sachyaune, नागरिकतामा नाम गल्ती, नागरिकता सच्याउने, ठेगाना सच्याउने",
    "babu-pahichan-swaghosana": "citizenship through mother, father unknown, single mother's child citizenship, aamako namma nagarikta, babu pahichan, बाबु पहिचान नभएको, आमाको नामबाट नागरिकता, बाबुको नाम बिना नागरिकता",
    "nagarikta-angikrit": "naturalised citizenship, naturalized citizenship, citizenship by marriage, foreign wife citizenship, angikrit nagarikta, bihe garera nagarikta, अङ्गीकृत नागरिकता, वैवाहिक अङ्गीकृत, विदेशी बुहारीको नागरिकता",
    "nrn-nagarikta": "NRN citizenship, non-resident Nepali citizenship, nrn nagarikta, gairaawasiya nagarikta, गैरआवासीय नेपाली नागरिकता, एनआरएन नागरिकता",
    "nrn-pratibaddhata": "NRN undertaking, NRN commitment letter, nrn pratibaddhata patra, गैरआवासीय प्रतिबद्धतापत्र",
    "nagarikta-tyag": "renounce Nepali citizenship, give up citizenship, nagarikta tyag, nagarikta chhodne, नागरिकता त्याग, नागरिकता छोड्ने",
    "nagarikta-punah-kayam": "restore Nepali citizenship, regain citizenship, nagarikta punah kayam, nagarikta firta, नागरिकता पुनः कायम, नेपाली नागरिकता फिर्ता",
    "malpot-namsari": "transfer inherited land, land transfer after death, jagga namsari, malpot namsari, जग्गा नामसारी, मृत्युपछि जग्गा नामसारी, लालपुर्जा नामसारी",
    "lalpurja-pratilipi": "lost lalpurja, land certificate copy, lalpurja harayo, lalpurja pratilipi, लालपुर्जा हरायो, लालपुर्जाको प्रतिलिपि, जग्गाधनी पुर्जा झुत्रो",
    "malpot-likhat-nakkal": "copy of a land deed, registered deed copy, likhat nakkal, rajinama nakkal, लिखत नक्कल, राजीनामाको नक्कल",
    "malpot-kitta-ekikaran": "merge land plots land office, malpot kitta ekikaran, मालपोतमा कित्ता एकीकरण, दुई कित्ता एउटै पुर्जा",
    "apangata-parichayapatra": "disability card, disability ID, apangata card, apanga parichaya patra, अपाङ्गता कार्ड, अपाङ्गता परिचयपत्र",
    "apangata-ujuri": "disability card refused, complaint, apangata card ujuri, अपाङ्गता कार्ड दिएन, उजुरी",
    "bpan-ekalauti": "business PAN, VAT registration, shop PAN, byabasaya pan darta, vat darta, pasal pan, व्यवसायको पान, भ्याट दर्ता, पसलको पान",
    "bpan-nikaya": "company PAN, company VAT registration, company pan darta, sanstha pan, sahakari pan, कम्पनीको पान, भ्याट दर्ता",
    "malpot-awas-namsari": "flat transfer to heirs, house transfer, ghar namsari, flat namsari, घर नामसारी, फ्ल्याट नामसारी",
    "malpot-adalat-dakhil": "land transfer court decision, adalat faisala jagga dakhil kharej, अदालतको फैसलाबाट जग्गा दाखिल खारेज",
    "malpot-dakhil-kharej": "dakhil kharej, transfer registered deed, दाखिल खारेज",
    "malpot-sanshodhan": "correct name in lalpurja, lalpurja naam sachyaune, लालपुर्जामा नाम सच्याउने",
    "napi-trial-check": "trial check land area, trial check, jagga chhetraphal, ट्रायल चेक, जग्गाको क्षेत्रफल नमिलेको",
    "malpot-ghar-kayam": "add house to lalpurja, ghar kayam, घर कायम, लालपुर्जामा घर चढाउने",
    "malpot-ghar-katta": "remove demolished house, ghar katta, ghar patal, घर कट्टा, घरपाताल",
    "malpot-chhut-jagga": "register left out land, chhut jagga darta, छुट जग्गा दर्ता",
    "malpot-birta-raikar": "birta to raikar, birta raikar, बिर्ता जग्गा रैकर",
    "malpot-misil-nakkal": "case file copy, misil nakkal, मिसिलको नक्कल",
    "malpot-punah-napi": "re-survey record update, punah napi, पुनः नापी स्रेस्ता",
    "napi-hal-sabik": "hal sabik, old and new plot number, हाल साबिक",
    "malpot-shresta-ekikaran": "one lalpurja for many plots, shresta ekikaran, स्रेस्ता एकीकरण, एउटै लालपुर्जा",
    "malpot-photo-tas": "photo on land record, shresta photo tas, स्रेस्तामा फोटो टाँस",
    "malpot-lagat-katta": "land lost to river, lagat katta, nadi katan, लगत कट्टा, नदी कटान",
    "malpot-lilam-dakhil": "auction land transfer, lilam jagga, लिलामको जग्गा",
    "malpot-bakaspatra-badar": "cancel bakaspatra, bakaspatra badar, बकसपत्र बदर",
    "malpot-bakaspatra-dakhil": "bakaspatra transfer after death, bakaspatra namsari, शेषपछिको बकसपत्र नामसारी",
    "malpot-kittakat": "kittakat, split a plot, कित्ताकाट",
    "sawari-darta": "register a new bike, register a new car, vehicle registration, gadi darta, naya bike darta, sawari darta, नयाँ गाडी दर्ता, नयाँ बाइक दर्ता, सवारी दर्ता",
    "sawari-asthayi-darta": "temporary vehicle registration, asthayi darta, sawari asthayi darta, सवारीको अस्थायी दर्ता",
    "sawari-saruwa-darta": "move vehicle registration, change transport office, sawari saruwa, gadi saruwa, सवारी सरुवा, गाडी अर्को कार्यालयमा सार्ने",
    "sawari-bideshi-anumati": "drive a foreign car in nepal, indian number plate, bideshi gadi, indian number gadi, विदेशी गाडी अनुमति, भारतीय नम्बरको गाडी",
    "bluebook-nabikaran": "renew bluebook, bluebook renewal, billbook renew, bluebook nabikaran, बिलबुक नवीकरण, ब्लुबुक नवीकरण, सवारी नवीकरण",
    "sawari-paribartan": "change bike colour, change engine, modify vehicle, gadi ko rang, engine change, गाडीको रङ फेर्ने, इन्जिन फेर्ने, सवारी मोडिफाइ",
    "sawari-darta-kharej": "cancel vehicle registration, scrap a vehicle, gadi kharej, sawari kharej, सवारी दर्ता खारेज, पुरानो गाडी खारेज",
    "license-darkhasta": "driving licence form, new driving license, add category to licence, license banaune, laisens, लाइसेन्स बनाउने, नयाँ लाइसेन्स, सवारी चालक अनुमतिपत्र",
    "license-nirogita": "medical certificate for driving licence, license medical, nirogita praman patra, लाइसेन्सको मेडिकल, चालकको निरोगिता",
    "license-nabikaran": "renew driving licence, licence expired, license renew, license nabikaran, लाइसेन्स नवीकरण",
    "license-pratilipi": "lost driving licence, licence copy, license harayo, license pratilipi, लाइसेन्स हरायो, लाइसेन्सको प्रतिलिपि",
    "parichalak-darkhasta": "conductor licence, bus conductor, parichalak, khalasi license, परिचालक अनुमतिपत्र, सहचालक",
    "parichalak-nirogita": "conductor medical certificate, parichalak nirogita, परिचालकको मेडिकल",
    "parichalak-nabikaran": "renew conductor licence, parichalak nabikaran, परिचालक अनुमतिपत्र नवीकरण",
    "parichalak-pratilipi": "lost conductor licence, parichalak pratilipi, परिचालक अनुमतिपत्र हरायो",
    "bato-ijajat": "route permit, bus permit, taxi permit, bato ijajat, बाटो इजाजत, रुट परमिट",
    "bato-paribartan": "change route permit, route paribartan, bato paribartan, बाटो परिवर्तन, रुट परिवर्तन",
    "bato-patake": "one time route permit, reserve bus permit, patake ijajat, reserve gadi, पटके इजाजत, रिजर्भ गाडी इजाजत",
    "bato-nabikaran": "renew route permit, route permit renew, bato ijajat nabikaran, बाटो इजाजत नवीकरण",
    "bato-sthagit": "suspend route permit, bato ijajat sthagit, बाटो इजाजत स्थगित",
    "bato-pratilipi": "lost route permit, bato ijajat harayo, बाटो इजाजत हरायो",
    "jachpas": "vehicle fitness check, fitness certificate, jachpas, jaanchpas, जाँचपास, सवारी जाँचपास",
    "jachpas-punah": "vehicle fitness check again, punah jachpas, पुनः जाँचपास",
    "jachpas-sthagit": "suspend fitness certificate, jachpas sthagit, जाँचपास स्थगित",
    "jachpas-pratilipi": "lost fitness certificate, jachpas harayo, जाँचपास हरायो",
    "sewa-darta": "register a transport service, start a bus company, yatayat sewa darta, यातायात सेवा दर्ता, यातायात कम्पनी दर्ता",
    "sewa-nabikaran": "renew transport service licence, yatayat sewa nabikaran, यातायात सेवा नवीकरण",
    "sewa-sthagit": "suspend transport service, yatayat sewa sthagit, यातायात सेवा स्थगित",
    "sewa-punah": "restart transport service, yatayat sewa phukuwa, यातायात सेवा फुकुवा",
    "sewa-namsari": "transfer transport service licence, yatayat sewa namsari, यातायात सेवा नामसारी",
    "karkhana-anumati": "open a driving school, open a workshop, garage licence, driving center kholne, workshop kholne, ड्राइभिङ सेन्टर खोल्ने, वर्कसप खोल्ने, ग्यारेज खोल्ने",
    "sanstha-darta": "register an NGO, register a club, register an association, sanstha darta, ngo darta, club darta, संस्था दर्ता, क्लब दर्ता, एनजीओ दर्ता, गैरसरकारी संस्था",
    "upabhokta-ujuri": "consumer complaint, shop cheated me, overpriced goods, expired product, upabhokta ujuri, pasal le thagyo, mahango bechyo, उपभोक्ता उजुरी, पसलले ठग्यो, महँगो बेच्यो, म्याद गुज्रेको सामान",
    "nrn-darta-nepali": "register as NRN, NRN card for Nepali citizen, nrn darta, gair awasiya nepali, एनआरएन दर्ता, गैर आवासीय नेपाली दर्ता",
    "nrn-darta-mul": "NRN card for foreign citizen, Nepali origin card, nepali mul ko bideshi, nrn card, नेपाली मूलको विदेशी नागरिक दर्ता",
    "nrn-nabikaran": "renew NRN card, nrn card nabikaran, एनआरएन कार्ड नवीकरण",
    "nrn-lagani": "report NRN investment, nrn lagani, एनआरएनको लगानीको जानकारी",
    "kanuni-sahayata": "free lawyer, legal aid, help with a court case, kanuni sahayata, free wakil, निःशुल्क वकिल, कानूनी सहायता",
    "kanuni-sahayata-sifaris": "ward letter for legal aid, kanuni sahayata sifaris, कानूनी सहायताको सिफारिस",
    "rojgar-nibedan": "register as unemployed, minimum employment, need work, berojgar suchi, rojgar nibedan, pradhanmantri rojgar, बेरोजगार सूची, न्यूनतम रोजगार, काम चाहियो, प्रधानमन्त्री रोजगार",
    "shramik-maag": "need workers, hire from unemployed list, kamdar chahiyo, shramik maag, कामदार चाहियो, श्रमिक माग",
    "rojgardata-bibaran": "employer details form, report vacancies, rojgardata bibaran, रोजगारदाताको विवरण",
    "nirbaha-bhatta": "unemployment allowance, subsistence allowance, nirbaha bhatta, berojgar bhatta, निर्वाह भत्ता, बेरोजगार भत्ता",
    "nirbaha-manjurinama": "consent to collect allowance, nirbaha bhatta manjurinama, निर्वाह भत्ता बुझ्ने मञ्जुरीनामा",
    "berojgar-swaghoshana": "unemployed self declaration, berojgar swaghoshana, बेरोजगारको स्वघोषणा",
    "baideshik-kamdar-nibedan": "apply for a job abroad, foreign employment application, baideshik rojgar nibedan, bidesh jane nibedan, manpower, वैदेशिक रोजगार निवेदन, विदेश जाने निवेदन, म्यानपावर निवेदन",
    "baideshik-byabasaya-ijajat": "open a manpower company, foreign employment licence, manpower company kholne, baideshik rojgar ijajat, म्यानपावर कम्पनी खोल्ने, वैदेशिक रोजगार इजाजतपत्र",
    "baideshik-purba-swikriti": "pre-approval to send workers, demand letter approval, purba swikriti, kamdar pathaune, पूर्व स्वीकृति, कामदार पठाउने स्वीकृति",
    "shram-ijajat": "work permit for a foreign worker, hire a foreigner in nepal, shram ijajat, bideshi shramik, विदेशीलाई काममा राख्ने, श्रम इजाजत",
    "shram-swikriti": "nepal work permit application, work permit for myself, shram swikriti, विदेशीको श्रम स्वीकृति",
    "shramik-aapurti-ijajat": "labour supply licence, outsourcing company licence, shramik aapurti, outsourcing company, श्रमिक आपूर्ति इजाजत, आउटसोर्सिङ कम्पनी",
    "udyog-darta": "register an industry, start a factory, udyog darta, udhyog darta, उद्योग दर्ता, नयाँ उद्योग खोल्ने",
    "udyog-pariyojana": "industry project details, udyog pariyojana bibaran, परियोजना विवरण, उद्योगको परियोजना",
    "udyog-darta-ujuri": "industry registration refused, udyog darta ujuri, उद्योग दर्ता नभएको उजुरी",
    "udyog-darta-ujuri-pradesh": "industry registration refused by province, udyog darta ujuri pradesh, उद्योग दर्ता उजुरी प्रदेश",
    "udyog-awadhi-thap": "more time to start an industry, udyog awadhi thap, उद्योग सञ्चालन अवधि थप",
    "udyog-sthanantaran": "move an industry, relocate a factory, udyog sarne, udyog sthanantaran, उद्योग सार्ने, उद्योग स्थानान्तरण",
    "udyog-punji-briddhi": "increase industry capital, change industry purpose, udyog punji briddhi, udyog uddeshya thap, उद्योगको पूँजी वृद्धि, उद्योगको उद्देश्य थप",
    "udyog-adyawadhik": "industry updated details, udyog adyawadhik bibaran, उद्योगको अद्यावधिक विवरण",
    "udyog-banda": "close an industry, close a factory, udyog banda, उद्योग बन्द",
    "udyog-kharej": "cancel industry registration, udyog kharej, udyog darta kharej, उद्योग दर्ता खारेज",
    "udyog-abhilekh": "copies of industry records, udyog abhilekh, उद्योगको अभिलेख",
    "udyog-bargikaran": "industry classification, udyog bargikaran, उद्योगको वर्गीकरण",
    "udyog-lij-jagga": "lease land for an industry, udyog lij jagga, उद्योगलाई लिजमा जग्गा",
    "udyog-rugna": "sick industry, rugna udyog, रुग्ण उद्योग",
    "padyatra-anumati": "trekking permit, restricted area permit, padyatra anumati, पदयात्रा अनुमति, ट्रेकिङ अनुमति",
    "padyatra-agency": "trekking agency permit, trekking agency anumati, ट्रेकिङ एजेन्सी अनुमति",
    "sahakari-darta": "register a cooperative, open a cooperative, sahakari darta, sahakari kholne, सहकारी दर्ता, सहकारी खोल्ने",
    "sahakari-sambhabyata": "cooperative feasibility study, sahakari sambhabyata adhyayan, सहकारीको सम्भाव्यता अध्ययन",
    "sahakari-aabedak": "cooperative applicants form, sahakari aabedak bibaran, सहकारी आवेदकको विवरण",
    "sahakari-karyayojana": "cooperative business plan, sahakari karyayojana, सहकारीको कार्ययोजना",
    "sahakari-bharpai": "cooperative share receipt, sahakari bharpai, सहकारी शेयर भरपाई",
    "sahakari-samiti": "cooperative board details, sahakari sanchalak samiti, सहकारी सञ्चालक समितिको विवरण",
    "sahakari-swaghosana": "cooperative self declaration, sahakari swaghosana, सहकारीको स्वघोषणा",
    "sahakari-adhikar": "cooperative authority letter, sahakari adhikar pratyayojan, सहकारी अधिकार प्रत्यायोजन",
    "sahakari-sangh": "register a cooperative federation, sahakari sangh darta, सहकारी सङ्घ दर्ता",
    "sahakari-bank": "register a cooperative bank, sahakari bank darta, सहकारी बैङ्क दर्ता",
    "sahakari-bishistikrit": "specialised cooperative federation, bishistikrit sangh, विशिष्टीकृत सहकारी सङ्घ",
    "jilla-adalat-nakkal": "copy of district court decision, court copies, copy of judgment, jilla adalat nakkal, faisala ko nakkal, mudda nakkal, जिल्ला अदालतको नक्कल, फैसलाको नक्कल, मुद्दाको नक्कल",
    "jilla-adalat-nirikshan": "inspect case file district court, jilla adalat misil nirikshan, misil herne, जिल्ला अदालतको मिसिल हेर्ने, मिसिल निरीक्षण",
    "jilla-adalat-nivedan": "application to district court, jilla adalat nivedan, जिल्ला अदालतमा निवेदन",
    "uchcha-adalat-nivedan": "application to high court, uchcha adalat nivedan, उच्च अदालतमा निवेदन",
    "uchcha-adalat-nakkal": "copy of high court decision, uchcha adalat nakkal, उच्च अदालतको नक्कल",
    "uchcha-adalat-nirikshan": "inspect case file high court, uchcha adalat misil nirikshan, उच्च अदालतको मिसिल हेर्ने",
    "sarbochcha-adalat-nakkal": "copy of supreme court decision, sarbochcha adalat nakkal, सर्वोच्च अदालतको नक्कल",
    "sarbochcha-adalat-nirikshan": "inspect case file supreme court, sarbochcha adalat misil nirikshan, सर्वोच्च अदालतको मिसिल हेर्ने",
    "melmilap-mudda": "settle case by mediation, court mediation, melmilap, mudda milaune, मेलमिलाप, मुद्दा मिलाउने",
    "gharelu-hinsa-ujuri": "domestic violence, report domestic violence, domestic violence complaint, gharelu hinsa, gharelu hinsa ujuri, घरेलु हिंसा, घरेलु हिंसाको उजुरी, कुटपिटको उजुरी",
    "pidit-anusandhan-suchana": "victim ask about investigation, crime victim information, pidit anusandhan suchana, अनुसन्धानको सूचना माग्ने, पीडितको निवेदन",
    "pidit-punaravedan": "victim appeal request, pidit punaravedan, पीडितको पुनरावेदन",
    "pidit-kshatipurti": "crime victim compensation, victim compensation, pidit kshatipurti, पीडितको क्षतिपूर्ति, अपराध पीडित क्षतिपूर्ति",
    "matdata-namawali-sachyaune": "correct voter list, remove name from voter list, matdata namawali sachyaune, matdata nam hataune, मतदाता नामावली सच्याउने, मतदाता नामावलीबाट नाम हटाउने",
    "matdata-namawali-sarne": "transfer voter registration, change voting place, matdata namawali sarne, voter transfer, मतदाता नामावली सार्ने, मतदाता ठेगाना सार्ने",
    "swasthya-bima-ujuri": "health insurance complaint, swasthya bima ujuri, स्वास्थ्य बीमाको उजुरी",
    "hotel-darta": "register a hotel, open a hotel, open a restaurant, hotel darta, restaurant darta, resort darta, होटल दर्ता, रेस्टुरेन्ट दर्ता, रिसोर्ट दर्ता",
    "path-pradarshak": "tour guide licence, guide license, tour guide banne, पथ प्रदर्शक इजाजतपत्र, टुर गाइड लाइसेन्स",
    "hotel-pratibedan": "hotel report, hotel pratibedan, होटलको प्रतिवेदन",
    "travel-agency-ijajat": "travel agency licence, open a travel agency, travel agency kholne, travel agency ijajat, ट्राभल एजेन्सी इजाजतपत्र, ट्राभल एजेन्सी खोल्ने",
    "travel-agency-pratibedan": "travel agency report, travel agency pratibedan, ट्राभल एजेन्सीको प्रतिवेदन",
    "aushadhi-pasal": "open a pharmacy, register a medicine shop, aushadhi pasal darta, pharmacy kholne, medical kholne, औषधि पसल दर्ता, फार्मेसी दर्ता, मेडिकल खोल्ने",
    "aushadhi-udyog-sifaris": "set up a medicine factory, aushadhi udyog sifaris, औषधि उद्योग स्थापनाको सिफारिस",
    "aushadhi-utpadan-anugya": "medicine manufacturing licence, aushadhi utpadan, औषधि उत्पादन अनुज्ञापत्र",
    "aushadhi-bikri-darta": "register a medicine for sale, aushadhi bikri darta, औषधि बिक्री दर्ता",
    "aushadhi-company-suchikaran": "list a foreign medicine company, aushadhi company suchikaran, औषधि कम्पनी सूचीकरण",
    "aushadhi-paithari-darta": "register an imported medicine, aushadhi paithari, औषधि पैठारी दर्ता",
    "aushadhi-nikasi-paithari": "import medicine, export medicine, aushadhi aayat, aushadhi niryat, औषधि निकासी पैठारी सिफारिस",
    "aushadhi-bigyapan": "advertise a medicine, aushadhi bigyapan, औषधिको विज्ञापन अनुमति",
    "clinical-trial": "clinical trial permission, clinical trial, क्लिनिकल ट्रायल अनुमति",
    "shaikshik-mela": "education fair permission, shaikshik mela, शैक्षिक मेला अनुमति",
    "paramarsha-khareji": "close a consultancy, cancel consultancy permit, consultancy khareji, कन्सल्टेन्सी खारेजी, परामर्श अनुमति खारेज",
    "hatiyar-namsari-hakdar": "inherit a gun, transfer a gun after death, hatiyar namsari, banduk namsari, मृतकको हतियार नामसारी, बाबुको बन्दुक नामसारी",
    "hatiyar-darta": "gun licence, register a gun, hatiyar darta, banduk license, gun license, हतियार दर्ता, बन्दुकको लाइसेन्स",
    "hatiyar-yatra": "travel with a gun, journey licence, hatiyar yatra ijajat, हतियार यात्रा इजाजत",
    "hatiyar-marmat": "gun repair licence, hatiyar marmat, हतियार मर्मत इजाजत",
    "hatiyar-kharid": "buy a gun, hatiyar kharid, banduk kinne, हतियार खरिद इजाजत, बन्दुक किन्ने",
    "hatiyar-bikri": "gun shop licence, hatiyar bikri, हतियार बिक्री इजाजत",
    "hatiyar-utpadan": "weapons manufacturing licence, hatiyar utpadan, हतियार उत्पादन इजाजत",
    "hatiyar-masik-lagat": "monthly arms record, hatiyar masik lagat, हतियार व्यवसायीको मासिक लगत",
    "hatiyar-hak-chhadne": "give up a gun, hatiyar hak chhadne, हतियारको हक छाड्ने",
    "hatiyar-namsari-paune": "receive a gun given up, hatiyar namsari paune, हक छाडिएको हतियार नामसारी",
    "jal-upabhokta-darta": "register a water users group, khanepani upabhokta samiti darta, jal upabhokta, खानेपानी उपभोक्ता संस्था दर्ता, जलस्रोत उपभोक्ता संस्था",
    "jal-sarbekshan": "water survey permit, jalsrot sarbekshan, जलस्रोत सर्वेक्षण अनुमति",
    "jal-upayog-anumati": "water use permit, pani upayog anumati, jalsrot anumati, जलस्रोत उपयोग अनुमति, पानी प्रयोग अनुमति",
    "jal-jagga-prapti": "land for a water project, jalsrot jagga prapti, जलस्रोतका लागि जग्गा प्राप्ति",
    "chhapakhana-darta": "register a printing press, chhapakhana darta, printing press darta, छापाखाना दर्ता, प्रिन्टिङ प्रेस दर्ता",
    "patrika-darta": "register a newspaper, register a magazine, patrika darta, पत्रिका दर्ता, पत्रपत्रिका दर्ता",
    "patrika-swamitwa": "transfer a newspaper, patrika namsari, पत्रिका नामसारी, पत्रिकाको स्वामित्व हस्तान्तरण",
    "shikar-jilla-anugya": "district hunting licence, jilla shikar anugya, जिल्ला शिकार अनुज्ञापत्र",
    "shikar-anugyapatra": "hunting licence, shikar license, shikar anugyapatra, शिकार अनुज्ञापत्र, शिकार खेल्ने इजाजत",
    "shikari-guide": "hunting guide licence, shikari guide, शिकारी गाइड इजाजत",
    "shikar-araksha": "hunting reserve permit, shikar araksha, शिकार आरक्षमा शिकार",
    "vanyajantu-namuna": "wildlife research permit, collect samples, vanyajantu namuna, wildlife research, वन्यजन्तु पक्रने इजाजत, वैज्ञानिक नमूना सङ्कलन",
    "shikar-register": "hunting register, shikar register, शिकार रजिष्टर",
    "akhetopahar-nissa": "hunting trophy ownership, akhetopahar nissa, आखेटोपहारको निस्सा",
    "vanyajantu-palan-yojana": "wildlife farming, keep wild animals, vanyajantu palan, वन्यजन्तु पालन, वन्यजन्तु प्रजनन",
    "chidiyakhana-yojana": "zoo work plan, chidiyakhana yojana, चिडियाखाना कार्ययोजना",
    "chidiyakhana-nibedan": "open a zoo, wildlife rescue centre, chidiyakhana kholne, चिडियाखाना खोल्ने, वन्यजन्तु उद्धार केन्द्र",
    "biu-unmochan": "release a seed variety, biu unmochan, बीउको जात उन्मोचन, नयाँ जात दर्ता",
    "biu-aayatit-darta": "register imported seed, aayatit biu darta, आयातित बीउ दर्ता",
    "biu-anya-bali-darta": "register vegetable seed, tarkari biu darta, तरकारी बीउ दर्ता",
    "biu-raithane-darta": "register an indigenous seed, raithane biu, रैथाने बीउ दर्ता",
    "biu-sthaniya-darta": "register a local seed, sthaniya biu, स्थानीय बीउ दर्ता",
    "biu-swamitwa": "seed ownership right, biu swamitwa, बीउको स्वामित्व अधिकार",
    "biu-bikri-anumati": "open a seed shop, sell seeds, agrovet licence, biu pasal, biu bikri anumati, agrovet kholne, बीउ पसल दर्ता, बीउ बिक्री अनुमति, एग्रोभेट",
    "biu-nikasi-paithari": "import seeds, export seeds, biu aayat, biu niryat, बीउ आयात अनुमति, बीउ निर्यात",
    "biu-nikasi-bibaran": "seed import report, biu paithari bibaran, बीउ निकासी पैठारी विवरण",
    "biu-mul-utpadan": "produce foundation seed, mul biu utpadan, srot biu, मूल बीउ उत्पादन, स्रोत बीउ उत्पादन",
    "biu-barnashankar-utpadan": "produce hybrid seed, hybrid biu utpadan, हाइब्रिड बीउ उत्पादन, वर्णशङ्कर बीउ",
    "biu-jatiya-bikas": "seed variety development, biu jatiya bikas, बीउको जातीय विकास",
    "biu-nirikshak-pariksha": "seed inspector exam, biu nirikshak pariksha, बीउ निरीक्षक परीक्षा",
    "biu-nirikshak-anumati": "seed inspector permit, biu nirikshak anumati, बीउ निरीक्षक अनुमतिपत्र",
    "bishadi-panjikaran": "register a pesticide, bishadi darta, bishadi panjikaran, विषादी दर्ता, विषादी पञ्जीकरण",
    "bishadi-panjikaran-nabikaran": "renew pesticide registration, bishadi panjikaran nabikaran, विषादी पञ्जीकरण नवीकरण",
    "bishadi-ijajatpatra": "pesticide licence, open a pesticide shop, bishadi pasal, bishadi license, विषादी पसल इजाजत, विषादी लाइसेन्स",
    "bishadi-swaghoshana": "pesticide shop self declaration, bishadi swaghoshana, विषादी पसलको स्वघोषणा",
    "bishadi-ijajat-nabikaran": "renew pesticide licence, bishadi license nabikaran, विषादी इजाजतपत्र नवीकरण",
    "bishadi-myad-samapta": "expired pesticides, myad sakieko bishadi, म्याद सकिएको विषादी",
    "bishadi-swikriti": "dispose of pesticides, bishadi bisarjan, विषादी विसर्जन स्वीकृति",
    "bishadi-adyawadhik": "pesticide stock report, bishadi bibaran, विषादीको विवरण अद्यावधिक",
}
FORM_GO = {"dao": ["It goes to the District Administration Office.", "बुझाउने ठाउँ जिल्ला प्रशासन कार्यालय हो।"], "ward": ["It goes to the ward office.", "बुझाउने ठाउँ वडा कार्यालय हो।"],
           "any": ["It goes to the information officer of the office you ask.", "जुन कार्यालयको सूचना चाहिएको हो, त्यसैको सूचना अधिकारीलाई दिने।"], "aao": ["It goes to the Area or District Administration Office.", "बुझाउने ठाउँ इलाका वा जिल्ला प्रशासन कार्यालय हो।"],
           "napi": ["It goes to the survey office.", "बुझाउने ठाउँ नापी कार्यालय हो।"], "yatayat": ["It goes to the transport management office.", "बुझाउने ठाउँ यातायात व्यवस्था कार्यालय हो।"],
           "nic": ["It goes to the National Information Commission.", "बुझाउने ठाउँ राष्ट्रिय सूचना आयोग हो।"],
           "dcscp": ["It goes to the Department of Commerce, Supplies and Consumer Protection.", "बुझाउने ठाउँ वाणिज्य, आपूर्ति तथा उपभोक्ता हित संरक्षण विभाग हो।"],
           "dotm": ["It goes to the Department of Transport Management.", "बुझाउने ठाउँ यातायात व्यवस्था विभाग हो।"],
           "esc": ["It goes to the employment service centre of your local level.", "बुझाउने ठाउँ तपाईंको पालिकाको रोजगार सेवा केन्द्र हो।"],
           "kar": ["It goes to the Inland Revenue Office.", "बुझाउने ठाउँ आन्तरिक राजस्व कार्यालय हो।"],
           "lac": ["It goes to the Legal Aid Committee.", "बुझाउने ठाउँ कानूनी सहायता समिति हो।"],
           "malpot": ["It goes to the Land Administration (Malpot) Office.", "बुझाउने ठाउँ भूमि प्रशासन (मालपोत) कार्यालय हो।"],
           "mission": ["It goes to the Nepali mission or the Ministry of Foreign Affairs.", "बुझाउने ठाउँ नेपाली नियोग वा परराष्ट्र मन्त्रालय हो।"],
           "palika": ["It goes to your municipality or rural municipality.", "बुझाउने ठाउँ तपाईंको गाउँपालिका वा नगरपालिका हो।"],
           "dofe": ["It goes to the Department of Foreign Employment.", "बुझाउने ठाउँ वैदेशिक रोजगार विभाग हो।"],
           "dol": ["It goes to the Department of Labour and Occupational Safety.", "बुझाउने ठाउँ श्रम तथा व्यवसायजन्य सुरक्षा विभाग हो।"],
           "coop": ["It goes to the office that registers cooperatives in your area.", "बुझाउने ठाउँ तपाईंको क्षेत्रको सहकारी दर्ता गर्ने निकाय हो।"],
           "doi": ["It goes to the Department of Industry.", "बुझाउने ठाउँ उद्योग विभाग हो।"],
           "doim": ["It goes to the Department of Immigration.", "बुझाउने ठाउँ अध्यागमन विभाग हो।"],
           "industry": ["It goes to the office that registers industries in your area.", "बुझाउने ठाउँ तपाईंको क्षेत्रको उद्योग दर्ता गर्ने निकाय हो।"],
           "moics": ["It goes to the ministry in charge of industry.", "बुझाउने ठाउँ उद्योग हेर्ने मन्त्रालय हो।"],
           "dcourt": ["It goes to the District Court.", "बुझाउने ठाउँ जिल्ला अदालत हो।"],
           "election": ["It goes to the District Election Office.", "बुझाउने ठाउँ जिल्ला निर्वाचन कार्यालय हो।"],
           "hcourt": ["It goes to the High Court.", "बुझाउने ठाउँ उच्च अदालत हो।"],
           "hib": ["It goes to the Health Insurance Board.", "बुझाउने ठाउँ स्वास्थ्य बीमा बोर्ड हो।"],
           "police": ["It goes to the police office of your area.", "बुझाउने ठाउँ तपाईंको क्षेत्रको प्रहरी कार्यालय हो।"],
           "prosecutor": ["It goes to the government attorney's office.", "बुझाउने ठाउँ सरकारी वकिल कार्यालय हो।"],
           "scourt": ["It goes to the Supreme Court.", "बुझाउने ठाउँ सर्वोच्च अदालत हो।"],
           "dda": ["It goes to the Department of Drug Administration.", "बुझाउने ठाउँ औषधि व्यवस्था विभाग हो।"],
           "dnpwc": ["It goes to the Department of National Parks and Wildlife Conservation.", "बुझाउने ठाउँ राष्ट्रिय निकुञ्ज तथा वन्यजन्तु संरक्षण विभाग हो।"],
           "moest": ["It goes to the Ministry of Education and Sports.", "बुझाउने ठाउँ शिक्षा तथा खेलकुद मन्त्रालय हो।"],
           "pqpmc": ["It goes to the Plant Quarantine and Pesticide Management Centre.", "बुझाउने ठाउँ प्लान्ट क्वारेन्टीन तथा विषादी व्यवस्थापन केन्द्र हो।"],
           "sqcc": ["It goes to the Seed Quality Control Centre.", "बुझाउने ठाउँ बीउ बिजन गुणस्तर नियन्त्रण केन्द्र हो।"],
           "tourism": ["It goes to the Tourism department or provincial office.", "बुझाउने ठाउँ पर्यटन विभाग वा प्रदेश पर्यटन कार्यालय हो।"],
           "water": ["It goes to the District Water Resources Committee.", "बुझाउने ठाउँ जिल्ला जलस्रोत समिति हो।"]}


def add_forms(out, topic, forms):
    """each official form as a topic, the groups a bare word like "citizenship form" needs, and the forms the older topics lead to"""
    F = {f["id"]: f for f in forms if f["status"] == "ready"}
    assert set(F) == set(FORM_K), ("give each form its words in FORM_K", set(F) ^ set(FORM_K))
    fill = ["Fill in the form", "फाराम भर्नुहोस्"]
    go = lambda i: ["page", "forms", fill, "f=" + i]
    for i, f in F.items():
        t = topic("f-" + i, T(f["title"]), FORM_K[i], on=f["read"], src=[[f["official"]["host"]["en"], f["official"]["host"]["ne"], f["official"]["url"].replace(" ", "%20")]])
        o = FORM_GO[f["offices"][0]]
        p = ["Fill in this official form here, then print or save it. " + o[0], "यो आधिकारिक फाराम यहीँ भरेर छाप्न वा सेभ गर्न मिल्छ। " + o[1]]
        if f.get("office_name"):
            p = [p[0] + f" This is {f['office_name']['en']}'s own format. Ask if your office takes it.", p[1] + f" यो {f['office_name']['ne']}को आफ्नै ढाँचा हो, तपाईंको कार्यालयले मान्छ कि सोध्नुहोस्।"]
        t["A"]["about"] = t["A"]["how"] = t["A"]["where"] = {"p": p, "go": go(i)}
    card = lambda i: [i, T(F[i]["title"]), T(F[i]["use"])]

    def grp(id, n, k, p, ids, hash):
        t = topic(id, n, k)
        t["A"]["about"] = t["A"]["how"] = {"p": p, "fl": [card(i) for i in ids], "go": ["page", "forms", ["All forms", "सबै फाराम"], hash]}
        return t
    of = lambda *g: [i for i, f in F.items() if f["group"] in g]
    q = lambda n, e, x: [f"{en_n(n)} {e} can be filled in here. Which one?", f"{x} {ne_n(n)} फाराम यहीँ भर्न मिल्छ। कुन हो?"]
    c, d, v = of("citizenship"), of("nid"), of("vital")
    grp("forms", ["Application forms", "निवेदन फाराम"], "application form, application forms, official forms, forms list, nibedan faram, निवेदन फाराम", [f"{en_n(len(F))} official forms can be filled in here, then printed or saved. These are asked for most often by subject.", f"{ne_n(len(F))} आधिकारिक फाराम यहीँ भरेर छाप्न वा सेभ गर्न मिल्छ। केही यहाँ छन्।"], [c[0], v[0], "samajik-suraksha", "suchana-mag"], "")
    out["forms"]["A"]["about"]["p"] = [f"{en_n(len(F))} official forms can be filled in here, then printed or saved. Say what it is for, or pick one.", f"{ne_n(len(F))} आधिकारिक फाराम यहीँ भरेर छाप्न वा सेभ गर्न मिल्छ। केका लागि हो भन्नुहोस्, वा एउटा छान्नुहोस्।"]
    grp("f-citizenship", ["Citizenship forms", "नागरिकताका फाराम"], "citizenship forms, citizenship application, nagarikta faram, nagarikta nibedan, नागरिकता फाराम, नागरिकता निवेदन, nagarikta pratilipi, citizenship copy, नागरिकता प्रतिलिपि", q(len(c), "citizenship forms", "नागरिकताका"), c, "o=dao")
    grp("f-nid", ["National ID forms", "राष्ट्रिय परिचयपत्रका फाराम"], "national id forms, national id form, nid form, परिचयपत्र फाराम", q(len(d), "national ID forms", "राष्ट्रिय परिचयपत्रका"), d, "o=dao")
    out["f-shanti-suraksha"]["A"]["about"]["p"] = ["If you are in danger now, call the police on 100. To ask in writing, fill in this form for the District Administration Office. It is Myagdi's own format.", "अहिले नै खतरा छ भने प्रहरीलाई १०० मा फोन गर्नुहोस्। लिखित रूपमा माग्न यो फाराम भरेर जिल्ला प्रशासन कार्यालयमा दिनुहोस्। यो म्याग्दीको आफ्नै ढाँचा हो।"]
    out["f-shanti-suraksha"]["A"]["about"]["tel"] = ["100", "100"]
    # the older topics lead to their forms
    t = out["citizenship"]
    t["fg"], t["rel"] = "f-citizenship", ["f-citizenship"]
    t["A"]["child"] = {"p": ["A child under 16 gets an identity card for minors. Its form can be filled in here.", "१६ वर्ष नपुगेका बालबालिकाले नाबालक परिचयपत्र पाउँछन्। त्यसको फाराम यहीँ भर्न मिल्छ।"], "fl": [card("nabalak-parichayapatra")], "ct": 1, "nc": 1}
    t = out["national-id"]
    t["fg"] = "f-nid"
    t["no"].pop("lost", None)
    s = F["nid-pratilipi"]
    t["A"]["lost"] = {"p": ["Fill in the form for a replacement copy and take it to the District Administration Office. If you were enrolled, you can still download the eNID.", "प्रतिलिपि लिने फाराम भरेर जिल्ला प्रशासन कार्यालयमा दिनुहोस्। विवरण दर्ता भएको भए eNID डाउनलोड गर्न अझै मिल्छ।"], "go": go("nid-pratilipi"), "src": [[s["official"]["host"]["en"], s["official"]["host"]["ne"], s["official"]["url"].replace(" ", "%20")]], "on": s["read"]}
    t["rel"] = (t.get("rel") or []) + ["f-nid"]
    out["f-nid"]["A"]["lost"], out["f-citizenship"]["A"]["child"] = t["A"]["lost"], out["citizenship"]["A"]["child"]
    t = out["civil-registration"]
    t.pop("of")
    t["fg"] = "civil-registration"
    t["A"]["about"] = t["A"]["how"] = t["A"]["where"] = {"p": ["A birth, death, marriage or divorce is registered at the ward office of the permanent address, or of the place it happened. The Cabinet has also approved the ward where you live temporarily, so ask that ward whether it has started. You can start online. For a copy or a correction, use one of these forms.", "जन्म, मृत्यु, विवाह र सम्बन्ध विच्छेद स्थायी ठेगाना वा घटना भएको ठाउँको वडा कार्यालयमा दर्ता हुन्छ। अस्थायी रूपमा बसेको ठाउँको वडामा पनि गर्न पाइने व्यवस्था मन्त्रिपरिषद्ले स्वीकृत गरेको छ, लागू भयो कि भएन त्यही वडामा सोध्नुहोस्। अनलाइनबाट सुरु गर्न सकिन्छ। नक्कल वा सच्याउनका लागि यी फाराम छन्।"],
                                       "fl": [card(i) for i in v], "go": ["u", "https://public.donidcr.gov.np/", ["Register online", "अनलाइन दर्ता"]], "of": "donidcr"}
    t["A"]["lost"] = {"p": ["Fill in the form for a copy and take it to the ward office.", "नक्कल लिने फाराम भरेर वडा कार्यालयमा दिनुहोस्।"], "fl": [card("ghatana-darta-nakkal")], "ct": 1, "nc": 1}
    t = out["rti"]
    t["fg"], t["rel"] = "f-suchana-mag", ["f-suchana-mag"]
    if "local" in out:
        out["local"]["rel"] = ["f-samajik-suraksha"]


def build(services, direct, stats, budget, needs, faq, offices_n, forms, options):
    S = {s["id"]: s for s in services}
    D = {c["id"]: c for c in direct}
    X = {s["id"]: s for s in stats}
    out = {}

    def srcs(*urls):
        return [[a, b, u] for a, b, u in urls]

    def topic(id, n, k, **kw):
        out[id] = {"id": id, "n": n, "k": k, "A": {}, "no": {}, "sp": [], "nx": [], **kw}
        return out[id]

    def from_service(sid, need, k, n=None):
        """a service card as a topic: its steps, papers and official page"""
        s = S[sid]
        t = topic(need, n or T(s["title"]), k + ", " + ", ".join(w for w in [s["kw"]] if "," in w), svc=sid)
        on = s.get("read_on") or "2026-12-28"
        src = srcs((s["office"]["en"], s["office"]["ne"], s["src"]))
        t["on"], t["src"] = on, src
        go = ["u", s["start"]] if s.get("start") else ["svc", sid]
        t["go"] = go + ([LABEL[sid]] if s.get("start") and sid in LABEL else [])
        t["A"]["about"] = {"p": T(s["sum"])}
        if s.get("steps"):
            t["A"]["how"] = {"p": T(s["sum"]), "ol": [T(x) for x in s["steps"]]}
        if s.get("needs"):
            t["A"]["docs"] = {"p": ["Keep these ready.", "यी कुरा तयार राख्नुहोस्।"], "li": [T(x) for x in s["needs"]]}
        return t

    # ------------------------------------------------------------ passport
    f = S["passport"]["fees"]
    r = {i: (a[1], a[2]) for i, a in enumerate(f["rows"])}
    fs = srcs(("Department of Passports, fee page", "राहदानी विभाग, शुल्कको पृष्ठ", f["src"]))

    def tb(rows):
        return [[T(c) for c in f["cols"]], [[T(f["rows"][i][0]), [["NPR " + en_n(v), "रु. " + ne_n(v)] for v in r[i]]] for i in rows]]

    def two(i):
        return ("NPR " + en_n(r[i][0]), "NPR " + en_n(r[i][1]), "रु. " + ne_n(r[i][0]), "रु. " + ne_n(r[i][1]))
    t = from_service("passport", "passport", "passport, pasport, rahadani, rahdani, raahdani, राहदानी, पासपोर्ट, epassport", ["Passport", "राहदानी"])
    t["o"] = "passports"
    fs = srcs(("Department of Passports, fee page", "राहदानी विभाग, शुल्कको पृष्ठ", f["src"]), ("Passport Rules 2077", "राहदानी नियमावली २०७७", f["src2"]))
    a, u = two(0), two(3)
    DO = ["at the district office", "जिल्ला प्रशासनमा"]
    t["A"]["fee"] = {"p": [f"A new or renewed passport costs {a[0]} for 34 pages and {a[1]} for 66 pages {DO[0]}. The urgent one, at the Department of Passports, is {u[0]} and {u[1]}.", f"{DO[1]} नयाँ वा नवीकरण राहदानी ३४ पृष्ठको {a[2]} र ६६ पृष्ठको {a[3]} हो। राहदानी विभागको द्रुत सेवा {u[2]} र {u[3]} हो।"],
                     "more": [["Child, lost or damaged passport", "बालबालिका, हराएको वा बिग्रिएको राहदानी"], {"tb": tb([1, 2, 4, 5, 6])}], "src": fs}
    a = two(1)
    t["A"]["child"] = {"p": [f"For a child under 10, a new or renewed passport costs {a[0]} for 34 pages and {a[1]} for 66 pages {DO[0]}.", f"१० वर्षमुनिका बालबालिकाको नयाँ वा नवीकरण राहदानी {DO[1]} ३४ पृष्ठको {a[2]} र ६६ पृष्ठको {a[3]} हो।"], "src": fs}
    t["A"]["child_docs"] = {"p": ["For a child, take the original minor identity card or the citizenship certificate, with the papers below.", "बालबालिकाका लागि नाबालक परिचयपत्रको सक्कल वा नागरिकता, र तलका कागजात लैजानुहोस्।"], "li": t["A"]["docs"]["li"]}
    a = two(2)
    t["A"]["lost"] = {"p": [f"Choose replacement for a lost, stolen or damaged passport in the online form. It costs {a[0]} for 34 pages and {a[1]} for 66 pages {DO[0]}.",
                            f"अनलाइन फाराममा हराएको, चोरी भएको वा बिग्रिएको राहदानीको सट्टा नयाँ लिने विकल्प छान्नुहोस्। {DO[1]} ३४ पृष्ठको {a[2]} र ६६ पृष्ठको {a[3]} लाग्छ।"],
                      "more": [["Urgent, at the department", "द्रुत सेवा, विभागमा"], {"tb": tb([5, 6])}], "src": fs}
    t["A"]["lost_fee"] = {"p": [f"Replacing a lost or damaged passport costs {a[0]} for 34 pages and {a[1]} for 66 pages.", f"हराएको वा बिग्रिएको राहदानीको सट्टा नयाँ लिने शुल्क ३४ पृष्ठको {a[2]} र ६६ पृष्ठको {a[3]} हो।"], "tb": tb([2, 5, 6]), "src": fs}
    t["A"]["renew"] = {"p": ["Fill the same online form and choose Renewal, then book your appointment.", "त्यही अनलाइन फाराममा नवीकरण (Renewal) छान्नुहोस् र अपोइन्टमेन्ट लिनुहोस्।"], "ol": t["A"]["how"]["ol"]}
    ps = D["passport-status"]
    t["A"]["status"] = {"p": ["Enter your reference number or bar code in the status box on the Department of Passports' home page.", "राहदानी विभागको गृहपृष्ठमा रहेको स्थितिको बाकसमा आफ्नो Reference No. वा Bar Code राख्नुहोस्।"],
                        "go": ["pair", [ps["go"]["u"]["en"], ps["go"]["u"]["ne"]], ["Check the status", "स्थिति हेर्नुहोस्"]], "src": srcs(("Department of Passports", "राहदानी विभाग", ps["src"][0])), "on": "2026-12-29"}
    t["A"]["hours"] = {"p": ["The Department of Passports shows Monday to Friday, 9 AM to 4 PM, on its site.", "राहदानी विभागको साइटमा सोमबारदेखि शुक्रबार, बिहान ९ देखि दिउँसो ४ बजेसम्म लेखिएको छ।"], "src": srcs(("Department of Passports", "राहदानी विभाग", ps["src"][0])), "on": "2026-12-29", "ct": 1}
    t["A"]["where"] = {"p": ["At the District or Area Administration Office that gave your citizenship or minor card. The urgent service is only at the Department of Passports, Tripureshwar, Kathmandu.", "नागरिकता वा नाबालक परिचयपत्र दिने जिल्ला वा इलाका प्रशासन कार्यालयमा। द्रुत सेवा काठमाडौं, त्रिपुरेश्वरको राहदानी विभागमा मात्र पाइन्छ।"],
                       "src": srcs(("Department of Passports, services", "राहदानी विभाग, सेवा", "https://nepalpassport.gov.np/en/process/process-20")), "on": "2026-12-29", "of": "passports"}
    t["A"]["time"] = {"p": ["15 to 45 days at a district office, 2 working days for the urgent service at the Department of Passports, and 15 days to 2 months at a mission abroad, as the department states.", "विभागले भनेअनुसार जिल्ला प्रशासनमा १५ देखि ४५ दिन, राहदानी विभागको द्रुत सेवामा २ कार्य दिन, र विदेशस्थित नियोगमा १५ दिनदेखि २ महिना।"],
                      "src": srcs(("Department of Passports, questions and answers", "राहदानी विभाग, प्रश्नोत्तर", "https://nepalpassport.gov.np/en/process/process-26")), "on": "2026-12-29"}
    OP = {o["id"]: o for o in options["passport"]["opts"]}
    as_p = lambda o: [f'{o["price"]["en"]}. {o["price_s"]["en"]} {o["time"]["en"]}.', f'{o["price"]["ne"]}। {o["price_s"]["ne"]} {o["time"]["ne"]}।']
    t["sp"] = [{"k": "fast track, fasttrack, urgent, druta, द्रुत, chado, chito, छिटो, तत्काल", "no": 1, "nc": 1, "p": as_p(OP["urgent"])},
               {"k": "abroad, bidesh, विदेश, embassy, दूतावास", "no": 1, "nc": 1, "p": as_p(OP["abroad"])}]
    t["nx"] = ["fee", "docs", "how", "status", "lost"]

    # ------------------------------------------------------------ driving licence
    t = from_service("driving-licence", "driving-licence", "driving licence, driving license, licence, license, lisence, lisense, laisens, driving, लाइसेन्स, लाइसेंस, सवारी चालक अनुमतिपत्र, चालक अनुमतिपत्र, sawari chalak, अनुमतिपत्र", ["Driving licence", "सवारी चालक अनुमतिपत्र"])
    t["o"] = "dotm"
    t["pv"] = [l["u"] for l in S["driving-licence"]["links"]]
    t["on"] = "2026-12-28"
    t["A"]["about"] = {"p": ["You apply on the licence portal of your province. A new licence starts with your national ID number or a QR code from the Nagarik App.", "आफ्नो प्रदेशको अनुमतिपत्र पोर्टलमा आवेदन दिनुहोस्। नयाँ अनुमतिपत्र राष्ट्रिय परिचयपत्र नम्बर वा नागरिक एपको QR कोडबाट सुरु हुन्छ।"], "pv": 1}
    t["A"]["how"] = {**t["A"]["about"], "ol": t["A"]["how"]["ol"]}
    t["A"]["renew"] = {"p": ["Open your province's portal and choose licence renewal. The Kalanki office counts 30 minutes at the office.", "आफ्नो प्रदेशको पोर्टल खोलेर अनुमतिपत्र नवीकरण छान्नुहोस्। कलंकी कार्यालयले कार्यालयमा ३० मिनेट भनेको छ।"], "pv": 1}
    t["A"]["docs"] = {"p": ["Your national ID. The portal says it is mandatory for every licence service.", "राष्ट्रिय परिचयपत्र। सबै अनुमतिपत्र सेवाका लागि यो अनिवार्य भनी पोर्टलमा लेखिएको छ।"]}
    t["A"]["where"] = t["A"]["about"]
    t["A"]["fee"] = {"p": ["In Koshi Province a licence or its renewal is NPR 3,000 for a motorcycle and NPR 4,000 for a car, up to NPR 6,000. A copy is NPR 1,000. Other provinces set their own fee.", "कोशी प्रदेशमा अनुमतिपत्र वा नवीकरण मोटरसाइकलको रु. ३,०००, कारको रु. ४,०००, बढीमा रु. ६,०००। प्रतिलिपिको रु. १,०००। अरू प्रदेशले आफ्नै दस्तुर तोक्छन्।"],
                     "src": srcs(("Koshi Province Finance Act 2083", "कोशी प्रदेश आर्थिक ऐन २०८३", options["driving-licence"]["opts"][0]["src"][0][1])), "on": "2026-12-29", "pv": 1}
    t["A"]["lost"] = {"p": ["Ask for a copy online, on the licence portal of your province. It asks for your licence number and national ID, and sends a code to the mobile number tied to the licence. A copy is NPR 1,000 in Koshi Province; other provinces set their own fee.", "आफ्नो प्रदेशको अनुमतिपत्र पोर्टलमा प्रतिलिपि अनलाइन माग्नुहोस्। अनुमतिपत्र नम्बर र राष्ट्रिय परिचयपत्र सोधिन्छ, अनि अनुमतिपत्रसँग जोडिएको मोबाइल नम्बरमा कोड आउँछ। कोशी प्रदेशमा प्रतिलिपिको रु. १,०००; अरू प्रदेशले आफ्नै दस्तुर तोक्छन्।"], "pv": "/license-copy", "on": "2026-12-30"}
    t["sp"] = [{"k": "trial, ट्रायल, written, likhit, लिखित", "p": ["The portal lists the written exam as stage 5 and the trial as stage 6 of 8. The dates are not on the site.", "पोर्टलमा लिखित परीक्षा आठमध्ये पाँचौँ र ट्रायल छैटौँ चरण हो। मिति यस साइटमा छैन।"], "pv": 1}]
    t["A"]["check"] = {"p": ["Look it up on your province's licence portal. It asks for your full name, licence number and date of birth in AD, then sends a code to the mobile number tied to the licence.", "आफ्नो प्रदेशको अनुमतिपत्र पोर्टलमा खोज्नुहोस्। पूरा नाम, अनुमतिपत्र नम्बर र इस्वी संवत्‌मा जन्ममिति सोधिन्छ, अनि अनुमतिपत्रसँग जोडिएको मोबाइल नम्बरमा कोड आउँछ।"], "pv": "/view-license"}
    t["A"]["status"] = {"p": ["Use the tracking page of your province's portal. It asks for the application number, then sends a code to the mobile number and email registered for it.", "आफ्नो प्रदेशको पोर्टलमा आवेदन ट्र्याकिङ पृष्ठ खोल्नुहोस्। आवेदन नम्बर सोधिन्छ, अनि त्यसमा दर्ता भएको मोबाइल नम्बर र इमेलमा कोड आउँछ।"], "pv": "/application-tracking"}
    t["sp"] = [{"k": "print, printed, prints, chhapiyo, chapiyo, chhapieko, chapieko, छापियो, छापिएको, छापिएका, प्रिन्ट", "p": ["The Department of Transport Management puts out lists of printed licences, office by office. They are notices, not a search by number.", "यातायात व्यवस्था विभागले छापिएका अनुमतिपत्रको सूची कार्यालयअनुसार निकाल्छ। ती सूचना हुन्, नम्बरबाट खोज्ने ठाउँ होइनन्।"],
                "go": ["u", S["driving-licence"]["more_links"][0]["u"], S["driving-licence"]["more_links"][0]["t"] and [S["driving-licence"]["more_links"][0]["t"]["en"], S["driving-licence"]["more_links"][0]["t"]["ne"]]]}] + t["sp"] + [
               {"k": "check, search, find, verify, khoj, khojne, khojna, खोज, खोज्ने, खोज्न, खोज्नुहोस्, हेर्ने, जाँच", "a": "check", **t["A"]["check"]}]
    t["lb"] = {"check": ["Search my licence", "मेरो लाइसेन्स खोज्ने"], "status": ["Where is my application?", "मेरो आवेदन कहाँ पुग्यो?"]}
    t["nx"] = ["check", "how", "status", "renew"]

    # ------------------------------------------------------------ national ID
    t = from_service("enid", "national-id", "national id, nid, enid, rastriya parichayapatra, rastriya parichaya patra, parichayapatra, parichaya patra, राष्ट्रिय परिचयपत्र, परिचयपत्र, nin, national identity, id card", ["National ID", "राष्ट्रिय परिचयपत्र"])
    t["o"] = "donidcr"
    enrol = S["enid"]["links"][0]["u"]
    t["A"]["about"] = {"p": ["Already enrolled? Download the electronic copy (eNID) as a PDF from the Citizen Portal. Not enrolled? Start with online pre-enrolment.", "विवरण दर्ता भइसकेको भए Citizen Portal बाट विद्युतीय प्रति (eNID) PDF मा डाउनलोड गर्नुहोस्। नभएको भए अनलाइन पूर्व-दर्ताबाट सुरु गर्नुहोस्।"], "go2": ["u", enrol, ["Pre-enrol", "पूर्व-दर्ता"]]}
    t["A"]["download"] = t["A"]["how"]
    t["A"]["how"] = {"p": ["For a new national ID, enter your details in the pre-enrolment system and book an appointment for your photo and fingerprints.", "नयाँ राष्ट्रिय परिचयपत्रका लागि पूर्व-दर्ता प्रणालीमा विवरण भर्नुहोस् र बायोमेट्रिकका लागि अपोइन्टमेन्ट लिनुहोस्।"], "go": ["u", enrol, ["Open pre-enrolment", "पूर्व-दर्ता खोल्नुहोस्"]]}
    t["A"]["password"] = {"p": ["The first four letters of your English full name in capitals, then the first four digits of your birth date in BS.", "अङ्ग्रेजी पूरा नामका पहिला चार अक्षर ठूला अक्षरमा, त्यसपछि वि.सं. जन्म मितिका पहिला चार अङ्क।"]}
    t["A"]["docs_download"] = t["A"].pop("docs")
    t["A"]["docs"] = {"p": ["The original citizenship certificate. If you moved, the migration certificate. If you are married and your spouse is not named on the citizenship, the marriage certificate.", "नागरिकताको सक्कल प्रमाणपत्र। बसाइँ सरेको भए बसाइँसराइको प्रमाणपत्र। विवाहित भई नागरिकतामा पति वा पत्नीको नाम नभए विवाह दर्ताको प्रमाणपत्र।"], "src": [["Department: questions on the national ID", "विभाग: परिचयपत्रका प्रश्न", "https://donidcr.gov.np/pages/abboyed-asked-questions--rational-identity-10/"]], "on": "2026-12-31"}
    t["no"] = {}
    t["A"]["lost"] = {"p": ["Pay NPR 500 on the copy page of the Citizen Portal. The Cabinet has approved a free copy for a card lost or destroyed in a government body's hands, so ask the office first in that case. How long the new card takes is not stated.", "Citizen Portal को प्रतिलिपि पृष्ठमा रु. ५०० तिर्नुहोस्। सरकारी निकायको जिम्मामा हुँदा हराएको वा नष्ट भएको कार्डको प्रतिलिपि निःशुल्क गर्ने व्यवस्था मन्त्रिपरिषद्ले स्वीकृत गरेको छ, त्यस्तो भए पहिले कार्यालयमा सोध्नुहोस्। नयाँ कार्ड कति दिनमा आउँछ भनी लेखिएको छैन।"], "go": ["u", "https://citizenportal.donidcr.gov.np/ne/nid-card-reprint", ["Open the copy page", "प्रतिलिपिको पृष्ठ खोल्नुहोस्"]]}
    t["sp"] = [{"k": "mobile number, no mobile, sms, otp, code, कोड, मोबाइल नम्बर", "p": ["The code goes to the mobile number given at enrolment. If none is on record, update it at the nearest national ID registration unit.", "कोड दर्ता गर्दा दिएको मोबाइल नम्बरमा आउँछ। नम्बर दर्ता नभए नजिकको राष्ट्रिय परिचयपत्र दर्ता इकाइमा अद्यावधिक गर्नुहोस्।"]}]
    t["A"]["status"] = t["A"]["check"] = {"p": ["Open the Department's check and type your request number or your national ID number. One of the two is enough.", "विभागको पृष्ठ खोलेर आवेदन नम्बर वा राष्ट्रिय परिचयपत्र नम्बर राख्नुहोस्। दुईमध्ये एउटा भए पुग्छ।"], "li": [["An SMS also comes when the card is printed. Then collect it yourself, at the place where you were enrolled.", "कार्ड छापिएपछि SMS पनि आउँछ। त्यसपछि विवरण दर्ता गराएकै ठाउँमा आफैँ गएर बुझ्नुहोस्।"], ["No result or no SMS? Call the Department: 1147 (toll free) or 01-5970449.", "नतिजा वा SMS आएन? विभागमा फोन गर्नुहोस्: टोल फ्री ११४७ वा ०१-५९७०४४९।"]], "go": ["pair", ["https://citizenportal.donidcr.gov.np/en/check-nid-card-status", "https://citizenportal.donidcr.gov.np/ne/check-nid-card-status"], ["Check my card's status", "कार्डको स्थिति हेर्नुहोस्"]], "src": [["Department: questions on the national ID", "विभाग: परिचयपत्रका प्रश्न", "https://donidcr.gov.np/pages/abboyed-asked-questions--rational-identity-10/"]], "on": "2026-12-31"}
    t["lb"] = {"status": ["Is my card printed?", "कार्ड छापियो कि छैन?"]}
    t["nx"] = ["status", "download", "how", "password", "count"]

    # ------------------------------------------------------------ voter
    t = from_service("voter", "voter", "voter, voter id, voter card, voter list, matdata, मतदाता, मतदाता परिचयपत्र, मतदाता नामावली, voting, vote, bhot, भोट, election commission", ["Voter list and card", "मतदाता नामावली र परिचयपत्र"])
    t["o"], t["on"] = "ecn", "2026-12-29"
    t["A"]["check"] = {"p": ["Search for your name on the Election Commission's voter list page.", "निर्वाचन आयोगको मतदाता नामावली पृष्ठमा आफ्नो नाम खोज्नुहोस्।"], "go": ["u", S["voter"]["links"][0]["u"], ["Find my name", "मेरो नाम खोज्नुहोस्"]]}
    t["A"]["status"] = t["A"]["check"]
    t["no"] = {"time": ["How and when the voter card itself is given is not on the site yet. Ask the Election Commission, toll free 1102.", "मतदाता परिचयपत्र कसरी र कहिले पाइन्छ भन्ने यस साइटमा अझै छैन। निर्वाचन आयोगको टोल फ्री ११०२ मा सोध्नुहोस्।"],
               "lost": ["The site has nothing on a lost voter card yet. Ask the Election Commission, toll free 1102.", "हराएको मतदाता परिचयपत्रबारे यस साइटमा अझै छैन। निर्वाचन आयोगको टोल फ्री ११०२ मा सोध्नुहोस्।"]}
    t["A"]["fee"] = {"p": ["The Commission's page says there is no charge for the photo. It names no other fee.", "फोटोको कुनै शुल्क लाग्दैन भनी आयोगको पृष्ठमा लेखिएको छ। अरू शुल्क उल्लेख छैन।"]}
    t["nx"] = ["how", "docs", "check", "count"]
    t["lb"] = {"how": ["How do I register?", "नाम कसरी दर्ता गर्ने?"], "count": ["How many voters?", "मतदाता कति छन्?"]}

    # ------------------------------------------------------------ eSIM
    t = from_service("ntc-esim", "esim", "esim, e sim, sim, सिम, इसिम, ntc, namaste, nepal telecom, नेपाल टेलिकम, sim card", ["Nepal Telecom eSIM", "नेपाल टेलिकम eSIM"])
    t["o"] = "ntc"
    t["A"]["fee"] = {"p": ["A new prepaid eSIM is NPR 90. Turning a SIM into an eSIM is NPR 50, Nepal Telecom's SIM change charge.", "नयाँ प्रिपेड eSIM को रु. ९० हो। SIM बाट eSIM बदल्दा नेपाल टेलिकमको SIM फेर्ने शुल्क रु. ५० लाग्छ।"]}
    t["sp"] = [{"k": "ncell, एनसेल", "no": 1, "nc": 1, "p": ["The site has steps only for Nepal Telecom's eSIM, nothing on Ncell yet.", "यस साइटमा नेपाल टेलिकमको eSIM का चरण मात्र छन्, एनसेलको अझै छैन।"]},
               {"k": "support, phone support, compatible, compatible phone, device, फोनमा चल्छ", "no": 1, "p": ["Which phones take an eSIM is not on the site yet. Nepal Telecom's mobile support is 1498.", "कुन फोनमा eSIM चल्छ भन्ने यस साइटमा अझै छैन। नेपाल टेलिकमको मोबाइल सहायता १४९८ हो।"]}
               ]
    t["nx"] = ["how", "fee", "docs"]
    t["lb"] = {"how": ["How do I get one?", "कसरी लिने?"]}

    # ------------------------------------------------------------ Nagarik App
    t = from_service("nagarik-app", "nagarik-app", "nagarik app, nagarikapp, नागरिक एप, नागरिक एप्स, citizen app", ["Nagarik App", "नागरिक एप"])
    sup = ["Nagarik App support answers at 1101 and helpdesk@nagarikapp.gov.np.", "नागरिक एपको सहायता ११०१ र helpdesk@nagarikapp.gov.np मा पाइन्छ।"]
    t["A"]["contact"] = {"p": sup, "tel": ["1101", "1101"]}
    t["sp"] = [{"k": "login, log in, problem, samasya, समस्या, error, not working, chalena, चलेन, खुलेन, password, पासवर्ड", "p": ["The site has no fix for that. " + sup[0], "यसको समाधान यस साइटमा छैन। " + sup[1]], "tel": ["1101", "1101"]}]
    t["no"] = {"how": ["How to register in the app is not on the site yet. " + sup[0], "एपमा दर्ता गर्ने तरिका यस साइटमा अझै छैन। " + sup[1]]}
    t["nx"] = ["contact"]

    # ------------------------------------------------------------ police report, PAN, NOC, Lok Sewa, traffic fine
    t = from_service("police-report", "police-report", "police report, police clearance, clearance report, clearance, character certificate, charitrik, चारित्रिक, चालचलन, प्रहरी प्रतिवेदन, police certificate", ["Police clearance report", "प्रहरी चारित्रिक प्रमाणपत्र"])
    t["o"] = "police"
    t["A"]["time"] = {"p": ["Within 5 working days, if your details match no suspect.", "तपाईंको विवरण कुनै अभियुक्तसँग नमिलेमा ५ कार्य दिनभित्र।"]}
    t["no"] = {"fee": ["Nepal Police's own answers name no fee for the police report. Ask Nepal Police.", "प्रहरी प्रतिवेदनको शुल्क नेपाल प्रहरीको प्रश्नोत्तरमा छैन। नेपाल प्रहरीमा सोध्नुहोस्।"],
               "docs": ["You need an email address for the portal account. The papers the form asks for are not on the site yet.", "पोर्टलको खाताका लागि इमेल चाहिन्छ। फारामले माग्ने कागजात यस साइटमा अझै छैन।"]}
    t["A"].pop("docs", None)
    t["nx"] = ["how", "time"]

    t = from_service("pan", "pan", "pan, pan card, pan number, प्यान, प्यान कार्ड, sthayi lekha, स्थायी लेखा, ppan", ["Personal PAN", "व्यक्तिगत PAN"])
    t["o"] = "ird"
    t["A"]["how"]["p"] = ["Open the Taxpayer Portal, choose Registration, then PPAN Registration. After the form, go to your tax office once for your fingerprints.", "Taxpayer Portal खोलेर Registration, अनि PPAN Registration छान्नुहोस्। फाराम भरेपछि औँठाछापका लागि एक पटक कर कार्यालय जानुहोस्।"]
    t["A"]["fee"] = {"p": ["A personal PAN is free, by the tax offices' citizen charters.", "कर कार्यालयका नागरिक वडापत्रअनुसार व्यक्तिगत PAN निःशुल्क हो।"]}
    t["A"]["time"] = {"p": ["The same day. The Inland Revenue Office Thamel counts about 1 hour.", "सोही दिन। आन्तरिक राजस्व कार्यालय ठमेलले करिब १ घण्टा भनेको छ।"]}
    t["nx"] = ["how", "docs"]

    t = from_service("noc", "noc", "noc, no objection, no objection certificate, study abroad, abroad study, abroad for study, विदेश अध्ययन, अनापत्ति, anapatti, bidesh padhna", ["NOC to study abroad", "विदेश अध्ययनको NOC"])
    t["no"] = {"fee": ["The ministry's pages give no amount for the NOC. A payment message comes after your application is checked.", "मन्त्रालयका पृष्ठमा NOC को रकम छैन। आवेदन जाँचेपछि शुल्क तिर्ने सन्देश आउँछ।"],
               "time": ["The ministry's pages do not say how many days the NOC takes. Its NOC section: 01-6635419.", "NOC मा कति दिन लाग्छ भनी मन्त्रालयका पृष्ठमा छैन। NOC शाखा: ०१-६६३५४१९।"]}
    t["on"] = "2026-12-28"
    t["nt"] = ["Steps 2 to 6 come from the portal's manual of 2020, so screens may differ.", "चरण २ देखि ६ पोर्टलको २०२० को पुस्तिकाबाट हुन्, स्क्रिन फरक हुन सक्छन्।"]
    t["nx"] = ["how", "docs"]

    t = from_service("loksewa", "loksewa", "loksewa, lok sewa, loksewa form, lok sewa form, लोक सेवा, लोकसेवा, psc, government job, sarkari jagir, सरकारी जागिर, vacancy, बिज्ञापन, विज्ञापन, darkhast, दरखास्त", ["Lok Sewa application", "लोक सेवा दरखास्त"])
    t["o"] = "psc"
    t["A"]["where"] = {"p": ["On the Public Service Commission's online application system. Read the advertisement first, then log in and apply for that post.", "लोक सेवा आयोगको अनलाइन दरखास्त प्रणालीमा। पहिले विज्ञापन पढ्नुहोस्, अनि लगइन गरी त्यो पदमा दरखास्त दिनुहोस्।"]}
    t["A"]["fee"] = {"p": ["Each notice sets its own fee. The notice of 27 Falgun 2082 asked NPR 500, and NPR 150 for each extra inclusive group.", "दस्तुर हरेक विज्ञापनमा तोकिन्छ। २०८२ फागुन २७ को विज्ञापनमा रु. ५०० र थप प्रत्येक समावेशी समूहको रु. १५० थियो।"]}
    t["no"] = {"time": ["Closing dates are not on this site. Each advertisement of the Public Service Commission gives its own.", "अन्तिम मिति यस साइटमा छैन। लोक सेवा आयोगको प्रत्येक विज्ञापनमा त्यसको मिति हुन्छ।"],
               }
    t["nx"] = ["how", "contact"]

    t = from_service("farmer-listing", "farmer-listing", "farmer, farmers, kisan, kishan, krishak, किसान, कृषक, farmer listing, farmer registration, farmer card, farmer id card, suchikaran, सूचीकरण, सूचिकरण, vargikaran, bargikaran, वर्गीकरण, kisan suchikaran, kisan bargikaran, kisan card, किसान परिचयपत्र", ["Farmer listing and card", "किसान सूचीकरण र परिचयपत्र"])
    t["o"] = "o-aitc"
    t["A"]["where"] = {"p": ["Online in the Farmer Listing System. Your ward office checks the application.", "किसान सूचीकरण प्रणालीमा अनलाइन। निवेदन वडा कार्यालयले जाँच्छ।"]}
    t["A"]["renew"] = {"p": ["The sample card says it is valid for three years and is then renewed every three years.", "नमुना परिचयपत्रअनुसार अवधि ३ वर्ष हुन्छ, त्यसपछि प्रत्येक ३ वर्षमा नवीकरण गर्नुपर्छ।"]}
    t["no"] = {"time": ["15 days at least: the ward's list stays open that long for objections. The full time is not stated. Helpline, toll free: 16600195000.", "कम्तीमा १५ दिन: वडाको सूची दाबी विरोधका लागि त्यति दिन खुला रहन्छ। पूरा समय लेखिएको छैन। टोल फ्री: १६६००१९५०००।"],
               "fee": ["The site found no fee named in the directive. Ask the helpline, toll free 16600195000.", "निर्देशिकामा शुल्कको कुरा भेटिएन। टोल फ्री १६६००१९५००० मा सोध्नुहोस्।"]}
    t["nx"] = ["how", "docs", "contact"]

    t = from_service("traffic-fine", "traffic-fine", "traffic fine, traffic, ट्राफिक, traffic jariwana, jariwana, jarivana, जरिवाना, chit, चिट, violation, ट्राफिक जरिवाना, traffic challan", ["Traffic fine", "ट्राफिक जरिवाना"])
    t["A"]["about"] = t["A"]["how"] = {"p": ["Pay from the Nagarik App, or in eSewa or Khalti under Traffic Fine Payment (Digital Chit).", "नागरिक एपबाट, वा eSewa वा Khalti मा Traffic Fine Payment (Digital Chit) खोजेर तिर्नुहोस्।"], "ol": t["A"]["how"]["ol"]}
    t["A"]["offline"] = {"p": ["You can also pay at Rastriya Banijya Bank and keep the voucher.", "राष्ट्रिय वाणिज्य बैंकमा तिरेर भौचर राख्न पनि सकिन्छ।"]}
    t["nt"] = ["The notice is dated 2081-09-16 BS, from the Kathmandu Valley office.", "सूचना २०८१-०९-१६ को हो, काठमाडौं उपत्यकाको कार्यालयबाट।"]
    t["go"] = ["svc", "traffic-fine"]
    t["no"] = {"fee": ["Fine amounts are not on the site. You can see your own under Violation Records in the Nagarik App.", "कुन गल्तीमा कति जरिवाना भन्ने यस साइटमा छैन। आफ्नो जरिवाना नागरिक एपको Violation Records मा हेर्नुहोस्।"]}
    t["A"]["status"] = {"p": ["Open the Driving License tab in the Nagarik App and go to Violation Records.", "नागरिक एपमा Driving License ट्याब खोलेर Violation Records मा हेर्नुहोस्।"]}
    t["nx"] = ["how", "status", "offline"]
    t["lb"] = {"how": ["How do I pay?", "कसरी तिर्ने?"], "status": ["How do I see my fines?", "आफ्नो जरिवाना कसरी हेर्ने?"]}
    t["sp"] = [{"k": "helmet, हेलमेट, speed, drink, मापसे, मादक", "no": 1, "p": t["no"]["fee"]}]

    # ------------------------------------------------------------ travel, immigration and customs
    USD = lambda s: [[None, [[T(r[0]), [[f"USD {r[1]}", f"{ne_n(r[1])} अमेरिकी डलर"]]] for r in s["fees"]["rows"]]]][0]
    TIME = ["How long it takes is not on the site yet. Ask the Department of Immigration: 01-4529660.", "कति समय लाग्छ भन्ने यस साइटमा अझै छैन। अध्यागमन विभागमा सोध्नुहोस्: ०१-४५२९६६०।"]
    for sid, need, n, off, nx, rel in (
            ("arrival-visa", "arrival-card", ["Arrival form and visa on arrival", "आगमन फाराम र अन अराइभल भिसा"], "immigration", ["how", "docs", "fee"], ["e-visa", "visa-extension", "customs-visitor"]),
            ("e-visa", "e-visa", ["E-visa before travel", "यात्राअघि ई-भिसा"], "immigration", ["how", "docs", "fee"], ["arrival-card"]),
            ("visa-extension", "visa-extension", ["Visa extension and overstay", "भिसा थप र ओभरस्टे"], "immigration", ["how", "fee", "limit"], ["arrival-card"]),
            ("nepali-departure", "go-abroad", ["Papers for flying abroad", "विदेश जाँदा चाहिने कागजात"], "immigration", ["docs", "how"], ["customs-home"]),
            ("customs-nepali", "customs-home", ["Customs when coming home", "विदेशबाट फर्कँदा भन्सार"], "customs", ["limit", "how"], ["customs-visitor"]),
            ("customs-visitor", "customs-visitor", ["Customs for foreign visitors", "विदेशी आगन्तुकका लागि भन्सार"], "customs", ["limit", "how"], ["customs-home", "arrival-card"])):
        t = from_service(sid, need, n[0].lower() + ", " + n[1], n)
        t["o"], t["nx"], t["rel"] = off, nx, rel
        s = S[sid]
        if s.get("fees"):
            t["A"]["fee"] = {"p": ["The same fee on arrival and online. It allows more than one entry.", "आइपुग्दा वा अनलाइन, शुल्क उही हो। एकभन्दा बढी पटक प्रवेश गर्न मिल्छ।"], "tb": USD(s)}
        elif s.get("fee"):
            t["A"]["fee"] = {"p": T(s["fee"])}
        if s.get("lists"):
            t["A"]["limit"] = {"p": [s["lists"][0]["h"]["en"] + ":", s["lists"][0]["h"]["ne"] + ":"], "li": [T(x) for x in s["lists"][0]["li"]], "more": [T(s["lists"][1]["h"]), {"li": [T(x) for x in s["lists"][1]["li"]]}]}
            t["no"] = {"fee": ["Duty rates are not on the site yet. Ask the airport customs office: 01-4470382.", "भन्सार दर यस साइटमा अझै छैन। विमानस्थल भन्सार कार्यालयमा सोध्नुहोस्: ०१-४४७०३८२।"]}
        else:
            t["no"] = {"time": TIME}
    # one thing asked about (gold, a phone, cash) is answered with that line of the card, not with the whole list
    for sid, top, want in (("customs-nepali", "customs-home", (("gold, sun, suna, sunko, gahana, jewellery, jewelry, silver, chandi, सुन, सुनको, गहना, चाँदी", ((0, 2), (1, 1), (1, 2))),
                                          ("phone, mobile, laptop, tablet, camera, watch, मोबाइल, फोन, ल्यापटप, ट्याब्लेट, क्यामेरा, घडी", ((0, 0), (0, 3), (1, 0))),
                                          ("tv, television, fridge, washing machine, टिभी, टेलिभिजन, फ्रिज", ((0, 3), (1, 0))),
                                          ("liquor, alcohol, whisky, raksi, madira, food, clothes, मदिरा, रक्सी, खानेकुरा, लुगा", ((0, 1), (1, 3))),
                                          ("cigarette, cigarettes, churot, चुरोट", ((1, 3),)))),
                      ("customs-visitor", "customs-visitor", (("cash, dollar, dollars, money, currency, नगद, डलर", ((1, 0),)), ("gold, silver, jewellery, jewelry, सुन, गहना, चाँदी", ((1, 1),)),
                                           ("drone, ड्रोन", ((1, 2),)), ("phone, mobile, laptop, camera, मोबाइल, ल्यापटप, क्यामेरा", ((0, 0),)),
                                           ("liquor, alcohol, whisky, beer, मदिरा, बियर", ((0, 1),)), ("cigarette, cigarettes, cigar, tobacco, चुरोट, सुर्ती", ((0, 2),)),
                                           ("medicine, medicines, औषधि", ((0, 3),)), ("antique, antiques, statue, मूर्ति, कलाकृति", ((2, 2),)), ("souvenir, souvenirs, gift, gifts, उपहार", ((2, 0), (2, 1)))))):
        LS = S[sid]["lists"]
        def line(a, b): h, x = LS[a]["h"], LS[a]["li"][b]; return [f'{x["en"]} ({h["en"].lower()}).', f'{x["ne"]} ({h["ne"]})।']
        out[top]["sp"] = [{"k": k, "p": line(*at[0])} if len(at) == 1 else {"k": k, "p": ["The customs rules for this:", "यसबारे भन्सारको नियम:"], "li": [line(*x) for x in at]} for k, at in want]
        out[top]["sp"].insert(0, {"k": "price, bhau, mulya, rate, भाउ, मूल्य", "no": 1, "nc": 1, "p": ["Prices are not on this site, only the customs limits.", "मूल्य यस साइटमा छैन, भन्सारको सीमा मात्र छ।"]})
        out[top]["sp"].append({"k": "bring, lyauna, lyaune, lyaudai, allowed, allowance, ल्याउन, ल्याउने", "p": out[top]["A"]["limit"]["p"], "li": out[top]["A"]["limit"]["li"], "more": out[top]["A"]["limit"]["more"]})
    # a visa for another country is not on this site; who gets a visa of Nepal is asked with the word citizen
    out["arrival-card"]["sp"] = [
        {"k": "citizen, citizens, national, nationals, नागरिक, नागरिकले, नागरिकलाई", "p": ["Indian citizens need no visa. Most others can take a tourist visa on arrival; some apply at a Nepali mission before they travel.", "भारतीय नागरिकलाई भिसा चाहिँदैन। अरू धेरैले नेपाल आएर पर्यटक भिसा लिन सक्छन्, केहीले यात्राअघि नेपाली नियोगमा आवेदन दिनुपर्छ।"],
         "li": [["At a mission first: Nigeria, Ghana, Zimbabwe, Eswatini, Cameroon, Somalia, Liberia, Ethiopia, Iraq, Palestine, Afghanistan, Syria and ordinary passports of Iran", "पहिले नियोगमा: नाइजेरिया, घाना, जिम्बाब्वे, इस्वाटिनी, क्यामरुन, सोमालिया, लाइबेरिया, इथियोपिया, इराक, प्यालेस्टाइन, अफगानिस्तान, सिरिया र इरानको साधारण राहदानी"]]},
        {"k": "usa, america, us, uk, canada, australia, japan, korea, dubai, uae, qatar, europe, schengen, india, china, अमेरिका, जापान, अष्ट्रेलिया, क्यानडा, कोरिया, दुबई", "no": 1, "nc": 1, "p": ["The site covers visas for Nepal only. For another country, ask that country's embassy.", "यस साइटमा नेपालको भिसाबारे मात्र छ। अर्को देशको भिसाका लागि त्यही देशको दूतावासमा सोध्नुहोस्।"]}]
    out["visa-extension"]["A"]["limit"] = {"p": ["A tourist may stay 150 days from January to December.", "पर्यटकले जनवरीदेखि डिसेम्बरसम्म बढीमा १५० दिन बस्न पाउँछन्।"]}

    # the kinds of a service, each with its price and time (data/options.json); without kinds, the price and time answer those questions
    FM = {f["id"]: [f["id"], T(f["title"]), ["Official form, fill in and print", "आधिकारिक फाराम, भरेर छाप्ने"]] for f in forms}
    PR, TM, NP = ["Price", "शुल्क"], ["Time", "समय"], ["not published", "प्रकाशित छैन"]
    for t in out.values():
        O = options.get(t.get("svc"))
        if not O or not O.get("opts"):
            continue
        val = lambda o, k: T(o[k]) if o.get(k) else NP
        sh = O.get("shared_steps", O.get("shared", "all"))
        t["op"] = [[o["id"], T(o["t"]), o["k"], o["p"], 0,
                    {"li": [T(y) for y in o["li"][:3]], "src": [T(y[0]) + [y[1]] for y in o["src"]], "on": o.get("on") or "2026-12-29",
                     **({} if o.get("online") else {"f": [val(o, "price"), T(o["price_s"]) if o["price_s"] else 0, val(o, "time"), T(o["time_s"]) if o["time_s"] else 0]}),
                     **({"st": 1} if sh == "all" or o["id"] in sh else {}), **({"go": ["pair", T(o["go"][0]), T(o["go"][1])] if isinstance(o["go"][0], dict) else ["u", o["go"][0], T(o["go"][1])]} if o.get("go") else {}), **({"pv": o["pv"]} if "pv" in o else {}), **({"fm": FM[o["form"]]} if o.get("form") else {})}] for o in O["opts"]]
        if any(o.get("price") or o.get("time") for o in O["opts"]) and t["svc"] not in ("e-visa", "arrival-visa"):
            t["A"].setdefault("fee", {})["tb"] = [[PR, TM], [[T(o["t"]), [val(o, "price"), val(o, "time")]] for o in O["opts"] if not o.get("online")]]
            t["A"]["fee"].setdefault("p", ["Price and time of each kind, as the office states them.", "हरेक किसिमको शुल्क र समय, कार्यालयले भनेअनुसार।"])
            if t.get("no"):
                t["no"].pop("fee", None)
            t["A"]["fee"].pop("more", None)
            if "time" not in t["A"]:
                t["A"]["time"] = {**t["A"]["fee"], "p": ["Price and time of each kind, as the office states them.", "हरेक किसिमको शुल्क र समय, कार्यालयले भनेअनुसार।"]}
                (t.get("no") or {}).pop("time", None)

    # ------------------------------------------------------------ used straight from the site
    def from_direct(did, need, k, n):
        c = D[did]
        u = c["go"]["u"]
        t = topic(need, n, k, dx=did)
        t["go"] = ["pair", [u["en"], u["ne"]], T(c["go"]["t"])] if isinstance(u, dict) else ["u", u, T(c["go"]["t"])]
        t["src"], t["on"] = srcs((c["office"]["en"], c["office"]["ne"], c["src"][0])), "2026-12-29"
        t["A"]["about"] = {"p": T(c["sum"])}
        return t
    t = from_direct("rates", "rates", "exchange rate, exchange, forex, विनिमय दर, विनिमय, satahi dar, सटही दर, dollar rate, dollar bhau, dollar price, usd, usd rate, डलर भाउ, डलर दर, डलरको भाउ, euro rate, euro, riyal rate, riyal, dirham rate, dirham, ringgit rate, yen rate, pound rate, currency rate, currency, mudra dar", ["Exchange rates", "विनिमय दर"])
    t["live"] = 1
    t["A"]["about"] = {"p": ["Nepal Rastra Bank publishes buying and selling rates every day. Banks' own rates may differ.", "नेपाल राष्ट्र बैंकले हरेक दिन खरिद र बिक्री दर प्रकाशन गर्छ। बैंकका आफ्नै दर फरक हुन सक्छन्।"]}
    t["nt"] = ["Banks' own rates may differ.", "बैंकका आफ्नै दर फरक हुन सक्छन्।"]
    t["A"]["fee"] = t["A"]["count"] = t["A"]["about"]

    t = from_direct("imei", "imei", "imei, mdms, phone registration, mobile registration, mobile darta, मोबाइल दर्ता, phone registered, mobile registered, is my phone registered, phone lost, lost phone, phone harayo, mobile harayo, मोबाइल हरायो, फोन हरायो, stolen phone, phone stolen, phone chori, mobile chori, मोबाइल चोरी, फोन दर्ता", ["Phone registration (IMEI)", "मोबाइल दर्ता (IMEI)"])
    t["o"] = "nta"
    t["A"]["about"] = {"p": ["Dial *#06# to see the phone's IMEI, then check that number on the telecom authority's page.", "मोबाइलमा *#06# डायल गरी IMEI हेर्नुहोस्, अनि त्यो नम्बर दूरसञ्चार प्राधिकरणको पृष्ठमा जाँच्नुहोस्।"]}
    t["A"]["how"] = t["A"]["status"] = t["A"]["about"]
    t["A"]["lost"] = {"p": ["The telecom authority's phone system has a page for lost or stolen phones. To report a theft, turn to Nepal Police.", "दूरसञ्चार प्राधिकरणको मोबाइल प्रणालीमा हराएको वा चोरी भएको मोबाइलको पृष्ठ छ। चोरीको उजुरी नेपाल प्रहरीमा दिनुहोस्।"], "go": ["u", D["imei"]["links"][0]["u"], ["Lost or stolen status", "हराएको मोबाइलको स्थिति"]], "of": "police"}
    t["nx"] = ["lost"]

    t = from_direct("hello-sarkar", "gunaso", "complaint, complain, complaints, gunaso, गुनासो, ujuri, उजुरी, hello sarkar, हेलो सरकार, grievance, complain about government office, complain government", ["Complaint to the government", "सरकारसँग गुनासो"])
    t["o"] = "hello-sarkar"
    t["A"]["about"] = {"p": ["Register it with Hello Sarkar online, with no sign-in, or call 1111.", "हेलो सरकारमा साइन इन नगरी अनलाइन दर्ता गर्नुहोस्, वा ११११ मा फोन गर्नुहोस्।"], "tel": ["1111", "1111"]}
    t["A"]["how"] = t["A"]["about"]
    lk = D["hello-sarkar"]["links"][0]["u"]
    t["A"]["status"] = {"p": ["Use the portal's tracking page. It asks for your ticket number and a password.", "पोर्टलको स्थिति हेर्ने पृष्ठमा जानुहोस्। त्यसले टिकट नम्बर र पासवर्ड माग्छ।"], "go": ["pair", [lk["en"], lk["ne"]], ["Track a complaint", "गुनासोको स्थिति"]]}
    t["nx"] = ["status"]
    t["rel"] = ["corruption"]

    t = from_direct("ciaa", "corruption", "corruption, bhrastachar, bhrashtachar, भ्रष्टाचार, bribe, ghus, घुस, akhtiyar, अख्तियार, ciaa, ghoos", ["Corruption complaint", "भ्रष्टाचारको उजुरी"])
    t["o"] = "ciaa"
    t["A"]["about"] = {"p": ["Use the anti-corruption commission's online form, or call its hotline 107. You can stay anonymous.", "अख्तियार दुरुपयोग अनुसन्धान आयोगको अनलाइन फारम भर्नुहोस्, वा हटलाइन १०७ मा फोन गर्नुहोस्। नाम नखुलाई पनि उजुरी गर्न सकिन्छ।"], "tel": ["107", "107"]}
    t["A"]["how"] = t["A"]["where"] = t["A"]["about"]
    t["A"]["docs"] = {"p": ["Your name, who the complaint is about, a subject and a description. Evidence is optional: PDF, JPG or PNG up to 10 MB.", "तपाईंको नाम, कसको विरुद्ध, विषय र विवरण। प्रमाण ऐच्छिक हो: PDF, JPG वा PNG, बढीमा १० MB।"]}
    t["nx"] = ["docs"]

    # ------------------------------------------------------------ payment rules, from the common questions
    F = {x["id"]: x for x in faq}

    def fq(fid):
        x = F[fid]
        return {"src": [[s["label"]["en"], s["label"]["ne"], s["url"]] if isinstance(s["label"], dict) else [s["label"], s["label"], s["url"]] for s in x.get("sources") or []], "on": x.get("read_on", ""), "full": [x["a"]["en"], x["a"]["ne"]], "q": [x["q"]["en"], x["q"]["ne"]]}
    dc = fq("dollar-card-how")
    t = topic("dollar-card", ["Prepaid dollar card", "प्रिपेड डलर कार्ड"], "dollar card, usd card, prepaid card, dolar card, डलर कार्ड, प्रिपेड कार्ड, international card, अन्तर्राष्ट्रिय कार्ड, online payment abroad", o="nrb")
    t["src"], t["on"] = dc["src"], dc["on"]
    t["A"]["about"] = t["A"]["how"] = {"p": ["Ask a bank that issues one. You need an account there, updated KYC and a PAN, and you can load up to USD 500 a year.", "डलर कार्ड दिने बैंकमा निवेदन दिनुहोस्। त्यहीँ खाता, अद्यावधिक केवाईसी र प्यान चाहिन्छ, र वर्षमा ५०० अमेरिकी डलरसम्म राख्न पाइन्छ।"], "more": [["The full rule", "पूरा नियम"], {"p": dc["full"]}]}
    t["A"]["limit"] = {"p": ["USD 500 in one year, at once or in parts. If you earn dollars online, what you earned plus USD 500, up to USD 10,000.", "एक वर्षमा ५०० अमेरिकी डलर, एकै पटक वा पटक पटक। अनलाइन सेवा बेचेर डलर कमाउनेले कमाएको रकम र ५०० डलरसम्म, बढीमा १०,००० डलर।"]}
    t["A"]["docs"] = {"p": ["An account at the bank, updated KYC, a PAN, and your declaration that you hold no such card at another bank.", "सोही बैंकमा खाता, अद्यावधिक केवाईसी, प्यान, र अर्को बैंकबाट यस्तो कार्ड नलिएको स्वघोषणा।"]}
    bk = fq("dollar-card-banks")
    N_BANK = len(F["dollar-card-banks"]["a"]["en"].split("2026: ")[1].split(". Other")[0].split(", "))
    t["A"]["banks"] = {"p": [f"{N_BANK} banks show a dollar card on their own sites. Others may issue one too.", f"{ne_n(N_BANK)} बैंकका आफ्नै साइटमा डलर कार्ड भेटियो। अरूले पनि दिएका हुन सक्छन्।"], "li": [], "src": [], "on": bk["on"]}
    t["A"]["fee"] = {"p": ["Each bank sets its own fee, so ask the bank.", "शुल्क बैंकअनुसार फरक हुन्छ, त्यसैले बैंकमै सोध्नुहोस्।"]}
    t["sp"] = [{"k": "atm, pos, एटीएम", "p": ["No. The prepaid dollar card works for online payments only, not at an ATM or a card machine.", "चल्दैन। प्रिपेड डलर कार्ड अनलाइन भुक्तानीमा मात्र चल्छ, एटीएम वा कार्ड मेसिनमा होइन।"]}]
    t["nx"] = ["limit", "banks", "docs"]

    def one(tid, fid, n, k, p, **kw):
        x = fq(fid)
        t = topic(tid, n, k, src=x["src"], on=x["on"], **kw)
        t["A"]["about"] = {"p": p, "more": [["Read it all", "पूरा पढ्नुहोस्"], {"p": x["full"]}]}
        for z in ("limit", "how", "fee"):
            t["A"][z] = t["A"]["about"]
        return t
    ids = {"it": "it-companies-foreign-payments", "free": "freelancers-service-exporters", "tele": "telecom-and-it-other-changes", "wb": "dpi-90-million"}
    one("freelancer", ids["free"], ["Earning dollars online", "अनलाइन डलर कमाउने"], "freelancer, freelance, फ्रिलान्सर, freelancer dollar card, earn dollars, earn dollar, dollar kamaune, डलर कमाउने, sell services online, upwork, fiverr",
        ["Your card may hold up to USD 10,000. For buying from abroad, your yearly limit is what you earned plus USD 500, up to USD 10,000.", "कार्डमा १०,००० अमेरिकी डलरसम्म राख्न पाइन्छ। विदेशबाट खरिदको वार्षिक सीमा कमाएको रकम र ५०० डलर हो, बढीमा १०,००० डलर।"], o="nrb", rel=["dollar-card"])
    one("it-company", ids["it"], ["IT company payments abroad", "आईटी कम्पनीको विदेश भुक्तानी"], "software company, tech company, information technology company, आईटी कम्पनी, सूचना प्रविधि कम्पनी, company software payment, cloud payment, software subscription",
        ["Since 10 December 2026, a bank may issue an IT based industry a card of up to USD 3,000 a year for software. A service exporter's card limit is now USD 10,000 a year.", "सन् २०२६ डिसेम्बर १० देखि आईटीमा आधारित उद्योगले सफ्टवेयरका लागि वार्षिक ३,००० अमेरिकी डलरसम्मको कार्ड पाउन सक्छ। सेवा निर्यात गर्नेको सीमा अब वार्षिक १०,००० डलर छ।"], o="nrb")
    one("telecom-rules", ids["tele"], ["Foreign exchange rules of October 2026", "२०८३ असोजको विदेशी विनिमय व्यवस्था"], "satellite, स्याटेलाइट, starlink, foreign exchange rules, foreign currency guarantee, service import limit",
        ["Telecom providers may pay up to USD 500,000 a year for rented satellite service, up from USD 100,000. Two other limits changed too.", "दूरसञ्चार सेवा प्रदायकले भाडाको स्याटेलाइट सेवाबापत वार्षिक ५ लाख अमेरिकी डलरसम्म तिर्न पाउँछन्, पहिले १ लाख थियो। अरू दुई सीमा पनि फेरिएका छन्।"], o="nrb")
    one("office-time", "office-decision-time", ["How fast an office must decide", "कार्यालयले निर्णय दिने समय"], "how long office decide, how long can an office take, decision time, decide on my application, office delay, same day decision, file return, निर्णय दिने समय, निवेदनमा निर्णय, कति दिनमा निर्णय, कार्यालय ढिलाइ, सोही दिन निर्णय",
        ["The same day or the next day for a routine service. This is the rule for federal offices since 12 Asoj 2083.", "नियमित सेवामा सोही दिन वा भोलिपल्टसम्म। २०८३ असोज १२ देखि सङ्घीय कार्यालयका लागि यही नियम छ।"], rel=["office-track"])
    one("office-track", "track-application-complaint", ["Tracking an application at an office", "निवेदनको अवस्था हेर्ने"], "track my application, track application, application status, tracking number, file status, complain about service, निवेदनको अवस्था, निवेदन ट्र्याक, ट्र्याकिङ नम्बर, फाइल कहाँ पुग्यो",
        ["The 2083 rules say the office must give you a tracking number when you file. One system for all federal offices is due within six months of 12 Asoj 2083, so some may still work on paper.", "२०८३ को नियमअनुसार दर्ता गर्दा कार्यालयले ट्र्याकिङ नम्बर दिनुपर्छ। सबै सङ्घीय कार्यालयको एउटै प्रणाली २०८३ असोज १२ बाट छ महिनाभित्र चलाउने भनिएको छ, त्यसैले कतिपयमा कागजी प्रक्रिया नै हुन सक्छ।"], rel=["office-time", "gunaso"])
    one("wb-project", ids["wb"], ["World Bank and ADB digital project", "विश्व बैंक र एडीबीको डिजिटल परियोजना"], "world bank, विश्व बैंक, adb, एडीबी, 90 million, dpi, digital public infrastructure, world bank digital project",
        ["A joint project of about USD 90 million: USD 50 million from the World Bank and USD 40 million from ADB, both approved in early 2026.", "करिब ९ करोड अमेरिकी डलरको संयुक्त परियोजना: विश्व बैंकको ५ करोड र एडीबीको ४ करोड, दुवै सन् २०२६ को सुरुमा स्वीकृत।"])
    topic("india-qr", ["Paying in India from a Nepali app", "नेपाली एपबाट भारतमा भुक्तानी"], "india qr, qr india, india payment, payment india, paying india, pay india, india esewa, esewa india, india khalti, fonepay india, भारतमा भुक्तानी, भारत क्यूआर, भारतमा क्यूआर, india ma payment, upi", o="nrb")["A"]["about"] = {
            "p": ["The site has nothing confirmed on this. The central bank's notices we read name no such service, so ask Nepal Rastra Bank or your bank.", "यसबारे यस साइटमा पुष्टि भएको कुरा छैन। हामीले पढेका राष्ट्र बैंकका सूचनामा यस्तो सेवा उल्लेख छैन, त्यसैले नेपाल राष्ट्र बैंक वा आफ्नो बैंकमा सोध्नुहोस्।"], "ct": 1}

    # ------------------------------------------------------------ public figures: into the service topics, and three of their own
    def count(t, sid, p, li=None, extra=None, more=None):
        x = X[sid]
        c = {"p": p, "src": [[x["doc"]["en"], x["doc"]["ne"], x["src"]]], "on": "", "pub": x.get("published", ""), "go": ["data", sid, ["See the figures", "तथ्याङ्क हेर्नुहोस्"]]}
        if li: c["tb"] = [None, li]
        if more: c["more"] = more
        if extra: c.update(extra)
        out[t]["A"]["count"] = c
        return c

    def row(o):
        return [T(o["t"]), [[en_n(o["v"]), ne_n(o["v"])]]]
    st = X["nid"]["charts"][0]["rows"]
    w = X["nid"]["when"]
    v = [x["v"] for x in st]
    count("national-id", "nid", [f"{en_n(v[2])} national ID cards were distributed up to Asoj 2083 (mid-October 2026).", f"२०८३ असोजसम्म {ne_n(v[2])} राष्ट्रिय परिचयपत्र वितरण भएका छन्।"], [row(st[0]), row(st[1])],
          {"more": [["How the count works", "यो कसरी गनिएको हो"], {"p": T(X["nid"]["notes"][0])}]})
    pz = X["pan"]["tiles"][0]["v"]
    count("pan", "pan", [f"There were {en_n(pz)} active PANs at Falgun 2082 (mid-March 2026).", f"२०८२ फागुनसम्म {ne_n(pz)} सक्रिय प्यान थिए।"], [row(x) for x in X["pan"]["charts"][0]["rows"][:2]])
    tl = X["licence"]["tiles"]
    count("driving-licence", "licence", [f"{en_n(tl[0]['v'])} smart-card licences were distributed up to Falgun 2082 (mid-March 2026).", f"२०८२ फागुनसम्म {ne_n(tl[0]['v'])} स्मार्ट कार्ड अनुमतिपत्र वितरण भएका छन्।"], None,
          {"more": [T(X["licence"]["news"]["by"]), {"p": T(X["licence"]["news"]["p"])}]})
    pt = X["passport"]["tiles"][0]["v"]
    pr = X["passport"]["charts"][0]["rows"]
    count("passport", "passport", [f"{en_n(pt)} e-passports were issued from Mangsir 2078 up to Falgun 2082 (mid-March 2026).", f"२०७८ मंसिरदेखि २०८२ फागुनसम्म {ne_n(pt)} विद्युतीय राहदानी जारी भएका छन्।"], [row(x) for x in pr[-2:]])
    vt = X["voters"]["tiles"]
    sx = X["voters"]["charts"][0]["rows"]
    pvr = X["voters"]["charts"][1]["rows"]
    count("voter", "voters", [f"Nepal has {en_n(vt[0]['v'])} voters on the final roll of 30 Asoj 2083.", f"२०८३ असोज ३० को अन्तिम नामावलीमा {ne_n(vt[0]['v'])} मतदाता छन्।"], [row(sx[0]), row(sx[1])],
          {"pvn": [[en_n(x["v"]), ne_n(x["v"])] for x in pvr], "more": [["By province", "प्रदेशअनुसार"], {"tb": [None, [row(x) for x in pvr]]}]})
    assert [x["t"]["en"] for x in pvr] == ["Koshi", "Madhesh", "Bagmati", "Gandaki", "Lumbini", "Karnali", "Sudurpashchim"]
    tt = {x["t"]["en"]: x for x in X["telecom"]["tiles"]}
    g4, ft, sim, bb = (tt[k] for k in ("4G subscriptions", "FTTH (fibre) subscriptions", "Mobile subscriptions (SIMs)", "Broadband subscriptions, all kinds"))
    def fig(tid, sid, n, k, p, li, **kw):
        t = topic(tid, n, k, **kw)
        count(tid, sid, p, li)
        t["A"]["about"] = t["A"]["fee"] = t["A"]["count"]
        return t
    op = X["telecom"]["charts"]
    og = next(c for c in op if c["t"]["en"] == "4G by operator")["rows"]
    of = next(c for c in op if c["t"]["en"] == "FTTH by provider")["rows"]
    om = next(c for c in op if c["t"]["en"] == "Mobile subscriptions by operator")["rows"]
    when = ("at the end of November 2026", "सन् २०२६ नोभेम्बर मसान्तसम्म")
    fig("data-4g", "telecom", ["4G users", "फोरजी प्रयोगकर्ता"], "4g, 4g users, 4g user, lte, फोरजी, फोर जी, 4g subscribers", [f"There were {en_n(g4['v'])} 4G subscriptions {when[0]}. A person with two SIMs counts twice.", f"{when[1]} {ne_n(g4['v'])} फोरजी ग्राहक छन्। दुई सिम भएको व्यक्ति दुई पटक गनिन्छ।"], [row(x) for x in og], o="nta", rel=["data-ftth", "data-mobile"])
    fig("data-ftth", "telecom", ["Fibre internet users", "फाइबर इन्टरनेट प्रयोगकर्ता"], "ftth, fiber, fibre, fiber internet, fibre internet, फाइबर, फाइबर इन्टरनेट, broadband, ब्रोडब्यान्ड", [f"There were {en_n(ft['v'])} fibre (FTTH) subscriptions {when[0]}.", f"{when[1]} {ne_n(ft['v'])} फाइबर (एफटीटीएच) ग्राहक छन्।"], [row(x) for x in of] + [row(bb)], o="nta", rel=["data-4g"])
    fig("data-mobile", "telecom", ["Mobile users", "मोबाइल ग्राहक"], "mobile users, mobile user, sim users, mobile subscribers, sim cards users, मोबाइल प्रयोगकर्ता, मोबाइल ग्राहक", [f"There were {en_n(sim['v'])} mobile subscriptions (SIMs) {when[0]}.", f"{when[1]} {ne_n(sim['v'])} मोबाइल ग्राहक (सिम) छन्।"], [row(x) for x in om], o="nta", rel=["data-4g"])
    share = lambda x: [T(x["t"]), [[f'{x["v"]}%', f'{x["v"]}%'.translate(str.maketrans("0123456789", "०१२३४५६७८९"))]]]
    net = {c["id"]: c["rows"] for c in X["internet"]["charts"]}
    z = share(net["use"][0])[1][0]
    q = fig("data-internet", "internet", ["Internet users", "इन्टरनेट प्रयोगकर्ता"], "internet users, internet user, internet penetration, internet use, internet access, how many people use internet, इन्टरनेट प्रयोगकर्ता, इन्टरनेट प्रयोग, इन्टरनेटको पहुँच, internet prayogkarta",
        [f"{z[0]} of people aged 15 to 49 use the internet, in the national survey of 2024-25.", f"राष्ट्रिय सर्वेक्षण २०२४-२५ अनुसार १५ देखि ४९ वर्षका {z[1]} मानिसले इन्टरनेट चलाउँछन्।"], [share(net["use"][1]), share(net["who"][2]), share(net["who"][3])], rel=["data-4g", "data-ftth"])
    q["A"]["count"]["more"] = [["By province", "प्रदेशअनुसार"], {"tb": [None, [share(x) for x in net["prov"]]]}]
    cv = X["civil"]["tiles"][0]["v"]
    fig("data-civil", "civil", ["Civil registration figures", "घटना दर्ताको तथ्याङ्क"], "how many births, births registered, how many births registered, civil registration count, जन्म दर्ता संख्या, घटना दर्ता संख्या, कति जन्म दर्ता", [f"{en_n(cv)} events were registered online up to Asoj 2083 (mid-October 2026).", f"२०८३ असोजसम्म {ne_n(cv)} घटना अनलाइन दर्ता भएका छन्।"], [row(x) for x in X["civil"]["charts"][0]["rows"][:3]], o="donidcr")
    pp = X["payments"]
    qa = pp["charts"][0]["rows"]
    assert [x["t"]["en"] for x in (qa[0], qa[-2], qa[-1])] == ["Asar 2079", "Asar 2082", "Asar 2083"]
    ptl = pp["tiles"]
    q = fig("data-payments", "payments", ["Digital payments", "डिजिटल भुक्तानी"], "qr payment, qr payments, qr transactions, qr, digital payment, digital payments, क्यूआर, क्यूआर भुक्तानी, डिजिटल भुक्तानी, wallet users, mobile banking users, mobile banking, wallet, वालेट, मोबाइल बैंकिङ, connectips",
        [f"{en_n(qa[-1]['v'])} QR payments were made in Asar 2083, up from {en_n(qa[-2]['v'])} a year before.", f"२०८३ असारमा {ne_n(qa[-1]['v'])} क्यूआर भुक्तानी भए, अघिल्लो वर्षको असारमा {ne_n(qa[-2]['v'])} थिए।"], None, o="nrb")
    q["A"]["count"]["tb"] = [None, [[["Mobile banking accounts", "मोबाइल बैंकिङ खाता"], [[en_n(ptl[0]["v"]), ne_n(ptl[0]["v"])]]], [["Wallet accounts", "वालेट खाता"], [[en_n(ptl[1]["v"]), ne_n(ptl[1]["v"])]]]]]
    ci = X["nchl"]["charts"][0]["rows"]
    fig("data-connectips", "nchl", ["connectIPS", "कनेक्ट आईपीएस"], "connectips, connect ips, कनेक्ट आईपीएस, nchl, एनसीएचएल, nepalpay, नेपालपे, clearing house, क्लियरिङ हाउस",
        [f"connectIPS carried {en_n(ci[-1]['v'])} transactions in 2082/83, the company's own count.", f"२०८२/८३ मा कनेक्ट आईपीएसबाट {ne_n(ci[-1]['v'])} कारोबार भए, कम्पनीकै गणनाअनुसार।"], [row(x) for x in ci[-4:-1][::-1]], rel=["data-payments"])
    dm = X["shares"]["charts"][0]["rows"]
    fig("data-shares", "shares", ["Share accounts", "सेयर खाता"], "demat, demat account, डिम्याट, डिम्याट खाता, meroshare, mero share, मेरो सेयर, cdsc, सिडिएससी, share account",
        [f"CDSC's site showed {en_n(dm[0]['v'])} demat accounts on 29 December 2026.", f"सन् २०२६ डिसेम्बर २९ मा सिडिएससीको साइटमा {ne_n(dm[0]['v'])} डिम्याट खाता देखिए।"], [row(x) for x in dm[1:]])
    t = topic("data", ["Public figures", "सार्वजनिक तथ्याङ्क"], "statistics, tathyanka, tathyank, तथ्याङ्क, तथ्यांक, dashboard, public data, data, figures")
    t["A"]["about"] = {"p": [f"The site has {len(X)} sets of public figures, each with its source and date. Which one?", f"यस साइटमा स्रोत र मितिसहित {ne_n(len(X))} विषयका सार्वजनिक तथ्याङ्क छन्। कुन हेर्ने?"], "go": ["data", "", ["Open the Data page", "तथ्याङ्क पृष्ठ खोल्नुहोस्"]]}
    t["rel"] = ["data-internet:count", "national-id:count", "voter:count", "passport:count"]

    # ------------------------------------------------------------ budget
    it = [x for y in budget["years"] for x in y["items"] if x["kind"] == "amount"]
    y = budget["years"][0]
    t = topic("budget", ["Tech budget 2083/84", "प्रविधि बजेट २०८३/८४"], "budget, tech budget, बजेट, प्रविधि बजेट, budget 2083, digital budget")
    t["A"]["about"] = t["A"]["count"] = t["A"]["fee"] = {"p": [f"The 2083/84 budget speech gives {it[0]['amount_text']['en']} to the information and communication sector.", f"२०८३/८४ को बजेट वक्तव्यमा सूचना तथा सञ्चार क्षेत्रलाई {it[0]['amount_text']['ne']} छ।"],
                         "tb": [None, [[T(x["label"]), [T(x["amount_text"])]] for x in it[1:]]], "src": [["Budget Speech 2083/84", "बजेट वक्तव्य २०८३/८४", y["doc"]["url"]]], "on": y["doc"]["read_on"], "go": ["page", "budget", ["All budget lines", "सबै बजेट बुँदा"]]}

    # ------------------------------------------------------------ places: the district office, the municipality, postal codes
    t = topic("citizenship", ["Citizenship certificate", "नागरिकता प्रमाणपत्र"], "citizenship, nagarikta, nagarikata, nagrikta, नागरिकता, citizenship certificate, नागरिकता प्रमाणपत्र", slot="dao")
    Q = ["Which district are you in?", "तपाईं कुन जिल्लामा हुनुहुन्छ?"]
    t["A"]["about"] = t["A"]["how"] = t["A"]["where"] = {"p": ["The District Administration Office of your district gives it.", "यो तपाईंको जिल्लाको जिल्ला प्रशासन कार्यालयले दिन्छ।"], "q": Q}
    nn = ("The site does not have {} for a citizenship certificate yet. Your District Administration Office can tell you.", "नागरिकताका लागि {} यस साइटमा अझै छैन। जिल्ला प्रशासन कार्यालयले बताउँछ।")
    for z, e, n in (("docs", "the papers", "चाहिने कागजात"), ("fee", "the fee", "शुल्क"), ("time", "the time it takes", "लाग्ने समय"), ("lost", "what to do about a lost certificate", "हराएको प्रमाणपत्रको प्रक्रिया")):
        t["A"][z] = {"p": [nn[0].format(e), nn[1].format(n)], "q": Q, "pt": 1}
    t["A"]["lost"]["p"][0] = "The site does not have the steps for a lost citizenship certificate yet. Your District Administration Office can tell you."
    t = topic("dao", ["District Administration Office", "जिल्ला प्रशासन कार्यालय"], "cdo, cdo office, chief district officer, district administration, district administration office, jilla prashasan, jilla prasasan karyalaya, जिल्ला प्रशासन, जिल्ला प्रशासन कार्यालय, प्रमुख जिल्ला अधिकारी, सिडिओ, dao", slot="dao")
    t["A"]["about"] = {"p": ["Which district?", "कुन जिल्लाको?"]}
    t = topic("local", ["Municipality and ward services", "पालिका र वडाका सेवा"], "ward, wada, वडा, ward office, वडा कार्यालय, sifaris, सिफारिस, recommendation, municipality, nagarpalika, नगरपालिका, gaupalika, गाउँपालिका, palika, पालिका, local tax, land tax, malpot tax, mayor, मेयर, sampati kar, सम्पत्ति कर, घर नक्सा, house map, ghar naksa, business registration, व्यवसाय दर्ता", slot="local")
    t["A"]["about"] = {"p": ["Your municipality or rural municipality handles this, through its ward office. Which one do you live in?", "यो तपाईंको नगरपालिका वा गाउँपालिकाले वडा कार्यालयमार्फत हेर्छ। तपाईं कुन पालिकामा बस्नुहुन्छ?"]}
    t = topic("postal-code", ["Postal code", "हुलाक कोड"], "postal code, postal codes, post code, postcode, zip code, zip, हुलाक कोड, पोस्टल कोड, hulak code, pin code, जिप कोड", slot="postal")
    t["A"]["about"] = t["A"]["count"] = {"p": ["Which district, town or local level?", "कुन जिल्ला, सहर वा स्थानीय तहको?"]}

    # ------------------------------------------------------------ this site
    t = topic("site", ["This site", "यो साइट"], "this website, this site, website, govtech nepal, govtechnepal, गभटेक नेपाल, यो साइट, यो वेबसाइट, who made this, kasle banayeko, कसले बनाएको, official site, official government site, government site, government website, sarkari ho, सरकारी हो")
    t["A"]["about"] = {"p": ["GovTech Nepal is an independent, open-source community project, not a government office. Niraj Bhusal is a contributor.", "गभटेक नेपाल स्वतन्त्र, खुला स्रोत सामुदायिक परियोजना हो, सरकारी कार्यालय होइन। निरज भुसाल यसका योगदानकर्ता हुनुहुन्छ।"], "go": ["page", "about", ["About us", "हाम्रो बारेमा"]]}
    t["A"]["count"] = {"p": [f"The directory lists {en_n(offices_n)} offices, all 753 local levels among them.", f"निर्देशिकामा {ne_n(offices_n)} कार्यालय छन्, सबै ७५३ स्थानीय तहसहित।"], "go": ["page", "websites", ["Open the list", "सूची खोल्नुहोस्"]]}
    t["A"]["source"] = {"p": ["Each office's own website or an official list. Every card names its source and the day it was read.", "प्रत्येक कार्यालयको आफ्नै वेबसाइट वा आधिकारिक सूची। हरेक कार्डमा स्रोत र पढिएको मिति हुन्छ।"], "go": ["page", "about", ["How entries are checked", "प्रविष्टि कसरी जाँचिन्छ"]]}
    t["A"]["contact"] = t["A"]["lost"] = {"p": ["Use the contact page to report a wrong detail or something missing.", "गलत वा छुटेको कुरा सम्पर्क पृष्ठबाट भन्नुहोस्।"], "go": ["page", "contact", ["Contact page", "सम्पर्क पृष्ठ"]]}
    t["nx"] = ["source", "count"]
    topic("offices-count", ["Offices in the directory", "निर्देशिकाका कार्यालय"], "government offices, offices listed, sarkari karyalaya, सरकारी कार्यालय, government websites, सरकारी वेबसाइट")["A"].update({"about": t["A"]["count"], "count": t["A"]["count"]})
    t = topic("levels", ["Provinces, districts and local levels", "प्रदेश, जिल्ला र स्थानीय तह"], "districts, district, jilla, जिल्ला, provinces, province, pradesh, प्रदेश, local levels, local level, sthaniya taha, स्थानीय तह, palikas")
    t["A"]["about"] = t["A"]["count"] = {"p": ["Nepal has 7 provinces, 77 districts and 753 local levels. Type a name to see its offices.", "नेपालमा ७ प्रदेश, ७७ जिल्ला र ७५३ स्थानीय तह छन्। कार्यालय हेर्न नाम लेख्नुहोस्।"], "go": ["page", "websites", ["Open the map", "नक्सा खोल्नुहोस्"], "map"]}
    t = topic("emergency", ["Emergency", "आपतकाल"], "ambulance, एम्बुलेन्स, emergency, आपतकाल, fire brigade, damkal, दमकल", o="police")
    t["A"]["about"] = {"p": ["For the police, call 100. In Kathmandu, the city's site also lists 102 for an ambulance and 101 for the fire brigade.", "प्रहरीका लागि १०० मा फोन गर्नुहोस्। काठमाडौं महानगरको साइटमा एम्बुलेन्स १०२ र दमकल १०१ पनि छन्।"], "tel": ["100", "100"], "src": [["Nepal Police", "नेपाल प्रहरी", "https://www.nepalpolice.gov.np/"], ["Kathmandu Metropolitan City", "काठमाडौं महानगरपालिका", "https://kathmandu.gov.np/np/contact"]], "on": "2026-12-28"}
    for z in ("contact", "how", "where"):
        t["A"][z] = t["A"]["about"]

    # ------------------------------------------------------------ the other needs: which office it is, and nothing more than that
    extra = {"police": {"k": ", police number, police phone, cyber crime, cyber, साइबर अपराध, chori, चोरी"},
             "electricity": {"k": ", power cut, batti gayo, bijuli gayo, बिजुली गयो, no light"},
             "bank": {"k": ", loan, bank loan, ऋण"},
             "local": {}}
    skip = {"data-telecom", "data-voters", "data-payments", "data", "local"} | set(out)
    for n in needs:
        if "u" in n["to"] and n["id"] not in out:  # an official page outside the directory: whose it is, and the way to it
            t = topic(n["id"], n["t"], n["k"])
            t["src"], t["on"] = srcs((*n["to"]["site"], n["src"])), "2026-12-29"
            t["A"]["about"] = t["A"]["how"] = {"p": [f"{n['to']['site'][0]} has the official page for this.", f"यसको आधिकारिक पृष्ठ {n['to']['site'][1]}को हो।"], "go": ["u", n["to"]["u"], ["Open the official page", "आधिकारिक पृष्ठ खोल्नुहोस्"]]}
            continue
        if n["id"] in skip or "o" not in n["to"]:
            continue
        e = extra.get(n["id"], {})
        t = topic(n["id"], n["t"], n["k"] + e.get("k", ""), o=n["to"]["o"], al=n.get("also", []))
        t["sp"] = e.get("sp", [])
        t["of"] = 1  # only the office is known
        if n["id"] == "police":
            t["A"]["contact"] = {"p": ["Call 100, the police control room.", "प्रहरी कन्ट्रोल १०० मा फोन गर्नुहोस्।"], "tel": ["100", "100"], "ct": 1}
    out["embassy"] = {"id": "embassy", "n": ["Nepali embassies abroad", "विदेशस्थित नेपाली दूतावास"], "k": next(n["k"] for n in needs if n["id"] == "embassy"), "A": {"about": {"p": ["The directory lists Nepal's embassies and consulates. Which country?", "निर्देशिकामा नेपालका दूतावास र महावाणिज्य दूतावास छन्। कुन देशको?"]}}, "no": {}, "sp": [], "nx": [], "slot": "embassy"}
    banks = F["dollar-card-banks"]
    en_b = banks["a"]["en"].split("2026: ")[1].split(". Other")[0].split(", ")
    ne_b = banks["a"]["ne"].split("पढियो: ")[1].split("। अरू")[0].replace(" र सिद्धार्थ", ", सिद्धार्थ").split(", ")
    assert len(en_b) == len(ne_b) == N_BANK == 17, (en_b, ne_b)
    out["dollar-card"]["A"]["banks"]["li"] = [[a, b] for a, b in zip(en_b, ne_b)]
    add_forms(out, topic, forms)
    for t in list(out.values()):  # "renew my licence" is about the service, whose answer holds the form too; the form alone answers when a form is asked for
        for o in (options.get(t.get("svc")) or {}).get("opts", []) if t.get("svc") else []:
            if o.get("form"):
                out["f-" + o["form"]]["kd"] = [t["id"], "@" + o["id"]]
    rows = list(out.values())
    for t in rows:
        assert all(len(x) == 2 and x[0] and x[1] for x in [t["n"]]), t["id"]
        for a in t["nx"]:
            assert a in t["A"] or a == "contact", (t["id"], a)
        for r in t.get("rel", []):
            assert r.split(":")[0] in out, r
        for key in ("no", "sp", "nx"):
            if not t[key]:
                t.pop(key)
        if not t["A"]:
            t.pop("A")
    return rows


# the reader's words for each question about a topic, as the helper shows them on its buttons
ASPECTS = {
    "fee": ["What does it cost?", "शुल्क कति लाग्छ?"], "docs": ["What papers do I need?", "के के कागजात चाहिन्छ?"], "how": ["How do I apply?", "कसरी आवेदन दिने?"],
    "renew": ["How do I renew?", "नवीकरण कसरी गर्ने?"], "status": ["How do I check the status?", "स्थिति कसरी हेर्ने?"], "lost": ["What if it is lost?", "हराएमा के गर्ने?"],
    "time": ["How long does it take?", "कति दिन लाग्छ?"], "count": ["How many so far?", "हालसम्म कति?"], "contact": ["Phone and website", "फोन र वेबसाइट"],
    "child": ["For a child?", "बालबालिकाको कति?"], "limit": ["What is the limit?", "सीमा कति हो?"], "banks": ["Which banks?", "कुन कुन बैंक?"],
    "password": ["What is the PDF password?", "PDF को पासवर्ड के हो?"], "download": ["Download my eNID", "eNID डाउनलोड"], "check": ["Is my name on the list?", "मेरो नाम छ?"],
    "offline": ["Can I pay at a bank?", "बैंकमा तिर्न मिल्छ?"], "source": ["Where is the information from?", "जानकारी कहाँबाट आउँछ?"], "hours": ["Office hours", "कार्यालय समय"], "about": ["Tell me about it", "यसबारे"],
}
# the same questions as a thing the site may not have
NOUN = {"fee": ["the fee", "शुल्क"], "docs": ["the papers you need", "चाहिने कागजात"], "how": ["the steps", "आवेदनका चरण"], "renew": ["the renewal steps", "नवीकरणका चरण"], "status": ["how to check the status", "स्थिति हेर्ने तरिका"],
        "lost": ["what to do when it is lost", "हराएमा के गर्ने भन्ने कुरा"], "time": ["the time it takes", "लाग्ने समय"], "count": ["a figure for this", "यसको तथ्याङ्क"], "child": ["the rule for a child", "बालबालिकाको नियम"],
        "limit": ["the limit", "सीमा"], "password": ["the password rule", "पासवर्डको नियम"], "hours": ["the office hours", "कार्यालय समय"], "": ["that", "त्यो जानकारी"]}
# a single word that fits several things: the helper asks back, and each answer is one tap
AMBIG = [
    {"k": "renew renewal nabikaran नवीकरण", "q": ["Renew what?", "के नवीकरण गर्ने?"], "o": ["passport:renew", "driving-licence:renew", "vehicle:contact"]},
    {"k": "card कार्ड id", "q": ["Which card?", "कुन कार्ड?"], "o": ["national-id", "driving-licence", "voter", "dollar-card", "pan"]},
    {"k": "bill बिल", "q": ["Which bill?", "कुन बिल?"], "o": ["electricity", "water"]},
    {"k": "certificate pramanpatra प्रमाणपत्र", "q": ["Which certificate?", "कुन प्रमाणपत्र?"], "o": ["citizenship", "police-report", "civil-registration", "noc"]},
    {"k": "complaint complain gunaso ujuri गुनासो उजुरी", "q": ["What is it about?", "केको बारेमा?"], "o": ["gunaso", "corruption", "telecom", "consumer", "police"]},
    {"k": "apply application आवेदन darta दर्ता register registration", "q": ["What would you like to apply for?", "केका लागि आवेदन दिने?"], "o": ["passport:how", "driving-licence:how", "voter:how", "pan:how", "loksewa:how"]},
    {"k": "fee fees cost shulka शुल्क price kati कति paisa पैसा", "q": ["The fee for what?", "केको शुल्क?"], "o": ["passport:fee", "esim:fee", "traffic-fine"]},
    {"k": "status स्थिति sthiti", "q": ["The status of what?", "केको स्थिति?"], "o": ["passport:status", "national-id:status", "gunaso:status", "driving-licence:status", "voter:check", "traffic-fine:status"]},
    {"k": "lost harayo हरायो हराएको stolen chori", "q": ["What did you lose?", "के हरायो?"], "o": ["passport:lost", "imei:lost", "driving-licence:lost", "national-id:lost"]},
]
# what the helper opens with
START = [["passport:fee", ["What does a passport cost?", "राहदानीको शुल्क कति हो?"]], ["electricity:contact", ["Where do I pay the electricity bill?", "बिजुलीको बिल कहाँ तिर्ने?"]],
         ["citizenship:about", ["Where do I get my citizenship certificate?", "नागरिकता कहाँ बनाउने?"]], ["national-id:count", ["How many national ID cards are out?", "राष्ट्रिय परिचयपत्र कतिले पाए?"]],
         ["forms:about", ["Which forms can I fill in here?", "यहाँ कुन कुन फाराम भर्न मिल्छ?"]]]
# the helper's own words, both languages in one file so a question gets its answer in the language it was asked in
UI = {
    "price": ["Price", "शुल्क"], "takes": ["Time", "समय"], "card": ["Open the card", "कार्ड हेर्नुहोस्"], "site": ["Official website", "आधिकारिक वेबसाइट"], "off": ["Official page", "आधिकारिक पृष्ठ"], "steps": ["Show the {n} steps", "{n} चरण हेर्नुहोस्"], "all": ["All steps on one card", "सबै चरण एउटै कार्डमा"],
    "src": ["Source", "स्रोत"], "read": ["read {d}", "{d} मा पढिएको"], "call": ["Call {n}", "{n} मा फोन गर्नुहोस्"],
    "ofc": ["The office for this is {o}.", "यसको कार्यालय {o} हो।"],
    "ofc_no": ["The site has no steps or fees for this yet, only the office.", "यसका चरण र शुल्क यस साइटमा अझै छैनन्, कार्यालय मात्र छ।"],
    "no_a": ["The site does not have {x} yet.", "{x} यस साइटमा अझै छैन।"], "no_ask": ["Ask {o}.", "{o}मा सोध्नुहोस्।"], "pub": ["published {d}", "{d} मा प्रकाशित"],
    "pvall": ["{p} has {n} districts and {o} offices in the directory.", "{p}मा {n} जिल्ला र {o} कार्यालय छन्।"],
    "none": ["I could not find that on this site. It covers government offices, services, policies and public figures.", "यो कुरा यस साइटमा भेटिएन। यहाँ सरकारी कार्यालय, सेवा, नीति र सार्वजनिक तथ्याङ्क छन्।"],
    "near": ["I have no exact answer. Did you mean one of these?", "ठ्याक्कै जवाफ भेटिएन। यीमध्ये केही हो?"], "tell": ["Tell us what is missing", "के छुटेको छ भन्नुहोस्"],
    "phone": ["Phone", "फोन"], "tf": ["Toll free", "टोल फ्री"], "mail": ["Email", "इमेल"], "web": ["Website", "वेबसाइट"], "addr": ["Address", "ठेगाना"], "sp": ["Spokesperson", "प्रवक्ता"], "io": ["Information officer", "सूचना अधिकारी"], "gr": ["Grievance officer", "गुनासो अधिकारी"], "head": ["Head", "प्रमुख"],
    "nophone": ["No phone number in the directory yet.", "निर्देशिकामा फोन नम्बर अझै छैन।"], "noperson": ["The directory has no name for that yet.", "त्यसको नाम निर्देशिकामा अझै छैन।"], "nohours": ["Office hours are not in the directory.", "कार्यालय समय निर्देशिकामा छैन।"],
    "many": ["{n} offices fit. Which one?", "{n} कार्यालय मिल्छन्। कुन हो?"], "dist": ["{t} has {n} offices in the directory.", "{t}मा {n} कार्यालय छन्।"], "distgo": ["See them all", "सबै हेर्नुहोस्"],
    "pcode": ["{t}: {c}", "{t}: {c}"], "pcn": ["Postal codes for {t}", "{t}का हुलाक कोड"], "pcgo": ["All postal codes", "सबै हुलाक कोड"], "pcsrc": ["From the postal code list of 753 offices. Town names are worked out by us.", "७५३ कार्यालयको हुलाक कोड सूचीबाट। सहरका नाम हामीले मिलाएका हौँ।"],
    "docs_f": ["{n} entries on this site fit.", "यस साइटमा {n} प्रविष्टि मिल्छन्।"], "docs_1": ["This entry fits.", "यो प्रविष्टि मिल्छ।"],
    "pv": ["Which province?", "कुन प्रदेश?"], "pvgo": ["{p} portal", "{p} पोर्टल"], "pvn": ["{p} has {v} of them.", "त्यसमध्ये {p}मा {v} छन्।"],
    "hi": ["Namaste! What would you like to find?", "नमस्ते! के खोज्नुभएको?"], "ty": ["You are welcome.", "स्वागत छ।"], "bye": ["Goodbye. Come back any time.", "नमस्ते। फेरि आउनुहोला।"],
    "ai": ["No. I match your words with what is written on this site. I am not an AI model and not a government service.", "होइन। म तपाईंका शब्द यस साइटमा लेखिएको कुरासँग मिलाउँछु। म एआई मोडेल होइन, सरकारी सेवा पनि होइन।"],
    "joke": ["I only know what is on this site, and it has no jokes.", "म यस साइटमा भएको कुरा मात्र जान्दछु, यहाँ ठट्टा छैन।"],
    "help": ["Ask in English, Nepali or Roman Nepali: a service, an office, a place or a figure.", "नेपाली, अङ्ग्रेजी वा रोमन नेपालीमा सोध्नुहोस्: सेवा, कार्यालय, ठाउँ वा तथ्याङ्क।"],
    "rate": ["1 US dollar: buying NPR {b}, selling NPR {s}.", "१ अमेरिकी डलर: खरिद रु. {b}, बिक्री रु. {s}।"], "rated": ["Nepal Rastra Bank, {d}", "नेपाल राष्ट्र बैंक, {d}"], "buy": ["Buying", "खरिद"], "sell": ["Selling", "बिक्री"],
    "also": ["Also: {t}", "साथै: {t}"], "slot_no": ["I do not know that place. Type a district, such as Kaski.", "त्यो ठाउँ चिनिएन। जिल्लाको नाम लेख्नुहोस्, जस्तै कास्की।"],
}
