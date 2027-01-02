"""Source-bound national developments identified on January 2 (Indianapolis)."""
S = {
    "iran_white_house_pool": ("White House press office", "Presidential statement distributed to press pool", "2027-01-01", "https://bnonews.com/whpool/9mRhNTfH", "iran_pool"),
    "iran_ap": ("Associated Press", "Independent reporting", "2027-01-01", "https://abcnews.com/amp/International/wireStory/president-trump-us-israel-launched-joint-campaign-iran-139302281", "iran_ap"),
    "iran_reuters": ("Reuters", "Independent reporting", "2027-01-01", "https://theedgemalaysia.com/node/831688", "iran_reuters_extract"),
    "house_rules_draft": ("U.S. House of Representatives", "Proposed House rules text", "2027-01-01", "https://docs.house.gov/billsthisweek/20261228/BILLS-119hres5.pdf", "war_draft"),
    "house_rules_announcement": ("Office of Representative Hakeem Jeffries", "Leadership announcement", "2027-01-01", "https://jeffries.house.gov/2027/01/01/house-democrats-unveil-new-rules-that-put-the-american-people-back-in-charge/", "war_rules"),
    "house_war_powers_reporting": ("Associated Press", "Independent reporting", "2027-01-01", "https://www.wral.com/news/ap/ee915-democrats-preparing-war-powers-resolutions-to-halt-trump-in-iran-cuba/", "war_ap"),
    "wv_medicaid_state": ("West Virginia Bureau for Medical Services", "State implementation notice", "2026-12-17", "https://bms.wv.gov/article/west-virginia-announces-temporary-medicaid-coverage-protection-new-requirements-begin", "wv_medicaid"),
    "va_medicaid_state": ("Virginia Department of Medical Assistance Services", "State provider bulletin", "2026-12-21", "https://vamedicaid.dmas.virginia.gov/bulletin/federal-work-requirements-hold-harmless-option-phased-implementation", "va_medicaid"),
    "cms_medicaid_rule": ("Centers for Medicare & Medicaid Services", "Interim final rule fact sheet", "2026-06-01", "https://www.cms.gov/newsroom/fact-sheets/medicaid-community-engagement-requirement-certain-individuals-interim-final-rule-comment-period-cms", "cms_medicaid_fact"),
}

R = {
    "NAT-2026-08-17-001": {
        "title": "United States and Israel resume major strikes on Iran",
        "dek": "Trump publicly acknowledged the January 1 operation; AP and Reuters separately reported the renewed strikes. Their military and civilian effects remain unverified.",
        "significance": "The renewed attack marks an escalation in the same Iran campaign already tracked here after a lull. It increases risks of regional escalation and puts renewed pressure on legislators to address the scope and authorization of the campaign.",
        "goalpost": "The president said the renewed use of force was necessary to protect Americans and prevent Iran from acquiring a nuclear weapon, alleging new threats and failed diplomacy. His account explains the administration decision; it does not independently prove imminence, casualty figures, or the operation's effectiveness.",
        "maybe_therefore": "Maybe the operation was intended to disrupt threats the administration judged urgent, while the evidence publicly available so far does not establish the necessity or effect of the strikes. Therefore assess any formal war-powers notice, independent harm and damage reports, and released intelligence separately before drawing conclusions about legality, imminence, or success.",
        "evidence": "Implemented operation corroborated by independent contemporaneous reporting. Presidential statement establishes the administration's account. No independent confirmation of reported outcomes, full scope, or the allegations offered as justification.",
        "action": "Updated the existing Iran campaign record with the independently corroborated January 1 resumption of major U.S.–Israeli strikes, not a duplicate campaign entry.",
        "facts": [
            ("On January 1, the United States and Israel launched new strikes against Iran. The president publicly acknowledged U.S. involvement, and the Associated Press and Reuters separately reported that the renewed operation was underway.", ("iran_white_house_pool", "iran_ap", "iran_reuters"), "White House pool statement opening; AP and Reuters opening paragraphs", "implemented"),
            ("Trump cited risks to Americans, Iran's nuclear program, and unsuccessful diplomacy in explaining his decision. The statement did not independently establish its factual allegations or verify casualty figures and outcomes.", ("iran_white_house_pool", "iran_ap"), "President's official statement, rationale paragraphs; AP reporting and qualification", "announced"),
        ],
    },
    "NAT-2027-01-01-001": {
        "date": "2027-01-01", "institutions": ["U.S. House of Representatives", "House Rules Committee"], "tags": ["war powers", "Iran", "Cuba", "Congress"],
        "title": "Incoming House leaders propose fast-track votes on Iran and Cuba war powers",
        "dek": "The January 1 House rules draft would clear floor consideration of two separate withdrawal measures if the House adopts the package.",
        "significance": "A procedural vote could make it easier for the House to test support for limits on unauthorized hostilities. It is distinct from the earlier Senate funding amendment and would not, by itself, end military operations or cut funding.",
        "goalpost": "The president publicly justified the latest Iran strike on U.S. security grounds. The incoming House leaders say Congress should act promptly to address the Iran war. The source packet does not show a separate administration position on these draft floor rules.",
        "maybe_therefore": "Maybe the expedited procedures will produce votes without enough support for an enforceable limit. Therefore verify the rules vote, the final text and votes on each numbered measure, and any resulting binding congressional action separately.",
        "evidence": "Proposed rules text on the House document server and a dated leadership announcement, independently covered. The document placeholders carry no resolution numbers and are not evidence of a filing or vote.",
        "action": "Added the formal January 1 draft House rules package for consideration of separate Iran and Cuba war-powers measures; no passage or withdrawal inferred.",
        "facts": [
            ("On January 1, Speaker-designate Hakeem Jeffries and Rules Committee chair-designate James P. McGovern announced the proposed House rules package. Section 5(f)–(g) of the House draft would clear floor consideration of separate joint resolutions to direct removal of U.S. forces from hostilities in or against Iran and Cuba that Congress had not authorized.", ("house_rules_draft", "house_rules_announcement", "house_war_powers_reporting"), "House draft pp. 63–65, section 5(f) and (g); dated House announcement and AP report", "proposed"),
            ("The draft conditions each procedure on adoption of the rules and uses placeholder numbers for both underlying resolutions. It does not show that the rules were adopted, that either joint resolution passed, or that U.S. forces were withdrawn.", ("house_rules_draft",), "House draft pp. 64–65, effective-condition wording and resolution placeholders", "proposed"),
        ],
    },
    "NAT-2026-11-13-012": {
        "title": "Medicaid work requirement starts on different state timelines",
        "dek": "West Virginia began its January 1 phase with a coverage safeguard; Virginia set a March 1 work-requirement start and began six-month renewals January 1.",
        "significance": "A federal implementation date does not establish one nationwide enforcement date or loss of coverage. State timing, exceptions, and temporary protections determine how the requirement affects eligible recipients.",
        "goalpost": "CMS describes the work requirement as statutory and says implementation requires major system and operational changes. Virginia says its phased rollout will give applicants and members more time and minimize coverage disruption; West Virginia describes a temporary coverage protection.",
        "maybe_therefore": "Maybe a phased rollout will let states verify compliance and exemptions before eligible people are harmed. Therefore check state schedules and then compare actual notices, denials, and disenrollments against the separate eligibility rules before inferring outcomes.",
        "evidence": "Federal CMS implementation materials and direct state notices establish the distinct schedules and limited scope of the safeguards; no measured coverage effect or nationwide protection is established.",
        "action": "Updated the existing CMS enforcement-pause event with the documented January 1 and March 1 implementation distinctions in West Virginia and Virginia.",
        "facts": [
            ("West Virginia's Medicaid agency set January 1 as the start of its federal community-engagement rollout and says its temporary hold-harmless period protects affected members from losing coverage on that ground through June 30. The notice is not a measure of actual coverage losses.", ("wv_medicaid_state", "cms_medicaid_rule"), "West Virginia December 17 coverage-protection notice; CMS statutory implementation overview", "implemented"),
            ("Virginia's Medicaid provider bulletin says six-month renewals for its expansion population began January 1 but the work-requirement phase starts March 1. It says the temporary protection applies to the work rule, that other eligibility rules remain in force, and that full work-rule enforcement is scheduled for July 1.", ("va_medicaid_state", "cms_medicaid_rule"), "Virginia December 21 bulletin, dates and other-eligibility caveat; CMS implementation overview", "announced"),
        ],
    },
}
