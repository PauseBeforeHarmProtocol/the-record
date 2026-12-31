from pathlib import Path

WH = "https://www.whitehouse.gov/briefings-statements/2026/12/president-trump-signed-103-congressional-bills-into-law-and-issued-3-vetoes/"
GPO = "https://www.govinfo.gov/content/pkg/"
sources = {
 "wh_dec30_package_103_2026": ("White House December 30 signed bills and vetoes notice", "White House", "primary", WH, "president-trump-signed-103-congressional-bills-into-law-and-issued-3-vetoes.html"),
 "govinfo_greenwood_s1051_enr": ("S. 1051 enrolled text", "GovInfo", "primary", GPO+"BILLS-119s1051enr/html/BILLS-119s1051enr.htm", "s1051-enr.html"),
 "ap_greenwood_s1051_dec30": ("AP: Trump signs Greenwood monument legislation", "Associated Press", "independent", "https://abcnews.com/US/wireStory/trump-signs-bill-designating-1921-tulsa-race-massacre-139262956", "abc-ap-tulsa.html"),
 "court_ncpc_tro_denial_dec30": ("D.D.C. 1:26-cv-04457, Dkt. 16, preliminary relief ruling", "U.S. District Court for D.C.", "primary", "https://storage.courtlistener.com/recap/gov.uscourts.dcd.299942/gov.uscourts.dcd.299942.16.0.pdf", "court-16.0.pdf"),
 "cbs_ncpc_tro_denied_dec30": ("CBS: Judge allows December 31 NCPC meeting to proceed", "CBS News", "independent", "https://www.cbsnews.com/news/trump-golf-course-new-years-eve-ruling-dc-lawsuit/", "cbs-ncpc.html"),
 "ap_ncpc_tro_denied_dec30": ("AP: Judge allows planning commission meeting to proceed", "Associated Press", "independent", "https://www.local10.com/news/national/2026/12/30/judge-allows-planning-commission-meeting-to-move-forward-to-approve-trump-supported-projects/", "ap-ncpc.html"),
 "wh_arkansas_s296_veto_dec30": ("White House S. 296 veto message", "White House", "primary", "https://whitehouse.gov/wp-content/uploads/2026/12/2026_S.296Veto.pdf", "veto-w.pdf"),
 "govinfo_arkansas_s296_enr": ("S. 296 enrolled text", "GovInfo", "primary", GPO+"BILLS-119s296enr/html/BILLS-119s296enr.htm", "s296-enr.html"),
 "wh_permitting_s5848_veto_dec30": ("White House S. 5848 veto message", "White House", "primary", "https://whitehouse.gov/wp-content/uploads/2026/12/2026_S.5848Veto.pdf", "veto-j.pdf"),
 "govinfo_permitting_s5848_enr": ("S. 5848 enrolled text", "GovInfo", "primary", GPO+"BILLS-119s5848enr/html/BILLS-119s5848enr.htm", "s5848-enr.html"),
 "rollcall_dec30_vetoes": ("Roll Call: Trump rejects changes to energy permitting overhaul", "Roll Call", "independent", "https://rollcall.com/2026/12/30/trump-rejects-changes-to-energy-permitting-overhaul", "rollcall.html"),
 "wh_pechanga_hr5682_veto_dec30": ("White House H.R. 5682 veto message", "White House", "primary", "https://whitehouse.gov/wp-content/uploads/2026/12/2026HR5682Veto.pdf", "veto-p.pdf"),
 "govinfo_pechanga_hr5682_enr": ("H.R. 5682 enrolled text", "GovInfo", "primary", GPO+"BILLS-119hr5682enr/html/BILLS-119hr5682enr.htm", "hr5682-enr.html"),
 "zsu_new_year_truce_dec30": ("Ukraine General Staff New Year ceasefire statement", "Armed Forces of Ukraine", "primary", "https://www.zsu.gov.ua/en/news/important-information-on-the-ceasefire-over-the-new-year-holidays", "zsu-truce-source.txt"),
 "reuters_new_year_truce_dec30": ("Reuters: New Year truce begins after Wednesday prisoner exchange", "Reuters", "independent", "https://www.investing.com/news/world-news/russian-air-attack-strikes-buildings-in-kyiv-mayor-says-5106894", "reuters-truce.html"),
 "reuters_havana_traffic_dec30": ("Reuters flight-tracking report on partial return of Havana traffic", "Reuters", "independent", "https://theprint.in/world/some-cargo-charter-flights-return-to-havana-after-us-military-strikes/3140669/", "reuters-cuba-source.txt"),
}

records = {
 "NAT-2026-09-05-001": dict(
 title="Second Ukraine–Russia holiday ceasefire begins after reciprocal exchange",
 dek="On-record announcements and Reuters reporting establish the start of the limited pause, not full compliance or completion of all planned transfers.",
 facts=[
 ("The Ukrainian General Staff said the second holiday pause began December 30 at 11:01 p.m. Kyiv time (4:01 p.m. EST). Reuters reported that Russia’s defense ministry acknowledged that a pause had begun at 21:00 GMT, one minute earlier than the Ukrainian announcement. The parties’ statements establish their on-record positions; no precise common timestamp or verified compliance rate is inferred.",["zsu_new_year_truce_dec30","reuters_new_year_truce_dec30"],"Ukrainian General Staff’s opening schedule and Reuters’ attributed Russian Defense Ministry account."),
 ("Reuters quoted U.S. European Command as saying it would continue to facilitate a communication and monitoring mechanism. The early report did not verify compliance over the period or completion of a later prisoner-transfer tranche.",["reuters_new_year_truce_dec30"],"Reuters paragraphs on EUCOM, immediate reports and the completed December 30 exchange."),
 ],
 significance="The limited pause moved from plan to reported start. Its value depends on observed conduct and it is not a broader peace agreement.",
 goalpost="The U.S. military describes the facilitation as a way to improve communication and transparency. Both parties’ early statements should be distinguished from verified incident reports and subsequent prisoner transfers.",
 maybe_therefore="Maybe the monitoring mechanism provides a useful channel during the pause. Therefore compare timestamped reports from both sides and independent observers; assess the exchange and compliance separately.",
 evidence="Primary Ukrainian General Staff statement and Reuters reporting on named official positions, including the Russian Defense Ministry and U.S. European Command; no verified overall compliance.", status="reported",
 action="Second holiday pause reported begun; U.S. monitoring role attributed and further exchanges withheld."),
 "NAT-2026-12-28-001": dict(
 title="Some Havana flights return after FAA narrows eastern Cuba restriction",
 dek="Flight-tracking reporting shows limited arrivals, not restored scheduled U.S. passenger service or an official all-clear.",
 facts=[
 ("Reuters reported December 30 that flight-tracking data showed a Bahamasair arrival in Havana Tuesday and a small number of cargo and charter flights Wednesday. Those observed movements are separate from the FAA restriction’s legal scope, and do not establish that U.S. airlines restored ordinary scheduled service to Havana.",["reuters_havana_traffic_dec30"],"Reuters lead and flight-tracking description; publication and operation dates distinguished."),
 ],
 significance="Observed limited traffic is a better check on airport operations than a scheduled NOTAM endpoint alone, but cannot establish normal service or that all aviation restrictions ended.",
 goalpost="The FAA cited risks from military activity and retained exceptions for emergency and authorized operations. Traffic reported at Havana does not establish different FAA safety findings for the affected eastern area.",
 maybe_therefore="Maybe some operators can resume service under a narrower restriction while individual airlines still suspend routes. Therefore verify the current notices, airlines’ own schedules, and actual departures before calling service normal.",
 evidence="Reuters flight-tracking reporting supplements the previously attached FAA notices. Limited observed arrivals only; later operating notices and full route restoration are not established.",status="reported",
 action="Observed partial Havana flight return; no inference of legal all-clear or normal U.S. scheduled service."),
 "NAT-2026-12-15-004": dict(
 title="Judge denies emergency bid to stop December 31 NCPC meeting",
 dek="The court’s standing ruling leaves the meeting on the calendar, without approving any project or displacing the separate golf-course injunction.",
 facts=[
 ("On December 30, Judge Ana Reyes denied the District’s motion for a temporary restraining order and a stay under 5 U.S.C. §705 in D.D.C. case 1:26-cv-04457. The plaintiffs had not shown a substantial likelihood of standing to halt the December 31 meeting on the asserted informational injuries.",["court_ncpc_tro_denial_dec30","ap_ncpc_tro_denied_dec30"],"Dkt. 16, pp. 1–3, 12–24; AP lead and standing discussion."),
 ("The decision did not pass on the legality of any later commission approval or resolve the merits. Reyes expressly left the preliminary injunction orders in the separate D.C. Preservation League case, No. 26-cv-477, in effect.",["court_ncpc_tro_denial_dec30","cbs_ncpc_tro_denied_dec30"],"Dkt. 16, pp. 3 and 24; CBS discussion of the distinct golf-course case."),
 ],
 significance="The challenged meeting may proceed, but a procedural standing ruling does not authorize construction or erase constraints that apply to a particular project.",
 goalpost="The federal defendants opposed stopping the meeting on the claimed informational injuries; the court concluded that plaintiffs had not shown a legal entitlement to the information they sought. The ruling does not adopt a government position on the merits of future project approvals.",
 maybe_therefore="Maybe the agenda can proceed without causing a cognizable injury at the scheduling stage. Therefore verify the commission’s actual votes, and review any later challenge and the separate injunction before treating an agenda item as an approved or implementable project.",
 evidence="Signed D.D.C. opinion reproduced from the docket, independently reported by AP and CBS; narrow denial of emergency relief, not a merits approval.", status="ordered",
 action="D.D.C. denial of motion for TRO and stay; separate injunction preserved."),
 "NAT-2026-11-09-004": dict(
 title="Trump vetoes amendment to enacted H.R. 2347 permitting overhaul",
 dek="The December 30 veto of S. 5848 leaves the separately enacted December 3 law unchanged absent further action.",
 facts=[
 ("On December 30, Trump returned S. 5848 to the Senate without approval. The enrolled bill would amend parts of the Bipartisan American Affordability and Jobs Act of 2026, which Trump signed separately on December 3 as H.R. 2347. The veto did not repeal or reverse the underlying law.",["wh_permitting_s5848_veto_dec30","govinfo_permitting_s5848_enr","rollcall_dec30_vetoes"],"Signed veto message pp. 1–2; enrolled title and operative amendments; Roll Call lead."),
 ("Trump argued that the proposed historic-preservation changes would bring more lightly federally funded projects under review. He asked Congress to send the farmers’ provisions as a separate bill; the request did not enact them.",["wh_permitting_s5848_veto_dec30","govinfo_permitting_s5848_enr","rollcall_dec30_vetoes"],"Veto pp. 1–2, including the NHPA discussion and final paragraph; enrolled preservation and agriculture provisions."),
 ],
 significance="The decision leaves the existing permitting framework in place, rather than adopting the negotiated revisions. Effects of the underlying law still depend on implementation and litigation.",
 goalpost="The administration says limiting historic-preservation review where federal involvement is minor protects the permitting overhaul from delay. That is the rationale for the veto, not evidence of actual delay, faster permits, or savings.",
 maybe_therefore="Maybe proponents of the follow-up bill and the White House differ over which projects should receive historic-preservation review. Therefore trace the enacted text, subsequent agency guidance and any override or replacement bill before attributing a regulatory or cost outcome to this veto.",
 evidence="Dated veto message, enrolled S. 5848, and Roll Call reporting; an amendment was vetoed, not the underlying law.",status="ordered",
 action="December 30 veto of S. 5848; underlying H.R. 2347 remains enacted."),
 "NAT-2026-12-30-003": dict(
 title="White House confirms signing of Tulsa Greenwood national monument legislation",
 dek="S. 1051 authorizes a new park unit, but formal establishment requires an Interior determination and public notice.",
 facts=[
 ("A White House statement dated December 30 confirmed Trump signed S. 1051, the Historic Greenwood District—Black Wall Street National Monument Establishment Act. AP also reported the signature. The notice does not give the precise signature time or date.",["wh_dec30_package_103_2026","ap_greenwood_s1051_dec30"],"White House signed-bills list, S. 1051 paragraph; AP lead and publication timestamp."),
 ("The enrolled law provides that formal establishment occurs when Interior determines sufficient land or land interests have been acquired to form a manageable unit. Interior must publish notice within 30 days of that determination. The law caps acquisition under that section at five acres and does not affect private property rights in or adjacent to the monument.",["govinfo_greenwood_s1051_enr"],"Enrolled S. 1051, §3(a), (d), and (f)."),
 ],
 significance="This establishes a federal legal pathway to preserve and interpret Black Wall Street and the 1921 Tulsa Race Massacre, not proof that a park has already opened or land has changed hands.",
 goalpost="The White House describes S. 1051 as establishing the Greenwood monument. The statutory condition and notice control when the unit is formally established; the sponsor’s preservation rationale is not evidence of acquisition or operation.",
 maybe_therefore="Maybe the designation will enable durable preservation without disturbing private ownership. Therefore verify the Interior determination, Federal Register notice, acquisition records, and management plan before asserting practical implementation.",
 evidence="White House signature announcement, enrolled bill text, and independent AP reporting. The exact signature time and formal park-unit establishment were not verified.",
 status="reported",tags=["public lands","historic preservation","enacted legislation"],institutions=["White House","U.S. Congress","Department of the Interior","National Park Service"],
 action="Primary White House confirmation resolves prior AP-only signature lead; establishment conditions remain."),
 "NAT-2026-12-30-004": dict(
 title="Trump vetoes Arkansas Valley Conduit repayment bill",
 dek="S. 296 would have extended repayment and eliminated interest on the existing southeastern Colorado water project.",
 facts=[
 ("Trump vetoed S. 296 on December 30, returning it to the Senate. It was a second veto of legislation concerning repayment for the Arkansas Valley Conduit, after the separate H.R. 131 veto a year earlier.",["wh_arkansas_s296_veto_dec30","rollcall_dec30_vetoes"],"Veto message pp. 1–2; Roll Call reporting on the prior bill and current veto."),
 ("The enrolled S. 296 provided for a 100-year repayment period and removed interest language. The veto itself did not cancel the existing project, provide money, or alter the operative repayment statute.",["govinfo_arkansas_s296_enr","wh_arkansas_s296_veto_dec30"],"Enrolled §2; veto return and project description."),
 ],
 significance="The veto leaves rural communities and the federal government under the existing financing framework unless Congress overrides it or enacts another measure.",
 goalpost="Trump argued that waiving interest and extending repayment would shift costs and set a precedent for other local water projects. Supporters framed the provisions as making repayment affordable for communities seeking reliable drinking water.",
 maybe_therefore="Maybe repayment relief would affect both the federal financing costs and the communities’ ability to obtain water service. Therefore distinguish an override or replacement bill from actual project funding, debt terms, construction milestones and water delivery.",
 evidence="Primary veto message and enrolled text corroborated by Roll Call. No confirmed override or cancellation.", status="ordered",
 tags=["veto","water infrastructure","federal repayment"],institutions=["White House","U.S. Congress","Bureau of Reclamation"],
 action="S. 296 veto, distinct from the 2025 veto of H.R. 131."),
 "NAT-2026-12-30-005": dict(
 title="Trump vetoes Pechanga Band land-into-trust bill",
 dek="The veto stops H.R. 5682 from directing the trust transfer; the proposed parcel was not authorized for gaming under that bill.",
 facts=[
 ("On December 30, Trump returned H.R. 5682 to the House without approval. The bill would direct Interior to take approximately 860 acres of federally administered land in Riverside County, California, into trust for the Pechanga Band of Indians.",["wh_pechanga_hr5682_veto_dec30","govinfo_pechanga_hr5682_enr","rollcall_dec30_vetoes"],"Signed veto message p. 1; enrolled §2(a), (f); Roll Call’s list of affected measures."),
 ("The enrolled bill prohibited class II and class III gaming on the proposed parcel and preserved existing water rights and service agreements. The veto message cited the Band’s litigation and opposition to permitting reform, along with its ability to pay and the administration’s concern about precedent.",["govinfo_pechanga_hr5682_enr","wh_pechanga_hr5682_veto_dec30"],"Enrolled §2(c)–(d); veto message rationale."),
 ],
 significance="The veto withholds one congressional route to a tribally held trust parcel, not a generalized change to tribal gaming law or an adjudication of the cited disputes.",
 goalpost="Trump presented the land as a valuable federal resource that the Band could afford and argued against a precedent for similar transfers. His reference to the Band’s existing casino is distinct from the bill’s gaming ban on the parcel.",
 maybe_therefore="Maybe the competing positions turn on public stewardship, tribal land restoration and price rather than gaming on the parcel. Therefore track the bill’s formal disposition and any separate trust or conveyance process; do not infer that the parcel changed hands.",
 evidence="Primary enrolled text and White House veto message with independent Roll Call confirmation; no transfer or override verified.",status="ordered",
 tags=["veto","tribal sovereignty","public lands"],institutions=["White House","U.S. Congress","Department of the Interior"],
 action="H.R. 5682 veto; distinguish parcel gaming prohibition from an existing casino."),
}
