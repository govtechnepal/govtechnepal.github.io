#!/usr/bin/env python3
"""Writes data/entries.json, data/budget.json and data/impact.json.

Every entry below was read at the source named in `src` on the date in `read_on`.
Nothing here comes from memory. To add an entry, open its official page first.
"""
import json
from pathlib import Path

DATA = Path(__file__).resolve().parent.parent / "data"
D = "2026-12-28"
NTA_POL = "https://www.nta.gov.np/page/policy"
NTA_ACT = "https://www.nta.gov.np/page/acts"
NTA_BYL = "https://www.nta.gov.np/page/nta-bylaws"
U = "https://www.nta.gov.np/uploads/contents/"
GH = "GitHub"
SITE = "govtechnepal.com"
SITE_URL = "https://govtechnepal.com/"
SPEECH = "https://giwmscdnone.gov.np/media/pdf_upload/budget%20speech%202083_nz9wmgt.pdf"

E = []


def add(c, name, name_ne, tag, by, by_ne, summary, summary_ne, url, src, src_url, **kw):
    x = dict(c=c, name=name, name_ne=name_ne, tag=tag, by=by, by_ne=by_ne, summary=summary, summary_ne=summary_ne,
             url=url, src=src, src_url=src_url, read_on=D)
    x.update(kw)
    E.append(x)


# ---------------------------------------------------------------- tech organisations
def fact(k, v, v_ne="", href=""):
    return dict(k=k, v=v, v_ne=v_ne, href=href)


# contact facts below were read on each body's own site on the read date (NTA: /contactus, Nepal Telecom: /about-us/contact, SDOC: home and /contact)
add("organisations", "Nepal Telecommunications Authority (NTA)", "नेपाल दूरसञ्चार प्राधिकरण", "Regulator", "", "",
    "The telecommunications regulatory body of Nepal. Its site says it is an autonomous body set up in February 1998.",
    "नेपालको दूरसञ्चार नियामक निकाय। यसको साइटअनुसार सन् १९९८ फेब्रुअरीमा स्थापना भएको स्वायत्त निकाय।",
    "https://www.nta.gov.np/", "nta.gov.np", "https://www.nta.gov.np/page/about-us-page", logo="nta.png", keywords="NTA telecom regulator Jamal",
    facts=[fact("address", "Jamal, Kathmandu, Nepal", "जमल, काठमाडौं, नेपाल"), fact("post", "G.P.O. Box 9754", "जी.पी.ओ. बक्स ९७५४"),
           fact("phone", "+977-01-5355474", "", "tel:+97715355474"), fact("fax", "+977-1-5355250"),
           fact("email", "info@nta.gov.np", "", "mailto:info@nta.gov.np"),
           fact("complaint", "Complaint Handling System", "गुनासो व्यवस्थापन प्रणाली", "https://complain.nta.gov.np/")])
add("organisations", "Software Development and Operation Centre (SDOC)", "सफ्टवेयर विकास तथा सञ्चालन केन्द्र", "Centre",
    "Office of the Prime Minister and Council of Ministers", "प्रधानमन्त्री तथा मन्त्रिपरिषद्को कार्यालय",
    "The government's software centre under the Office of the Prime Minister and Council of Ministers. Its site says it connects government systems and builds local expertise so that public services are simpler and more dependable.",
    "प्रधानमन्त्री तथा मन्त्रिपरिषद्को कार्यालय अन्तर्गतको सरकारी सफ्टवेयर केन्द्र। यसको साइटअनुसार यसले सरकारी प्रणालीहरू जोड्छ र स्थानीय दक्षता निर्माण गर्छ, ताकि सार्वजनिक सेवा सरल र भरपर्दो होऊन्।",
    "https://sdoc.gov.np/", "sdoc.gov.np", "https://sdoc.gov.np/", logo="sdoc.png", featured=True, keywords="SDOC software centre OPMCM",
    facts=[fact("contact", "Inquiry form on its site, answered by email", "यसको साइटमा सोधपुछ फारम, जवाफ इमेलबाट", "https://sdoc.gov.np/contact"),
           fact("pages", "Notices and vacancies are on its site", "सूचना र रिक्त पद यसको साइटमा छन्", "https://sdoc.gov.np/notices"),
           fact("latest", "Latest notice seen: 22 December 2026", "पछिल्लो देखिएको सूचना: २२ डिसेम्बर २०२६")])
DIRECTORY = "https://govtechnepal.com/websites.html"
add("organisations", "Ministry of Science, Technology and Innovation (MOSTI)", "विज्ञान, प्रविधि तथा नवप्रवर्तन मन्त्रालय", "Ministry", "", "",
    "Listed in the Nepal Government Directory at mosti.gov.np. The ministry's own site did not open for our reader, so its role and contacts are not confirmed here yet. The Budget Speech 2083/84 sets aside NPR 4 billion for science, technology and innovation.",
    "नेपाल सरकारका कार्यालयको निर्देशिकामा mosti.gov.np ठेगानासहित सूचीकृत। मन्त्रालयको आफ्नै साइट हाम्रो पाठकमा खुलेन, त्यसैले भूमिका र सम्पर्क यहाँ अझै पुष्टि भएको छैन। बजेट वक्तव्य २०८३/८४ ले विज्ञान, प्रविधि र नवप्रवर्तनका लागि रु. ४ अर्ब छुट्याएको छ।",
    "https://mosti.gov.np/", "Nepal Government Directory", DIRECTORY, featured=True, status="unconfirmed", keywords="MOSTI MoSTI science technology",
    src_ne="नेपाल सरकारका कार्यालयको निर्देशिका")
add("organisations", "Ministry of Information and Communication", "सूचना तथा सञ्चार मन्त्रालय", "Ministry", "", "",
    "Listed in the Nepal Government Directory at moic.gov.np. Its own site did not open for our reader. The telecom regulator's site still links its line ministry as the Ministry of Communication and IT, so the current name is not confirmed here.",
    "नेपाल सरकारका कार्यालयको निर्देशिकामा moic.gov.np ठेगानासहित सूचीकृत। यसको आफ्नै साइट हाम्रो पाठकमा खुलेन। दूरसञ्चार प्राधिकरणको साइटले आफ्नो सम्बन्धित मन्त्रालयलाई अझै Ministry of Communication and IT भनी लिङ्क गरेको छ, त्यसैले हालको नाम यहाँ पुष्टि भएको छैन।",
    "https://moic.gov.np/", "Nepal Government Directory", DIRECTORY, status="unconfirmed", keywords="MoIC MoCIT communication",
    src_ne="नेपाल सरकारका कार्यालयको निर्देशिका")
add("organisations", "Public Procurement Monitoring Office (PPMO)", "सार्वजनिक खरिद अनुगमन कार्यालय", "Office", "", "",
    "Runs Nepal e-GP, the national electronic government procurement system. Its own site did not open for our reader today, so no contacts are shown yet.",
    "राष्ट्रिय विद्युतीय सरकारी खरिद प्रणाली (Nepal e-GP) सञ्चालन गर्छ। यसको आफ्नै साइट आज हाम्रो पाठकमा खुलेन, त्यसैले सम्पर्क अझै देखाइएको छैन।",
    "https://ppmo.gov.np/", "bolpatra.gov.np", "https://bolpatra.gov.np/", keywords="PPMO tender bolpatra",
    facts=[fact("system", "Nepal e-GP (bolpatra.gov.np)", "", "https://bolpatra.gov.np/")])
add("organisations", "Nepal Telecom", "नेपाल टेलिकम", "Operator", "", "",
    "Nepal Doorsanchar Company Limited, the telecom operator offering fixed line, mobile, internet and eSIM services.",
    "नेपाल दूरसञ्चार कम्पनी लिमिटेड, फिक्स्ड लाइन, मोबाइल, इन्टरनेट र eSIM सेवा दिने दूरसञ्चार सेवा प्रदायक।",
    "https://www.ntc.net.np/", "ntc.net.np", "https://www.ntc.net.np/", logo="ntc.png", keywords="NTC Nepal Doorsanchar",
    facts=[fact("address", "Central Office, Bhadrakali Plaza, Kathmandu", "केन्द्रीय कार्यालय, भद्रकाली प्लाजा, काठमाडौं"),
           fact("care", "1498 for mobile, 198 for landline and internet, from a Nepal Telecom number", "मोबाइलका लागि १४९८, ल्यान्डलाइन र इन्टरनेटका लागि १९८, नेपाल टेलिकमको नम्बरबाट"),
           fact("care2", "015901498 (mobile) or 015190198 (landline and internet)", "०१५९०१४९८ (मोबाइल) वा ०१५१९०१९८ (ल्यान्डलाइन र इन्टरनेट)"),
           fact("officer", "Neeraj Neupane, 01-4210205", "", "tel:+97714210205"),
           fact("email", "gunaso.nt@ntc.net.np", "", "mailto:gunaso.nt@ntc.net.np"),
           fact("spokes", "Dr. Kamal Lamichhane, 01-4210204", "", "tel:+97714210204")])

# ---------------------------------------------------------------- initiatives and projects
add("initiatives", "Nagarik App", "नागरिक एप", "Citizen service", "", "",
    "One app for government e-services. It works as a service delivery gateway that calls data from the connected agencies' own systems.",
    "सरकारी विद्युतीय सेवाका लागि एउटै एप। जोडिएका निकायका प्रणालीबाट डाटा लिएर सेवा दिने प्रवेशद्वारका रूपमा काम गर्छ।",
    "https://nagarikapp.gov.np/", "nagarikapp.gov.np", "https://nagarikapp.gov.np/privacy-policy", featured=True)
add("initiatives", "Hello Sarkar", "हेलो सरकार", "Citizen service", "Office of the Prime Minister and Council of Ministers", "प्रधानमन्त्री तथा मन्त्रिपरिषद्को कार्यालय",
    "The government's complaint portal. Send and track complaints and suggestions about public bodies on the web, by phone 1111, SMS, WhatsApp, Viber or social media.",
    "सरकारको गुनासो पोर्टल। सार्वजनिक निकायबारे गुनासो र सुझाव वेब, फोन ११११, एसएमएस, WhatsApp, Viber वा सामाजिक सञ्जालबाट पठाउन र ट्र्याक गर्न मिल्छ।",
    "https://gunaso.opmcm.gov.np/en", "gunaso.opmcm.gov.np", "https://gunaso.opmcm.gov.np/en", keywords="gunaso grievance complaint गुनासो")
add("initiatives", "ePassport online application", "ई-राहदानी अनलाइन आवेदन", "Citizen service", "Department of Passports", "राहदानी विभाग",
    "Apply for an ePassport online, pay online and check passport status by reference number or bar code.",
    "ई-राहदानीका लागि अनलाइन आवेदन, अनलाइन भुक्तानी र रेफरेन्स नम्बर वा बारकोडबाट राहदानीको स्थिति जाँच।",
    "https://nepalpassport.gov.np/", "nepalpassport.gov.np", "https://nepalpassport.gov.np/", keywords="passport")
add("initiatives", "Nepaliport online visa system", "नेपालीपोर्ट प्रणाली", "Citizen service", "Department of Immigration, Ministry of Home Affairs", "अध्यागमन विभाग, गृह मन्त्रालय",
    "Electronic immigration services: visa extension, conversion and transfer, ETA visa, on-arrival visa and online payment.",
    "अध्यागमनका विद्युतीय सेवा: भिसा एक्स्टेन्सन, कन्भर्सन र ट्रान्सफर, ई.टि.ए भिसा, आगमन भिसा र अनलाइन भुक्तानी।",
    "https://immigration.gov.np/", "immigration.gov.np", "https://immigration.gov.np/", keywords="visa immigration भिसा")
add("initiatives", "Public Service Commission online application", "लोक सेवा आयोग अनलाइन दरखास्त", "Citizen service", "Public Service Commission", "लोक सेवा आयोग",
    "Online application system for Public Service Commission examinations, linked from the commission's site.",
    "लोक सेवा आयोगका परीक्षाका लागि अनलाइन दरखास्त प्रणाली, आयोगको साइटबाट लिङ्क गरिएको।",
    "https://psc.gov.np/", "psc.gov.np", "https://psc.gov.np/", keywords="Lok Sewa PSC लोकसेवा")
add("initiatives", "Voter roll pre-registration and election results", "मतदाता नामावली प्रि-रजिष्ट्रेशन र निर्वाचन परिणाम", "Citizen service", "Election Commission Nepal", "निर्वाचन आयोग नेपाल",
    "Online pre-registration and update of the voter roll, the voter roll page and the election results site.",
    "मतदाता नामावलीको अनलाइन प्रि-रजिष्ट्रेशन र अध्यावधिक, मतदाता नामावली पृष्ठ र निर्वाचन परिणाम साइट।",
    "https://election.gov.np/np/", "election.gov.np", "https://election.gov.np/np/", keywords="election voter निर्वाचन")
add("initiatives", "Sosys Online", "", "Citizen service", "Social Security Fund", "सामाजिक सुरक्षा कोष",
    "The Social Security Fund's online system, with separate log-ins for employers and contributors, self-service pages and mobile apps.",
    "सामाजिक सुरक्षा कोषको अनलाइन प्रणाली। रोजगारदाता र योगदानकर्ताका लागि छुट्टाछुट्टै लग-इन, स्वयं सेवा पृष्ठ र मोबाइल एप छन्।",
    "https://ssf.gov.np/", "ssf.gov.np", "https://ssf.gov.np/", keywords="SSF social security")
add("initiatives", "Nepal National Single Window (NNSW)", "", "Business service", "Department of Customs, Ministry of Finance", "भन्सार विभाग, अर्थ मन्त्रालय",
    "One online interface for customs and trade: trade transactions, licences, permits and certificates, and EXIM code applications.",
    "भन्सार र व्यापारका लागि एउटै अनलाइन प्रणाली: व्यापार कारोबार, इजाजत, अनुमति र प्रमाणपत्र तथा EXIM कोड आवेदन।",
    "https://nnsw.gov.np/trade/?lang=en", "nnsw.gov.np", "https://nnsw.gov.np/trade/adminFaq/list", keywords="customs trade भन्सार")
add("initiatives", "Nepal e-GP", "", "Business service", "Public Procurement Monitoring Office", "",
    "National Electronic Government Procurement System. Search published projects, read bidding documents and check deadlines.",
    "राष्ट्रिय विद्युतीय सरकारी खरिद प्रणाली। प्रकाशित परियोजना खोज्न, बोलपत्र कागजात पढ्न र म्याद हेर्न मिल्छ।",
    "https://bolpatra.gov.np/", "bolpatra.gov.np", "https://bolpatra.gov.np/", keywords="bolpatra procurement tender बोलपत्र")
add("initiatives", "BIPAD Portal and NDRRMA portals", "", "Platform", "National Disaster Risk Reduction and Management Authority", "राष्ट्रिय विपद् जोखिम न्यूनीकरण तथा व्यवस्थापन प्राधिकरण",
    "The disaster authority's site names 13 portals, among them the BIPAD Portal, DRR Portal and Volunteer Management System, with national alerts and a daily bulletin.",
    "प्राधिकरणको साइटमा BIPAD Portal, DRR Portal र Volunteer Management System सहित १३ पोर्टलको नाम छ, साथै राष्ट्रिय सतर्कता र दैनिक बुलेटिन।",
    "https://ndrrma.gov.np/en/", "ndrrma.gov.np", "https://ndrrma.gov.np/en/", keywords="disaster विपद्")
add("initiatives", "Nepal Government Updates Portal", "नेपाल सरकार पोर्टल", "Platform", "Government of Nepal", "नेपाल सरकार",
    "The national portal. Its home page is a live feed of government updates, with tabs for tenders and Lok Sewa notices and a filter by ministry.",
    "राष्ट्रिय पोर्टल। गृहपृष्ठमा सरकारका प्रत्यक्ष अपडेट छन्, बोलपत्र र लोकसेवा सूचनाका ट्याब र मन्त्रालयअनुसार फिल्टरसहित।",
    "https://nepal.gov.np/", "nepal.gov.np", "https://nepal.gov.np/", keywords="national portal")

# ---------------------------------------------------------------- policies and laws
CDN = "giwmscdnone.gov.np, the government file server"
add("policies", "National Artificial Intelligence (A.I.) Policy, 2025", "", "Policy", "", "",
    "English text of the national AI policy. Its later sections give the Ministry of Communication and Information Technology the lead role in carrying it out.",
    "राष्ट्रिय एआई नीतिको अङ्ग्रेजी पाठ। कार्यान्वयनको नेतृत्व सञ्चार तथा सूचना प्रविधि मन्त्रालयलाई दिइएको छ।",
    "https://giwmscdnone.gov.np/media/pdf_upload/National%20AI%20Policy-Final_uxc94vg.pdf", CDN,
    "https://giwmscdnone.gov.np/media/pdf_upload/National%20AI%20Policy-Final_uxc94vg.pdf", featured=True, keywords="AI policy 2082 एआई")
add("policies", "Digital Nepal Framework (2019)", "", "Framework", "Ministry of Communication and Information Technology", "",
    "\"Unlocking Nepal's Growth Potential\": the 2019 framework for Nepal's digital programme.",
    "नेपालको डिजिटल कार्यक्रमका लागि सन् २०१९ को कार्यढाँचा।",
    "https://giwmscdnone.gov.np/media/pdf_upload/digital_nepal_framework_english_matgc8r.pdf", CDN,
    "https://giwmscdnone.gov.np/media/pdf_upload/digital_nepal_framework_english_matgc8r.pdf", keywords="DNF 2076")
for nm, ne, yr, f, kw in [
    ("National Cyber Security Policy, 2023", "", "2023", "NationalCyberSecurityPolicy2080.pdf", "2080 साइबर सुरक्षा"),
    ("Information and Communication Technology Policy", "सूचना तथा सञ्चार प्रविधि नीति, २०७२", "2015", "ICT-Policy-2072.pdf", "ICT 2072"),
    ("Broadband Policy", "ब्रोडब्याण्ड नीति, २०७१", "2015", "Broadband-Policy-2071.pdf", "2071"),
    ("Satellite Policy, 2077", "", "2020", "Satellite-Policy-2077.pdf", ""),
    ("Radio Frequency Policy of Telecommunication Services, 2080", "", "2023", "Radio-Frequency-Policy-2080-First-Amendment-Translated.pdf", "spectrum"),
    ("Telecommunication Policy, 2060", "", "2003", "Dursanchar-Niti-2060.pdf", "दूरसञ्चार नीति"),
    ("Long Term Policy of Information and Communication Sector, 2002 A.D.", "", "2002", "Long-Term-Policy-of-Information-and-Communication-Sector-2059-_2003_.pdf", ""),
]:
    add("policies", nm, ne, "Policy", "", "", f"In force since {yr}, as listed by the telecom regulator.", f"सन् {yr} देखि लागू, दूरसञ्चार प्राधिकरणको सूचीअनुसार।",
        U + f, "nta.gov.np", NTA_POL, keywords=kw)
add("policies", "Telecommunications Act, 2053 (1997)", "", "Act", "", "",
    "The act under which the telecom regulator was set up. English text, kept up to date by the regulator.",
    "दूरसञ्चार प्राधिकरण स्थापना भएको ऐन। अङ्ग्रेजी पाठ, प्राधिकरणले अद्यावधिक राखेको।",
    "https://nta.gov.np/uploads/contents/Telecom%20Act%20Upto%20date%20Eng.pdf", "nta.gov.np", NTA_ACT, keywords="telecom दूरसञ्चार ऐन")
add("policies", "Payment and Settlement Act, 2075", "भुक्तानी तथा फर्स्यौट ऐन, २०७५", "Act", "", "",
    "Listed on Nepal Rastra Bank's acts page for its Payment Systems Department. The English title is our translation.",
    "नेपाल राष्ट्र बैंकको भुक्तानी प्रणाली विभागको ऐन पृष्ठमा सूचीकृत।",
    "https://www.nrb.org.np/category/acts/?department=psd", "nrb.org.np (saved copy)", "https://www.nrb.org.np/category/acts/?department=psd", keywords="NRB payment digital payment")
for nm, yr, f, kw in [
    ("Mobile Device Management System Bylaw 2075 (2018)", "2018", "MDMS_Bylaw_2075.pdf", "MDMS"),
    ("Cyber Security Bylaw 2077 (2020)", "2020", "Cyber-Security-Bylaw-2077-2020.pdf", "साइबर सुरक्षा"),
    ("ISP Service related Bylaw, 2077", "2020", "ISP-Bylaws-2077-Final-Version-with-annexes.pdf", "internet"),
    ("Infrastructure Sharing Bylaw 2078", "2021", "Infrastructure-Sharing-Bylaw-2078.pdf", ""),
    ("QoS related Bylaws 2079", "2023", "QoS-Bylaw-2079.pdf", "quality of service"),
    ("WiFi Security Bylaw 2075", "2018", "WiFi-Security-Bylaw-2075.pdf", ""),
]:
    add("policies", nm, "", "Bylaw", "Nepal Telecommunications Authority", "नेपाल दूरसञ्चार प्राधिकरण", f"In force since {yr}, as listed by the telecom regulator.",
        f"सन् {yr} देखि लागू, दूरसञ्चार प्राधिकरणको सूचीअनुसार।", U + f, "nta.gov.np", NTA_BYL, keywords=kw)

# ---------------------------------------------------------------- highlighted by the government
add("highlighted", "Nepal Infrastructure Summit 2026: plenary on digital infrastructure and AI", "", "Event",
    "Organised by the Ministry of Infrastructure Development with CNI and FCAN", "",
    "Held on 9 and 10 December 2026 in Kathmandu, with a plenary titled \"Digital Infrastructure, AI and Economic Transformation\". The summit's project bank now shows only a closing note, so no single project is listed here yet.",
    "सन् २०२६ डिसेम्बर ९ र १० मा काठमाडौंमा सम्पन्न। \"Digital Infrastructure, AI and Economic Transformation\" शीर्षकको प्लेनरी सत्र थियो। सम्मेलनको परियोजना बैंकमा अहिले समापन सन्देश मात्र छ, त्यसैले कुनै एक परियोजना यहाँ अझै राखिएको छैन।",
    "https://nepalinfrastructuresummit.com.np/event/nepal-infrastructure-summit-2026", "nepalinfrastructuresummit.com.np",
    "https://nepalinfrastructuresummit.com.np/event/nepal-infrastructure-summit-2026", keywords="data centre data center AI")

add("highlighted", "Sovereign AI compute centre, Syuchatar, Kathmandu", "सार्वभौम एआई कम्प्युट केन्द्र, स्यूचाटार, काठमाडौँ", "Budget Speech",
    "Announced in the Budget Speech of fiscal year 2083/84", "आर्थिक वर्ष २०८३/८४ को बजेट वक्तव्यमा घोषणा",
    "The speech says the country's first 'sovereign AI compute centre' will be set up at Syuchatar, Kathmandu, and that thousands of AI processing units will be bought to give AI entrepreneurs and start-ups compute capacity on concessional terms. No amount is stated in that paragraph.",
    "वक्तव्यअनुसार काठमाडौँको स्यूचाटारमा देशकै पहिलो 'सार्वभौम एआई कम्प्युट केन्द्र' स्थापना गरिनेछ र हजारौँ एआई प्रोसेसिङ युनिट खरिद गरी एआई उद्यमी र स्टार्टअपलाई सहुलियतपूर्ण कम्प्युट क्षमता उपलब्ध गराइनेछ। सो बुँदामा रकम उल्लेख छैन।",
    SPEECH, "Budget Speech 2083/84, paragraph 18, pages 7 to 8", SPEECH, featured=True, keywords="data centre data center AI एआई डाटा सेन्टर",
    src_ne="बजेट वक्तव्य २०८३/८४, बुँदा १८, पृष्ठ ७ र ८")

# ---------------------------------------------------------------- open source for Nepal
G = "GovTech Nepal"
add("open-source", "Rasuwa Flood Bulletin", "", G, "Live", "सञ्चालनमा",
    "A bilingual public bulletin on the Rasuwa and Bhotekoshi flood: road status, alerts, relief and official notices.",
    "रसुवा र भोटेकोशी बाढीबारे दुई भाषाको सार्वजनिक बुलेटिन: सडकको अवस्था, सतर्कता, राहत र आधिकारिक सूचना।",
    "https://nirajbhusal.github.io/rasuwa-flood-bulletin/index.html?lang=en", SITE, SITE_URL, featured=True, meta="25 stars · 12 forks on GitHub", contrib="Niraj Bhusal", contrib_url="https://github.com/nirajbhusal")
add("open-source", "Gati", "गति", G, "Live", "सञ्चालनमा",
    "Verified public alerts for Nepal. It relays official notices and never issues warnings of its own.",
    "नेपालका लागि प्रमाणित सार्वजनिक सूचना। आधिकारिक सूचना मात्र पुर्‍याउँछ, आफैँ चेतावनी जारी गर्दैन।",
    "https://nirajbhusal.github.io/gati-alerts/", GH, "https://github.com/nirajbhusal/gati-alerts", featured=True, meta="MIT · 8 stars · 1 fork", contrib="Niraj Bhusal", contrib_url="https://github.com/nirajbhusal")
add("open-source", "Bijak", "बीजक", G, "Early build", "सुरुआती चरण",
    "Free, open source e-billing software for Nepali businesses, built to meet the Inland Revenue Department's e-billing procedure. Early build under a working name: its README says it has not been run against the IRD test server and is not listed by IRD.",
    "नेपाली व्यवसायका लागि निःशुल्क, ओपन सोर्स विद्युतीय बिलिङ सफ्टवेयर, आन्तरिक राजस्व विभागको विद्युतीय बीजक कार्यविधिअनुसार बनाइएको। अस्थायी नामको सुरुआती संस्करण: यसको README अनुसार आन्तरिक राजस्व विभागको परीक्षण सर्भरमा चलाइएको छैन र विभागको सूचीमा छैन।",
    "https://github.com/nirajbhusal/bijak", GH, "https://github.com/nirajbhusal/bijak", featured=True, meta="AGPL-3.0 · 3 stars on GitHub", contrib="Niraj Bhusal", contrib_url="https://github.com/nirajbhusal",
    keywords="bijak e-billing invoice VAT IRD billing")
C = "Community"
add("open-source", "NepType", "", C, "anuphunt on GitHub", "GitHub मा anuphunt",
    "Free, open source Nepali typing tools: write Nepali with Roman letters, online in the browser or with keyboard apps for Mac, Windows (preview) and iPhone.",
    "निःशुल्क, ओपन सोर्स नेपाली टाइपिङ उपकरण: रोमन अक्षरले नेपाली लेख्नुहोस्, ब्राउजरमा अनलाइन वा Mac, Windows (पूर्वावलोकन) र iPhone का किबोर्ड एपबाट।",
    "https://neptype.com/", GH, "https://github.com/anuphunt/nep-type", featured=True, meta="MIT · 33 stars · 10 forks",
    keywords="neptype nepali typing unicode romanized keyboard")
for full, sm, sm_ne, meta, home in [
    ("yarsa/nepal-compliance", "Open source ERP for Nepal with HR, payroll and accounting compliance, built on ERPNext.",
     "नेपालका लागि ओपन सोर्स ERP: मानव संसाधन, तलब र लेखाको अनुपालनसहित, ERPNext मा आधारित।", "GPL-3.0 · 187 stars · 96 forks", "https://erpnepal.org"),
    ("amitgaru/nepali-datetime", "Python package for Bikram Sambat dates and Nepal Time.", "विक्रम संवत् मिति र नेपाली समयका लागि Python प्याकेज।", "Apache-2.0 · 70 stars · 38 forks", ""),
    ("askbuddie/bikram-sambat", "Library for working with dates in the Bikram Sambat calendar.", "विक्रम संवत् पात्रोका मितिसँग काम गर्ने लाइब्रेरी।", "MIT · 39 stars · 13 forks", ""),
    ("openknowledgenp/localboundaries", "Open, reusable boundary data for Nepal's provinces, districts and local levels.", "नेपालका प्रदेश, जिल्ला र स्थानीय तहको सबैले फेरि प्रयोग गर्न मिल्ने सिमाना डाटा।", "MIT · 16 stars · 6 forks", ""),
    ("Know-Nepal/government-websites", "A list of Nepal's government websites, kept by volunteers.", "स्वयंसेवकले राखेको नेपालका सरकारी वेबसाइटको सूची।", "MIT · 11 stars · 26 forks", ""),
    ("nightmaregaurav/addressdb-nepal", "Address data for provinces, districts, local governments and ward numbers.", "प्रदेश, जिल्ला, स्थानीय तह र वडा नम्बरको ठेगाना डाटा।", "MIT · 6 stars · 3 forks", ""),
]:
    add("open-source", full.split("/")[1], "", C, full.split("/")[0] + " on GitHub", "GitHub मा " + full.split("/")[0], sm, sm_ne,
        "https://github.com/" + full, GH, "https://github.com/" + full, meta=meta)

NOTES = {
    # the note for government websites is written by build.py from the directory data (strings.py, w_note)
    "organisations": ("4 read on official sites and 2 ministries that are listed but not yet confirmed, because their own sites did not open for our reader. A logo is shown only where it was seen on the body's own site. Still to confirm: the Department of National ID and Civil Registration and other IT bodies.",
                      "४ वटा आधिकारिक साइटमा पढिएका र २ मन्त्रालय सूचीकृत तर पुष्टि हुन बाँकी, किनकि तिनका आफ्नै साइट हाम्रो पाठकमा खुलेनन्। निकायको आफ्नै साइटमा देखिएको लोगो मात्र देखाइएको छ। पुष्टि हुन बाँकी: राष्ट्रिय परिचयपत्र तथा पञ्जिकरण विभाग र अन्य सूचना प्रविधि निकाय।"),
    "initiatives": ("11 read on their own official sites on 28 Dec 2026. Still to confirm at an official page: GIOMS, the national ID system, the taxpayer portal, driving licence and company registration services.",
                    "सन् २०२६ डिसेम्बर २८ मा ११ वटा आफ्नै आधिकारिक साइटमा पढिएका। आधिकारिक पृष्ठमा पुष्टि हुन बाँकी: GIOMS, राष्ट्रिय परिचयपत्र प्रणाली, करदाता पोर्टल, सवारी चालक अनुमतिपत्र र कम्पनी दर्ता सेवा।"),
    "policies": ("17 documents found on government sites on 28 Dec 2026. Not in yet because the Law Commission site did not open for our reader: the Electronic Transactions Act 2063, the Individual Privacy Act 2075 and the National ID and Civil Registration Act 2076.",
                 "सन् २०२६ डिसेम्बर २८ मा सरकारी साइटमा भेटिएका १७ दस्तावेज। कानून आयोगको साइट नखुलेकाले अझै नराखिएका: विद्युतीय कारोबार ऐन २०६३, वैयक्तिक गोपनीयतासम्बन्धी ऐन २०७५ र राष्ट्रिय परिचयपत्र तथा पञ्जीकरण ऐन २०७६।"),
    "highlighted": ("2 confirmed entries. A project appears here only when an official page or document names it. News reports about a data centre project at the Nepal Infrastructure Summit give differing figures, so that one waits for an official page.",
                    "२ वटा पुष्टि भएका प्रविष्टि। आधिकारिक पृष्ठ वा दस्तावेजमा नाम आएपछि मात्र परियोजना यहाँ राखिन्छ। नेपाल पूर्वाधार सम्मेलनको डाटा सेन्टर परियोजनाबारे समाचारमा फरक फरक अङ्क छन्, त्यसैले त्यसका लागि आधिकारिक पृष्ठ कुरिएको छ।"),
    "open-source": ("3 projects by GovTech Nepal and 7 from the wider community, read from govtechnepal.org and GitHub on 28 Dec 2026. Community projects are listed from GitHub's own data; we have not reviewed their code.",
                    "गभटेक नेपालका ३ परियोजना र समुदायका ७ वटा, सन् २०२६ डिसेम्बर २८ मा govtechnepal.org र GitHub बाट पढिएका। समुदायका परियोजना GitHub कै डाटाबाट राखिएका हुन्; तिनको कोड हामीले समीक्षा गरेका छैनौँ।"),
}

TRY = {"en": ["passport", "visa", "Nagarik App", "complaint", "tender", "election", "social security", "cyber security", "Kathmandu", "Pokhara", "budget", "telecom"],
       "ne": ["राहदानी", "भिसा", "नागरिक एप", "गुनासो", "बोलपत्र", "निर्वाचन", "सामाजिक सुरक्षा", "साइबर सुरक्षा", "काठमाडौं", "पोखरा", "बजेट", "दूरसञ्चार"]}
entries = {"notes": {k: {"en": v[0], "ne": v[1]} for k, v in NOTES.items()}, "try": TRY, "entries": E}

NE_DIG = str.maketrans("0123456789", "०१२३४५६७८९")


def ref(para, pages, item=""):
    """Where the line stands in the speech. pages are the printed page numbers."""
    pe = ("page %s" % pages[0]) if len(pages) == 1 else ("pages %s to %s" % (pages[0], pages[-1]))
    pn = ("पृष्ठ %s" % pages[0]) if len(pages) == 1 else ("पृष्ठ %s र %s" % (pages[0], pages[-1]))
    ie = (", item " + item) if item else ""
    inn = (" (" + item + ")") if item else ""
    return {"en": "Paragraph %s%s, %s" % (para, ie, pe), "ne": ("बुँदा %s%s, %s" % (para, inn, pn)).translate(NE_DIG)}


def line(kind, label, label_ne, detail, detail_ne, where, amount=None, amount_ne=None, npr=None, **kw):
    x = {"kind": kind, "label": {"en": label, "ne": label_ne}, "detail": {"en": detail, "ne": detail_ne}, "ref": where,
         "src": {"en": "Budget Speech 2083/84 (official PDF)", "ne": "बजेट वक्तव्य २०८३/८४ (आधिकारिक PDF)"}, "src_url": SPEECH, "read_on": D}
    if amount:
        x.update(amount_text={"en": amount, "ne": amount_ne}, amount_npr=npr)
    x.update(kw)
    return x


# Each line below was read on the official PDF of the speech on 28 Dec 2026. Amounts are as the speech states them.
ITEMS = [
    line("amount", "Information and communication sector", "सूचना तथा सञ्चार क्षेत्र",
         "Sector total as the speech states it. The same paragraph says a Telecommunications Authority Bill will go to Parliament and that telephone service and networks will be expanded in Karnali and Sudurpashchim. It also covers an integrated secure printing body and sets aside NPR 330 million for public welfare advertising in print and electronic media.",
         "वक्तव्यमा उल्लेख भएको क्षेत्रगत कुल रकम। सोही बुँदामा दूरसञ्चार प्राधिकरण विधेयक संसदमा पेश गर्ने र कर्णाली र सुदूरपश्चिम प्रदेशमा गुणस्तरीय टेलिफोन सेवा र नेटवर्क विस्तार गर्ने उल्लेख छ। एकीकृत सुरक्षित मुद्रण संस्थाको स्थापना र छापा तथा विद्युतीय सञ्चार माध्यमबाट हुने लोककल्याणकारी विज्ञापनका लागि रु. ३३ करोड पनि सोही बुँदामा छन्।",
         ref(45, [23]), "NPR 5.93 billion", "रु. ५ अर्ब ९३ करोड", 5_930_000_000, keywords="telecom telecommunications दूरसञ्चार"),
    line("amount", "Science, technology and innovation", "विज्ञान, प्रविधि र नवप्रवर्तन",
         "Stated under the heading on start-ups and innovation.", "'स्टार्ट अप तथा नवप्रवर्तन' शीर्षकअन्तर्गत उल्लेख।",
         ref(57, [35, 36]), "NPR 4 billion", "रु. ४ अर्ब", 4_000_000_000, keywords="startup start-up स्टार्टअप"),
    line("amount", "Nepal Enterprise Facility", "नेपाल इन्टरप्राइज फसिलिटी",
         "Stated in the same sentence as the line above. The speech presents it as a platform that links start-ups and small and medium enterprises to the national enterprise ecosystem.",
         "माथिकै वाक्यमा उल्लेख। वक्तव्यअनुसार स्टार्टअप र साना तथा मझौला उद्यमलाई राष्ट्रिय उद्यम प्रणालीसँग जोड्ने प्लेटफर्म।",
         ref(57, [35, 36]), "NPR 500 million", "रु. ५० करोड", 500_000_000, keywords="startup start-up स्टार्टअप"),
    line("announced", "Nepal Telecom shares and a 'tech hub'", "नेपाल टेलिकमको शेयर र 'टेकहब'",
         "The federal government keeps 66 percent of Nepal Telecom's shares. The rest is to be sold to the public by the end of Poush, and the proceeds used to make Nepal a 'tech hub'.",
         "नेपाल टेलिकममा सङ्घीय सरकारको ६६ प्रतिशत शेयर कायम राखी बाँकी शेयर पुस मसान्तभित्र जनस्तरमा बिक्री गर्ने र प्राप्त रकम नेपाललाई 'टेकहब' बनाउन उपयोग गर्ने।",
         ref(17, [7]), keywords="NTC telecom"),
    line("announced", "Government software, digital public infrastructure and Nagarik App", "सरकारी सफ्टवेयर, डिजिटल सार्वजनिक पूर्वाधार र नागरिक एप",
         "Software used in government bodies is to be bought through a single body, investment in digital public infrastructure is to increase, and dozens of government services are to be linked to the Nagarik App.",
         "सरकारी निकायमा प्रयोग हुने सूचना प्रविधि सफ्टवेयरको खरिद एकै निकायबाट गर्ने, डिजिटल सार्वजनिक पूर्वाधार विकासमा लगानी वृद्धि गर्ने र नागरिक एपमा दर्जनौँ सरकारी सेवा आबद्ध गर्ने।",
         ref(17, [7]), keywords="DPI procurement"),
    line("announced", "Sovereign AI compute centre at Syuchatar, Kathmandu", "स्यूचाटार, काठमाडौँमा सार्वभौम एआई कम्प्युट केन्द्र",
         "The country's first 'sovereign AI compute centre' is to be set up at Syuchatar, Kathmandu. Thousands of AI processing units are to be bought to give AI entrepreneurs and start-ups compute capacity on concessional terms. The paragraph also announces fellowships for at least fifteen Nepali AI researchers.",
         "काठमाडौँको स्यूचाटारमा देशकै पहिलो 'सार्वभौम एआई कम्प्युट केन्द्र' स्थापना गर्ने। हजारौँ एआई प्रोसेसिङ युनिट खरिद गरी एआई उद्यमी र स्टार्टअपलाई सहुलियतपूर्ण कम्प्युट क्षमता उपलब्ध गराउने। कम्तीमा पन्ध्र जना नेपाली एआई अनुसन्धानकर्तालाई फेलोसिप दिने पनि सोही बुँदामा छ।",
         ref(18, [7, 8]), keywords="data centre data center डाटा सेन्टर artificial intelligence"),
    line("announced", "Hello Sarkar and digital timecards", "हेलो सरकार र डिजिटल टाइमकार्ड",
         "Hello Sarkar is to be developed as a platform for dialogue between the government and citizens, and government offices are to use digital timecards.",
         "हेलो सरकारलाई सरकार र नागरिकबीचको संवादको प्लेटफर्मका रूपमा विकास गर्ने र सरकारी कार्यालयमा डिजिटल टाइमकार्ड लागू गर्ने।",
         ref(61, [38], "घ"), keywords="complaint गुनासो"),
    line("announced", "National ID as the base identity for public services", "सार्वजनिक सेवाको आधार परिचयका रूपमा राष्ट्रिय परिचयपत्र",
         "The National ID is to be the base identity for public service delivery, and the systems linked to it are to be strengthened: land revenue, transport, passport, vital registration and social security.",
         "राष्ट्रिय परिचयपत्रलाई सार्वजनिक सेवा प्रवाहको आधार परिचयका रूपमा लिने र त्यससँग जोडिएका प्रणाली सुदृढ गर्ने: मालपोत, यातायात, राहदानी, व्यक्तिगत घटना दर्ता र सामाजिक सुरक्षा।",
         ref(61, [39], "ङ"), keywords="NID"),
    line("announced", "Electronic court management system", "विद्युतीय अदालत व्यवस्थापन प्रणाली",
         "The electronic court management system is to be expanded.", "विद्युतीय अदालत व्यवस्थापन प्रणाली विस्तार गर्ने।",
         ref(62, [39], "क"), keywords="court judiciary"),
]
budget = {
    "note": {"en": "9 lines read on the official Budget Speech of fiscal year 2083/84 on 28 Dec 2026: 3 with an amount and 6 announced without one. The amounts are separate lines of the speech and are not added up into a technology total. Not in yet: the speech's paragraphs on tax, customs, health and education systems, and the detailed Red Book.",
             "ne": "आर्थिक वर्ष २०८३/८४ को आधिकारिक बजेट वक्तव्यमा सन् २०२६ डिसेम्बर २८ मा पढिएका ९ बुँदा: ३ वटामा रकम छ, ६ वटा रकमबिना घोषणा भएका। रकमहरू वक्तव्यका छुट्टाछुट्टै बुँदा हुन्, प्रविधिको कुल रकम भनी जोडिएका छैनन्। अझै नराखिएका: कर, भन्सार, स्वास्थ्य र शिक्षा प्रणालीसम्बन्धी बुँदा र विस्तृत रातो किताब।"},
    "years": [{
        "fy": "2083/84",
        "note": {"en": "Budget Speech presented on 15 Jestha 2083", "ne": "२०८३ जेठ १५ मा प्रस्तुत बजेट वक्तव्य"},
        "doc": {"title": {"en": "Budget Speech of Fiscal Year 2083/84, Ministry of Finance (PDF, 93 pages, Nepali)", "ne": "आर्थिक वर्ष २०८३/८४ को बजेट वक्तव्य, अर्थ मन्त्रालय (PDF, ९३ पृष्ठ)"},
                "url": SPEECH, "src": CDN, "read_on": D},
        "items": ITEMS,
    }],
}
DIRU = "https://nirajbhusal.github.io/GovTech/directory/"
SRC_DIR = {"en": "Nepal Government Directory, 28 Dec 2026", "ne": "नेपाल सरकारका कार्यालयको निर्देशिका, २०२६ डिसेम्बर २८"}
impact = {
    # build.py replaces these four numbers with the directory's own counts at build time
    "stats": [
        {"n": 219, "label": {"en": "government offices in the directory", "ne": "निर्देशिकामा सरकारी कार्यालय"}, "src": SRC_DIR, "src_url": "https://govtechnepal.com/websites.html"},
        {"n": 57, "label": {"en": "offices read live on their own site", "ne": "आफ्नै साइटमा पढिएका कार्यालय"}, "src": SRC_DIR, "src_url": "https://govtechnepal.com/websites.html"},
        {"n": 138, "label": {"en": "named focal persons", "ne": "नाम खुलेका सम्पर्क व्यक्ति"}, "src": SRC_DIR, "src_url": "https://govtechnepal.com/websites.html"},
        {"n": 325, "label": {"en": "phone lines in the open phone list", "ne": "सार्वजनिक टेलिफोन सूचीमा नम्बर"}, "src": SRC_DIR, "src_url": DIRU + "?view=phones"},
    ],
    "notes": [
        {"text": {"en": "GitHub's Octoverse 2026 report describes the Rasuwa flood bulletin and Gati in its opening section.",
                  "ne": "GitHub को Octoverse 2026 प्रतिवेदनको सुरुको खण्डमा रसुवा बाढी बुलेटिन र गतिको उल्लेख छ।"},
         "link": {"en": "Read it on github.blog", "ne": "github.blog मा पढ्नुहोस्"},
         "url": "https://github.blog/news-insights/octoverse/octoverse-commits-pushes-reach-new-highs-in-2026-as-developers-build-with-agents/"},
        {"text": {"en": "The Rasuwa Flood Bulletin repository has 25 stars and 12 forks on GitHub, counted on 28 Dec 2026.",
                  "ne": "रसुवा बाढी बुलेटिनको रिपोजिटरीमा GitHub मा २५ स्टार र १२ फोर्क छन् (२०२६ डिसेम्बर २८ को गणना)।"},
         "link": {"en": "Open the repository", "ne": "रिपोजिटरी खोल्नुहोस्"}, "url": "https://github.com/nirajbhusal/rasuwa-flood-bulletin"},
    ],
}
DATA.mkdir(exist_ok=True)
for name, obj in (("entries.json", entries), ("budget.json", budget), ("impact.json", impact)):
    (DATA / name).write_text(json.dumps(obj, ensure_ascii=False, indent=1), encoding="utf-8")
from collections import Counter
print(Counter(x["c"] for x in E))
