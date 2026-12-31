S = {
 'som_eo':('White House','Executive order','2026-12-30','https://www.whitehouse.gov/presidential-actions/2026/12/addressing-threats-to-the-united-states-posed-by-the-situation-in-somalia/','somalia-order'),
 'som_ofac':('U.S. Treasury OFAC','Agency action','2026-12-30','https://ofac.treasury.gov/recent-actions/20261230','somalia-ofac'),
 'som_gl1':('U.S. Treasury OFAC','General license','2026-12-30','https://ofac.treasury.gov/system/files/100/somalia_gl1.pdf','somalia-license'),
 'som_wire':('Reuters','Independent reporting','2026-12-30','https://www.investing.com/news/world-news/trump-signs-order-to-end-money-transfers-to-somalia-from-us-white-house-says-5108428','somalia-reuters'),
 'cu_procl':('White House','Presidential proclamation','2026-12-30','https://www.whitehouse.gov/presidential-actions/2026/12/further-strengthening-actions-taken-to-adjust-imports-of-copper-into-the-united-states/','copper-order'),
 'cu_wh':('White House','Fact sheet','2026-12-30','https://www.whitehouse.gov/fact-sheets/2026/12/fact-sheet-president-donald-j-trump-addresses-national-security-risks-by-protecting-the-american-copper-refining-industry/','copper-fact'),
 'cu_wire':('Reuters','Independent reporting','2026-12-30','https://www.investing.com/news/forex-news/trump-signs-proclamation-imposing-15-import-duty-on-refined-copper-from-january-1-5108443','copper-reuters'),
 'cuba_notice':('White House','Presidential letter, reproduced by White House Press Pool','2026-12-29','https://bnonews.com/whpool/4axHm_OT','cuba-letter'),
 'cuba_abc':('ABC News','Independent reporting','2026-12-30','https://abcnews.com/Politics/white-house-sends-war-powers-notification-cuba-congress/story?id=139264663','cuba-abc'),
 'pow_ap':('Associated Press','Independent reporting','2026-12-31','https://apnews.com/article/bd174b4676c52a669054ea42af13f14a','ukraine-ap'),
 'pow_wire':('Reuters','Independent reporting','2026-12-31','https://www.internazionale.it/ultime-notizie-reuters/2026/12/31/russia-accuses-ukraine-violating-new-year-truce-as-700-pows-are-exchanged','ukraine-reuters'),
}

R = {
 'NAT-2026-12-27-001':{
 'title':'Trump orders Somalia transfer restrictions; OFAC licenses limited transactions',
 'dek':'The December 30 order follows the earlier proposal, with narrower exemptions and a separate Treasury license.',
 'significance':'The prohibition reaches payments to Somalia through the United States and payments by U.S. persons abroad. A transition license is not a blanket exception for new family remittances. Household effects and actual provider behavior were not measured.',
 'goalpost':'The administration says the restriction limits the risk of funds reaching al-Shabaab. Somalia urges licensed family-support channels. The published order establishes the government’s policy and rationale, not evidence that ordinary family transfers are routinely diverted.',
 'maybe_therefore':'Maybe targeted licensing can preserve legitimate transfers while reducing illicit financing. Therefore check new OFAC permissions, documented provider practices, and measured effects on households and illicit flows before judging whether the policy met either goal.',
 'evidence':'Signed December 30 order and Treasury action and general license; Reuters independently reported the order. Effective policy text is distinct from observed provider implementation.',
 'action':'Signed payment restriction and issued OFAC license; replaces earlier proposal-only status without asserting household outcomes.',
 'qualify':{1:'As of the December 27 announcement, no signed directive or implementation terms had been located. The post specified neither an effective date nor exemptions.'},
 'facts':[
 ('The December 30 executive order prohibits payments or transfers to Somalia directly or indirectly from or through the United States, or by a U.S. person wherever located, subject to exceptions and statutory or licensing authority.',('som_eo','som_wire'),'Section 2(a)–(d); Reuters opening paragraphs','ordered'),
 ('The order exempts official U.S. government business and certain authorized humanitarian or commercial activity. OFAC General License 1 authorizes transactions initiated by December 30 and commercial transactions through 12:01 a.m. EST on March 3, 2027, subject to the license’s sanctions limitations. Neither sets a general new family-remittance exemption.',('som_eo','som_ofac','som_gl1'),'Section 2(b) and General License 1(a)–(c)','implemented'),
 ]},
 'NAT-2026-12-30-006':{
 'date':'2026-12-30','tags':['tariffs','copper','Section 232'], 'institutions':['The White House','Department of Commerce','U.S. Customs and Border Protection'],
 'title':'Trump orders 15% duty on covered refined copper imports starting January 1',
 'dek':'The signed Section 232 proclamation schedules a second increase to 30% on January 1, 2028.',
 'significance':'The order adds duties on listed refined copper products, extending policy beyond the earlier treatment of copper articles and derivatives. The increase changes the customs treatment of covered entries, but does not show how much importers, refiners, or downstream buyers will ultimately pay.',
 'goalpost':'The White House says increased refining capacity and less reliance on imported refined copper are national-security objectives. The proclamation also keeps room for negotiations and specified exceptions.',
 'maybe_therefore':'Maybe a staged tariff gives U.S. refiners an incentive to expand. Therefore track actual U.S. output, imports, downstream prices, and published exemptions before attributing changes in refining capacity or supply resilience to the tariff.',
 'evidence':'Signed proclamation and White House fact sheet, independently corroborated by Reuters. Effective dates are prospective at cutoff.',
 'action':'Selected December 30 catch-up: signed refined-copper tariff proclamation and prospective two-step schedule.',
 'facts':[
 ('The December 30 proclamation sets an additional 15% duty on listed refined copper products for consumption entries or withdrawals from warehouse from January 1, 2027 at 12:01 a.m. Eastern, unless an exception applies. It schedules 30% from January 1, 2028. Neither rate was in effect at this research cutoff.',('cu_procl','cu_wire'),'Proclamation clauses (1)–(3) and Reuters lead','ordered'),
 ('The White House identifies copper alloys among covered refined products and says Commerce will propose additional inclusions for copper derivatives. The announced future proposals are not operative changes to those derivative lines.',('cu_wh',),'White House fact sheet, first section','announced'),
 ]},
 'NAT-2026-12-25-001':{
 'title':'Trump sends Congress war-powers notice after Havana strike',
 'dek':'A dated written notice invokes presidential authority; it is not retroactive authorization from Congress.',
 'significance':'The written notice moves beyond the initial public announcement and legislators’ accounts of briefings. It records the administration’s claimed authority and posture without establishing congressional approval, legal sufficiency, independent targeting verification, or intent to carry out another strike.',
 'goalpost':'Trump asserted commander-in-chief and foreign-relations authority and described the strike as limited and planned to reduce civilian casualties. The notice claims U.S. forces remained prepared to defend the naval station and embassy if Cuba escalated; those are administration descriptions, not independent findings.',
 'maybe_therefore':'Maybe the administration regards the notice as fulfilling its statutory reporting duties for a limited operation. Therefore distinguish a presidential report from congressional authorization and seek the filed response, any binding congressional action, and independent evidence on effects and subsequent operations.',
 'evidence':'Dated presidential notice as reproduced by the White House press pool and separately reported by ABC News; prior independent reporting on physical aftermath retained.',
 'action':'Adds the December 29 written War Powers Resolution notice as selected catch-up without implying authorization or a new strike.',
 'facts':[
 ('Trump sent congressional leaders a written notice dated December 29 about the December 28 attack on the La Habana Naval Shipyard. The text to Senate President pro tempore Chuck Grassley invokes the War Powers Resolution and says no U.S. ground forces took part in the strikes.',('cuba_notice','cuba_abc'),'Grassley letter, notice and operation paragraphs; ABC reporting on recipients and date','reported'),
 ('The letter asserts Article II authority and says U.S. forces remained postured to defend the Guantanamo Bay naval station and U.S. Embassy if Cuba escalated. It does not itself constitute a vote or authorization by Congress.',('cuba_notice','cuba_abc'),'Last three substantive paragraphs of the notice','reported'),
 ]},
 'NAT-2026-09-05-001':{
 'title':'Ukraine and Russia complete another 700-person exchange as truce claims diverge',
 'dek':'The December 31 tranche advanced a U.S.- and UAE-mediated exchange; it did not verify ceasefire compliance.',
 'significance':'The transfer is a measurable result distinct from earlier expectations. The competing reports of attacks make the short holiday pause an unsettled test of compliance, not evidence of an enduring ceasefire or a settlement.',
 'goalpost':'U.S. European Command said it would continue facilitating a communication and monitoring mechanism. Trump previously pointed to holiday pauses and exchanges as progress. The observed transfer supports a narrower result than those broader peace expectations.',
 'maybe_therefore':'Maybe the limited pauses and reciprocal transfers can keep negotiations moving even though violations are disputed. Therefore test the next tranche, actual reductions in attacks, and any jointly confirmed monitoring findings without presuming compliance or a permanent agreement.',
 'evidence':'AP and Reuters both reported the December 31 completed exchange based on on-record statements. Frontline allegations remain attributed and are not a verified compliance count.',
 'action':'Adds December 31 completion of 350 transfers per side and competing allegations; keeps the prior tranche and monitoring record.',
 'facts':[
 ('On December 31 Russia and Ukraine completed another transfer of 350 servicemembers each, 700 total. AP and Reuters reported named official confirmation; Reuters attributed the broader exchange to U.S. and UAE mediation. This tranche is separate from the December 30 exchange.',('pow_ap','pow_wire'),'Both reports’ opening paragraphs and identification of participants and mediators','reported'),
 ('Reuters reported that the parties accused each other of violations during the New Year pause. These were competing allegations, and no independently verified overall violation count or full compliance finding was established.',('pow_wire',),'Reuters report section on ceasefire violations','reported'),
 ]},
}
