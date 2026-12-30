POW = "NAT-2026-09-05-001"
ACCOUNTS = "NAT-2026-09-29-005"
STABLE = "NAT-2026-12-30-001"
NONPROFIT = "NAT-2026-12-30-002"

# Source rows: stable key, date, label, publisher, source type, URL, exact inspected representation.
SOURCES = [
    ("ua_pow_350_dec30", "2026-12-30", "Ukraine’s POW headquarters: December returns and next stage", "Ukraine Coordination Headquarters for the Treatment of Prisoners of War", "primary government statement", "https://koordshtab.gov.ua/posts/1352-ukrayinskykh-zakhysnykiv-povernuly-z-polonu-u-hrudni-hotuyemo-nastupnyy-obmin-%E2%80%94-oleh-ivashchenko-4116", "ukraine.inspected.txt"),
    ("ap_pow_exchange_dec30", "2026-12-30", "Officials report December 30 exchange of 350 prisoners on each side", "Associated Press", "independent reporting", "https://apnews.com/article/russia-ukraine-war-attack-prisoner-swap-ceasefire-d0b8232d8d353420dae9849ba5166116", "ap-pow.html"),
    ("fr_trump_accounts_pilot_dec30", "2026-12-30", "T.D. 10062: Trump Accounts Contribution Pilot Program", "Federal Register / Treasury and IRS", "primary final regulations", "https://www.govinfo.gov/content/pkg/FR-2026-12-30/html/2026-26575.htm", "2026-26575.htm"),
    ("easler_trump_accounts_pilot_dec29", "2026-12-29", "Analysis of final Trump Account pilot contribution rules", "Easler Law", "independent specialist analysis", "https://easlerlaw.com/news/irs-trump-account-1000-pilot-program-contribution-final-rules-february-28-2027", "tax-accounts.html"),
    ("fr_treasury_state_stablecoin_dec30", "2026-12-30", "Treasury final rule on state regulatory regimes and transitional safe harbor", "Federal Register / Treasury", "primary final rule", "https://www.govinfo.gov/content/pkg/FR-2026-12-30/html/2026-26548.htm", "2026-26548.htm"),
    ("fr_irs_fiscal_sponsorship_dec30", "2026-12-30", "Form 990 Fiscal Sponsorship Reporting proposed regulations and hearing", "Federal Register / Treasury and IRS", "primary proposed rule", "https://www.govinfo.gov/content/pkg/FR-2026-12-30/html/2026-26568.htm", "2026-26568.htm"),
    ("cftd_fiscal_sponsorship_dec29", "2026-12-29", "Independent tax analysis of proposed fiscal sponsorship reporting", "Current Federal Tax Developments", "independent specialist analysis", "https://www.currentfederaltaxdevelopments.com/blog/2026/12/29/fiscal-sponsors-come-into-view-proposed-regulations-would-require-project-level-reporting-on-form-990", "tax-nonprofit.html"),
]

def claim(fact, *supports):
    return (fact, supports)

UPDATES = {
    POW: dict(
        title="Ukraine and Russia exchange 350 prisoners per side ahead of next holiday pause",
        dek="Ukraine’s coordination headquarters confirms the return of 350 Ukrainians; AP reports a reciprocal exchange. The remaining announced transfers and ceasefire compliance are separate questions.",
        claims=[
            claim("On December 30, Ukraine’s prisoner-of-war coordination headquarters said 350 Ukrainian personnel had returned in the latest Abu Dhabi exchange stage, bringing its reported December return count to 1,352. Associated Press reported that officials said 350 prisoners were exchanged on each side in an operation in Belarus.",
                  ("ua_pow_350_dec30", "Opening paragraphs and the head of the coordination headquarters’ statement", "reported"),
                  ("ap_pow_exchange_dec30", "Opening reports of 350 POWs on each side and operation in Belarus", "reported")),
            claim("Ukraine’s headquarters thanked the United States and United Arab Emirates for mediation and said it was preparing the next stage. AP described another tranche as scheduled, not complete by this check. The exchange is not evidence that either side complied with the next time-limited holiday pause.",
                  ("ua_pow_350_dec30", "Preparation for the next stage and acknowledgment of U.S. and UAE mediation", "announced"),
                  ("ap_pow_exchange_dec30", "Reporting distinguishes the actual operation from the remaining planned transfer and upcoming ceasefire", "reported")),
        ],
        significance="The confirmed stage is a concrete humanitarian result of the Abu Dhabi process. It neither completes the planned December exchange nor demonstrates broader ceasefire compliance or a peace settlement.",
        goalpost="The administration credits U.S. mediation and presents the exchange as humanitarian diplomacy; Ukraine’s coordination headquarters separately thanked the U.S. and UAE. The remaining transfers and the holiday ceasefire still require separate verification.",
        maybe_therefore="Maybe mediated transfers can deliver discrete humanitarian results even while fighting persists. Therefore verify each remaining tranche against on-record reports from both sides and assess the next pause separately against timestamped incident reporting.",
        evidence="The count of 350 Ukrainian returns is a named government report corroborated by AP’s reporting on the reciprocal transfer. No completed December 31 stage or exact count attributed solely to Trump’s post is treated as verified.",
        summary="Reported December 30 reciprocal stage added to existing Abu Dhabi/holiday-pause record; remaining tranche not completed by cutoff.",
        question="Verify the remaining planned tranche and incident-based compliance separately.",
    ),
    ACCOUNTS: dict(
        title="Treasury and IRS finalize separate $1,000 Trump Account pilot election rules",
        dek="The final rule specifies how to elect the one-time federal contribution and is distinct from automatic account creation and private gifts.",
        claims=[
            claim("On December 30 Treasury and the IRS published final regulations under Internal Revenue Code section 6434 covering the timing and method of electing the one-time $1,000 federal pilot contribution and the effects of a processed election. The final regulations take effect March 1, 2027.",
                  ("fr_trump_accounts_pilot_dec30", "Summary, Dates, and final §301.6434-1", "publication_only"),
                  ("easler_trump_accounts_pilot_dec29", "Independent tax practitioner’s description of the election rules and effective date", "reported")),
            claim("The rule applies the statute to eligible U.S.-citizen children born in 2025 through 2028 who have been issued a Social Security number. A qualifying individual must make a separate pilot election; automatic account creation and private gifts alone do not trigger a federal deposit.",
                  ("fr_trump_accounts_pilot_dec30", "Preamble on automatic account creation versus separate elections; §301.6434-1(a)–(c)", "publication_only")),
        ],
        significance="The final rule makes the federal payment pathway explicit and limits what can be inferred from earlier administration-reported account counts. Eligibility, account opening, elections and paid contributions are different measures.",
        goalpost="Treasury and IRS explain that the statute authorizes a one-time payment only on election, not universal automatic payments, and fixes eligibility without an income adjustment. That rationale does not establish participation rates or distributional outcomes.",
        maybe_therefore="Maybe the separate election helps ensure a qualifying person authorizes the contribution, but it can also create a gap between accounts created and payments received. Therefore track valid elections and actual federal deposits separately from automatic openings and private contributions.",
        evidence="Final regulatory text and specialist analysis establish the published rule and future effective date; no new deposits, election counts or measured outcomes are inferred from publication.",
        summary="Final pilot-election regulation added to the existing Trump Accounts implementation record.",
        question="Verify effective-date implementation and receipt counts by cohort; distinguish federal and private contributions.",
    ),
    STABLE: dict(
        title="Treasury finalizes a state stablecoin pathway and limited transition",
        dek="Federal rules now define how state regimes can demonstrate substantial similarity. A limited safe harbor starts January 18, 2027.",
        tags=["financial regulation","stablecoins","federal-state regulation"],
        institutions=["U.S. Department of the Treasury","Stablecoin Certification Review Committee"],
        claims=[
            claim("Treasury’s GENIUS Act rule was published December 30. Its principles for assessing whether state stablecoin supervision is substantially similar to the federal framework took effect that day. Eligible issuers with up to $10 billion in consolidated outstanding issuance can use a qualifying state framework; publication is not approval of any particular state, firm or product.",
                  ("fr_treasury_state_stablecoin_dec30", "Summary, Dates, Part 1521 and Treasury’s explanation of the section 4(c) threshold", "implemented")),
            claim("The separate limited safe harbor takes effect January 18, 2027. It applies only to qualifying state-approved issuers that had approval and issued before December 1, 2026, limits issuance, and can end sooner than twelve months if certification is approved or finally denied.",
                  ("fr_treasury_state_stablecoin_dec30", "Amendatory instruction 3; 12 CFR 1523.4(d)(1)–(4)", "publication_only")),
        ],
        significance="This is the Treasury rule governing state-level certification and limited transition, not the FDIC subsidiary rule. It can preserve a state regulatory pathway while setting a common federal floor.",
        goalpost="Treasury says the transition is meant to avoid abrupt disruption while states are assessed and preserve the statutory choice between qualifying state and federal regulation.",
        maybe_therefore="Maybe the transition can prevent disruption without sacrificing comparable safeguards. Therefore compare actual state decisions, supervisory conditions, use of the safe harbor, reserve and redemption performance and consumer outcomes before judging equivalence.",
        evidence="The published final regulation establishes the distinct effective dates and rule text. No issuer approvals, state certifications or performance results were inferred. Secondary summaries of this rule traced to Treasury and were not treated as independent corroboration.",
        summary="Treasury state-certification principles effective December 30; January 18 safe harbor not yet effective.",
        question="Verify certification decisions, actual use of the safe harbor and measured outcomes.",
    ),
    NONPROFIT: dict(
        title="Treasury proposes project-level Form 990 reporting by fiscal sponsors",
        dek="The IRS proposal would require certain public charities to disclose sponsored projects and financial activity; it does not change current filing requirements.",
        tags=["tax administration","charities","proposed rule"],
        institutions=["U.S. Department of the Treasury","Internal Revenue Service"],
        claims=[
            claim("On December 30 Treasury and the IRS published a proposed rule to require covered public charities acting as fiscal sponsors to report covered project activities on annual information returns. Under the proposed per-project exception, the sponsor would not have to report a project if both fiscal-year receipts and disbursements for it were below $50,000.",
                  ("fr_irs_fiscal_sponsorship_dec30", "Summary and proposed §1.6033-2 provisions on project reporting thresholds", "proposed"),
                  ("cftd_fiscal_sponsorship_dec29", "Independent tax analysis of project-level disclosure and exceptions", "reported")),
            claim("The notice gives March 1, 2027 as the deadline for written or electronic comments and schedules a March 18 public hearing, subject to cancellation if no speaking outlines are received. No final reporting requirement was established by the notice.",
                  ("fr_irs_fiscal_sponsorship_dec30", "Dates and hearing instructions; action labeled notice of proposed rulemaking", "proposed")),
        ],
        significance="Project-level information could give regulators and donors visibility into money managed by fiscal sponsors and could also impose recordkeeping burdens on sponsors and projects. The text is a proposal subject to public comment.",
        goalpost="Treasury and IRS say the proposal should improve visibility and administration of the charitable subsidy, with a $50,000 project exclusion intended to reduce burden on smaller arrangements.",
        maybe_therefore="Maybe project-level reporting will improve oversight, but the actual compliance burden and any effect on access to sponsorship are unknown. Therefore track comments, any final thresholds and disclosures, and measured administrative costs and oversight results.",
        evidence="The Federal Register text and independent tax analysis support the proposed status and reporting framework; no present filing obligation or measured impact is asserted.",
        summary="Nationwide Form 990 fiscal sponsorship proposal, with open comment period and no final obligation.",
        question="Track docket comments, final disposition, scope, effective date and evidenced reporting costs.",
    ),
}
