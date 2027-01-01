"""Evidence-bound January 1 noon national changes."""

S = {
    "copper_cbp": ("U.S. Customs and Border Protection", "Implementation guidance", "2026-12-31", "https://content.govdelivery.com/accounts/USDHSCBP/bulletins/43829e7", "cbp"),
    "agoa_proclamation": ("White House", "Presidential proclamation", "2026-12-30", "https://www.whitehouse.gov/presidential-actions/2026/12/to-take-certain-actions-under-the-african-growth-and-opportunity-act-and-for-other-purposes/", "agoa"),
    "agoa_wire": ("Reuters", "Independent reporting", "2026-12-31", "https://theedgemalaysia.com/node/831593", "agoa_wire"),
    "signed7": ("White House", "Presidential signing notice", "2026-12-31", "https://www.whitehouse.gov/briefings-statements/2026/12/president-trump-signed-7-congressional-bills-into-law/", "whitehouse_bills"),
    "nasa_enrolled": ("U.S. Government Publishing Office", "Enrolled bill", "2026-12-22", "https://www.govinfo.gov/content/pkg/BILLS-119hr7273enr/html/BILLS-119hr7273enr.htm", "nasa_text"),
    "nasa_response": ("NASA", "Agency statement", "2026-12-31", "https://www.nasa.gov/news-release/nasa/", "nasa"),
    "nasa_independent": ("SpacePolicyOnline.com", "Independent reporting", "2026-12-31", "https://spacepolicyonline.com/news/trump-signs-2026-nasa-authorization-into-law/", "nasa_independent"),
    "wrda_enrolled": ("U.S. Government Publishing Office", "Enrolled bill", "2026-12-22", "https://www.govinfo.gov/content/pkg/BILLS-119hr11424enr/html/BILLS-119hr11424enr.htm", "wrda_text"),
    "wrda_house": ("House Committee on Transportation and Infrastructure", "Committee announcement", "2026-12-31", "https://transportation.house.gov/news/documentsingle.aspx?DocumentID=410389", "wrda_house"),
    "cuba_letter_ap": ("Associated Press", "Independent reporting", "2027-01-01", "https://www.local10.com/news/politics/2027/01/01/intel-agencies-brief-congress-on-cuba-drone-program-but-didnt-assess-imminent-threat-before-strike/", "cuba_ap"),
    "cuba_letter_cbs": ("CBS News", "Independent reporting", "2027-01-01", "https://www.cbsnews.com/news/intelligence-officials-declassify-cuba-drone-program-details-congress/", "cuba_cbs"),
}

R = {
    "NAT-2026-12-30-006": {
        "title": "Trump’s 15% refined copper duty takes effect under CBP entry guidance",
        "dek": "CBP identified covered refined copper and copper alloys and the entry code for the additional duty. Cargo-level collections were not measured.",
        "significance": "The January 1 effective date changes the duty owed on covered entries, not just the prospect of a tariff. Exposure depends on tariff classification and whether particular goods fall within the specified coverage; this is not a blanket duty on every copper product.",
        "goalpost": "The administration’s stated Section 232 rationale is to protect domestic copper production and reduce its reliance on imports in the interest of national security. CBP’s announcement explains the treatment at entry; it does not measure new production or supply-chain resilience.",
        "maybe_therefore": "Maybe a higher duty will induce refiners to expand U.S. output and change import sourcing, or it may raise domestic input costs before supply can respond. Therefore compare customs entries and collections, domestic production and downstream input prices before claiming either result.",
        "evidence": "Signed presidential proclamation, independently reported when ordered; CBP’s dated operational instructions confirm entry treatment effective January 1. No transaction-level collections or measured outcomes verified.",
        "action": "Updated the December 30 tariff order to reflect January 1 effectiveness and the published CBP entry guidance.",
        "qualify": {0: "The December 30 proclamation sets an additional 15% duty on listed refined copper products for consumption entries or withdrawals from warehouse from January 1, 2027 at 12:01 a.m. Eastern, unless an exception applies. It schedules 30% from January 1, 2028. Neither rate was in effect at the December 31 review cutoff."},
        "facts": [
            ("The covered refined copper duty took effect January 1. CBP’s Cargo Systems Messaging Service bulletin 70789607 directs importers and brokers to use HTSUS 9903.82.27 for the listed refined-copper and alloy subheadings, with an additional 15% ad valorem duty on covered goods entered or withdrawn from warehouse for consumption.", ("copper_cbp",), "CBP bulletin, Effective Date and Filing Instructions, HTSUS 9903.82.27", "implemented"),
            ("CBP separately says its ACE functionality for reporting the countries of smelt and cast will become available February 1, 2027. That is a reporting-system milestone, not a postponement of the January 1 duty.", ("copper_cbp",), "CBP bulletin, Country of Smelt and Cast, ACE functionality", "announced"),
        ],
    },
    "NAT-2026-11-02-002": {
        "title": "Rwanda and South Africa lose U.S. AGOA eligibility as proclamation takes effect",
        "dek": "The January 1 designation change follows the administration’s November notice. It does not eliminate other tariff treatments that may apply independently.",
        "significance": "Covered products from the two countries lose a specific preference under U.S. trade law. The change can affect exporters and U.S. importers, but its scope depends on product classification, origin and other applicable duty rules.",
        "goalpost": "The administration says the countries no longer meet AGOA eligibility requirements. USTR previously cited trade and governance or foreign-policy concerns and said it was working toward compliance. The proclamation implements the legal determination; it does not independently verify each allegation made to justify it.",
        "maybe_therefore": "Maybe ending the preferences will encourage steps toward renewed eligibility, or it may mainly redirect trade. Therefore look for official redesignation criteria and decisions, actual customs treatment and trade volumes before claiming compliance, retaliation or a measured economic effect.",
        "evidence": "The November notification remains part of the record. The published proclamation and independent Reuters coverage verify the country designations ended effective January 1; collections and trade effects were not verified.",
        "action": "Updated the stable November 2 AGOA notice with the December 30 signed proclamation and its effective January 1 cutoff.",
        "qualify": {0: "The Office of the U.S. Trade Representative announced on November 2 that President Trump notified Congress and the governments of Rwanda and South Africa of his intent to terminate their eligibility for African Growth and Opportunity Act trade preferences as of January 1, 2027. The notification and announced decision were complete; duty-free treatment had not ended as of the November 2 review."},
        "facts": [
            ("The December 30 proclamation terminates Rwanda’s and South Africa’s beneficiary designations under AGOA effective January 1, 2027, and removes both from general note 16(a) of the Harmonized Tariff Schedule. This changes program eligibility on that date, not all U.S. tariff classifications for their exports.", ("agoa_proclamation", "agoa_wire"), "Proclamation paragraph 6 and operative clauses (4)–(6); Reuters opening paragraphs", "implemented"),
        ],
    },
    "NAT-2026-12-30-008": {
        "date": "2026-12-30", "institutions": ["The White House", "NASA", "U.S. Congress"], "tags": ["NASA", "space policy", "authorizations"],
        "title": "Trump signs NASA’s fiscal 2027 authorization",
        "dek": "The NASA Authorization Act sets program direction and authorizes about $26.07 billion for FY2027; it is not an appropriation.",
        "significance": "The law sets the agency’s program direction for Artemis, lunar infrastructure and continued access to low Earth orbit, as well as science and aeronautics. Whether NASA can execute on that direction depends on future funding, program choices and schedules.",
        "goalpost": "NASA Administrator Jared Isaacman welcomed the administration’s and Congress’s support. NASA describes the law as advancing U.S. leadership and providing direction across exploration, science, aeronautics and space technology.",
        "maybe_therefore": "Maybe giving NASA clear statutory direction will help it coordinate programs and suppliers, but authorization alone cannot staff, pay for or deliver those programs. Therefore track appropriations, program baselines and completed milestones separately.",
        "evidence": "The White House confirms signing; the enrolled bill, NASA statement and independent SpacePolicyOnline reporting establish the main provisions and distinguish authorization from appropriations.",
        "action": "Added the enacted H.R. 7273 after reviewing the enrolled text, the agency’s explanation and independent specialist reporting; selected year-end catch-up.",
        "facts": [
            ("The White House says President Trump signed H.R. 7273 on December 30. Section 101 authorizes $26,072,336,000 for NASA in fiscal 2027; the authorization does not itself appropriate that sum.", ("signed7", "nasa_enrolled", "nasa_independent"), "White House signing list; enrolled section 101; independent reporting on funding status", "implemented"),
            ("The enrolled measure sets direction on Artemis, a lunar base, and low-Earth-orbit activities including the International Space Station. It does not establish that a lunar base has been built or that mission milestones were met.", ("nasa_enrolled", "nasa_response"), "Enrolled sections 202, 208, and title III, including section 306; NASA release on programs", "ordered"),
        ],
    },
    "NAT-2026-12-30-009": {
        "date": "2026-12-30", "institutions": ["The White House", "U.S. Congress", "U.S. Army Corps of Engineers"], "tags": ["water infrastructure", "Army Corps", "authorizations"],
        "title": "Trump signs H.R. 11424 authorizing Army Corps water projects",
        "dek": "The Sam Graves Water Resources Development Act covers navigation, flood and storm risk, and ecosystem restoration projects; project spending is not established by signing.",
        "significance": "The law authorizes specific federal water projects and changes administrative rules for existing water-resource programs. Listed project costs and federal shares are not proof of an enacted appropriation, a contract award, or completed construction.",
        "goalpost": "The administration’s signing notice identifies the authority as supporting navigation, flood and storm risk reduction, and ecosystem restoration. The House committee likewise says the law addresses waterways, ports, flood protection and water infrastructure.",
        "maybe_therefore": "Maybe the new authorizations will move delayed projects into funding and construction, but execution can still depend on appropriations, cost sharing and agency decisions. Therefore verify Corps work plans, obligations and project milestones before attributing any physical improvements to signing.",
        "evidence": "White House expressly dates the signature December 30; the House committee’s December 31 announcement confirms signing but calls it same-day. The White House’s dated signing notice supplies the event date; enrolled text establishes scope. Independent signing account and project outlays not verified.",
        "action": "Added enacted H.R. 11424 from the White House signing notice, enrolled text and House committee announcement; selected year-end catch-up.",
        "facts": [
            ("The White House’s December 31 signing notice explicitly says Trump signed H.R. 11424 on December 30. The House Transportation and Infrastructure Committee also confirmed the signature in its December 31 release, which described it as occurring that day.", ("signed7", "wrda_house"), "White House dated introduction and bill list; House committee dated opening paragraph", "implemented"),
            ("The enrolled act authorizes Corps projects for navigation, flood risk management and other purposes under section 1401; it also addresses electronic filing and tracking of certain permit applications. These statutory provisions do not verify individual appropriations, awards or construction activity.", ("wrda_enrolled", "signed7"), "Enrolled sections 1104 and 1401; White House description of covered projects", "ordered"),
        ],
    },
    "NAT-2026-12-25-001": {
        "title": "Havana strike: U.S. intelligence officials’ letter to Congress reported",
        "dek": "AP and CBS reported a letter about Cuban capabilities after the strike; their accounts do not establish an imminent attack.",
        "significance": "The release of intelligence to Congress gives lawmakers material to compare with the administration’s justification for the December 28 strike. A reported capability assessment and the prospect of retaliation are different from an assessment of imminent attack or a legal finding that the strike was authorized.",
        "goalpost": "The administration’s strongest stated rationale is that foreign-assisted Cuban programs posed a risk to U.S. interests. Trump invoked Article II in his war-powers notice, described the strike as limited, and cited protection of U.S. personnel and facilities. The officials’ letter, as reported, describes a potential threat, not independent proof of imminence or of all claims about the program.",
        "maybe_therefore": "Maybe the intelligence supported concern about a developing capability and future risk, while still leaving the timing and necessity of this strike disputed. Therefore distinguish the relevant pre-strike assessment, congressional authorization or oversight, and independent evidence of the strike’s consequences.",
        "evidence": "The existing official war-powers notice and independently documented attack are retained. AP and CBS independently report a dated intelligence letter and its contents; a separately retrievable original and underlying intelligence were not located.",
        "action": "Updated the existing Havana-strike sequence with independently corroborated reporting about a signed intelligence letter to Congress.",
        "facts": [
            ("AP and CBS reported on January 1 that the leaders of U.S. intelligence agencies sent Congress an assessment of Cuba’s drone program. CBS identifies Director of National Intelligence Jay Clayton and CIA Director John Ratcliffe among the signers of the letter dated December 31. The reports describe a capability and potential risk to U.S. interests; they do not establish that Cuba was preparing an imminent attack.", ("cuba_letter_ap", "cuba_letter_cbs"), "AP opening and assessment paragraphs; CBS opening and signatories", "reported"),
        ],
    },
}
