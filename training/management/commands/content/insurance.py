"""Insurance & provider fundamentals: module notes and quizzes for three VMA Core courses
(Providers, payers & NPIs · US health insurance: who pays · Plan types, networks & referrals)."""

V = "videos/ins/"


def note(html, kind="info"):
    return f'<div class="note{" info" if kind == "info" else ""}"><div>{html}</div></div>'


def q(topic, text, options, correct, explanation):
    return dict(topic=topic, text=text, options=options, correct=correct, explanation=explanation)


def mod(file, title, summary, duration, notes):
    return dict(title=title, summary=summary, video=f"{V}{file}.mp4", poster=f"{V}{file}.jpg", duration=duration, notes=notes)


# =============================================================================== notes
N1 = """
<p class="lead">Three words come up on every call: <b>provider</b>, <b>payer</b> and <b>patient</b>. In our work we say provider and payer, not "doctor" or "insurance company."</p>
<div class="cards">
  <div class="c"><span class="tag">Provider</span><h4>Gives the care and bills for it</h4><p>A doctor, nurse practitioner or physician assistant, or the practice itself.</p></div>
  <div class="c"><span class="tag">Payer</span><h4>Pays for the care</h4><p>An insurance company or government program: Blue Cross, Aetna, UnitedHealthcare, Medicare, Medicaid.</p></div>
  <div class="c"><span class="tag">Patient</span><h4>Receives the care</h4><p>To the payer, a <b>member</b>. Medicare says <b>beneficiary</b>; Medicaid often says <b>enrollee</b>.</p></div>
</div>
<h3>One visit</h3>
<p>Maria Gonzalez (patient, member of a Blue Cross Blue Shield of Texas PPO) sees Dr. Emily Carter (provider) at Lakeview Women's Health. The practice sends a <b>claim</b> to Blue Cross Blue Shield of Texas (payer). The payer pays the practice and sends Maria an <b>EOB</b> (explanation of benefits) showing what she owes.</p>
<h3>Provider roles on a claim</h3>
<div class="tw"><table><thead><tr><th>Role</th><th>Who it is</th><th>Example</th></tr></thead><tbody>
  <tr><td><b>Rendering</b></td><td>The person who saw the patient</td><td>Emily Carter, MD</td></tr>
  <tr><td><b>Billing</b></td><td>Who gets paid, usually the practice or group</td><td>Lakeview Women's Health</td></tr>
  <tr><td><b>Referring</b></td><td>The doctor who sent the patient, often the PCP</td><td>Sara Ahmed, MD</td></tr>
  <tr><td><b>Ordering</b></td><td>Who ordered a lab or imaging</td><td>Dr. Carter orders an ultrasound</td></tr>
</tbody></table></div>
""" + note("<b>Facility vs professional:</b> in a hospital, the hospital bills for the room and equipment (facility claim) and the doctor's practice bills for the doctor's work (professional claim). Most of our work is the professional side.") + """
<h3>Payer families</h3>
<div class="chips"><span>Commercial</span><span>Medicare</span><span>Medicare Advantage</span><span>Medicaid &amp; CHIP</span><span>TRICARE</span><span>VA Community Care</span><span>Workers' comp</span><span>Auto</span><span>Self-pay</span><span>Two payers: primary + secondary</span></div>
"""

N2 = """
<p class="lead">Who the patient sees changes whether the visit gets paid. Know the provider types.</p>
<div class="tw"><table><thead><tr><th>Role</th><th>What it means</th><th>Sees patients</th><th>Diagnoses &amp; prescribes</th><th>Bills under own NPI</th></tr></thead><tbody>
  <tr><td><b>MD</b></td><td>Doctor of Medicine</td><td>Yes, any patient</td><td>Yes</td><td>Yes</td></tr>
  <tr><td><b>DO</b></td><td>Doctor of Osteopathic Medicine: same license and rights as an MD, extra training in muscles and bones</td><td>Yes, any patient</td><td>Yes</td><td>Yes</td></tr>
  <tr><td><b>NP</b></td><td>Nurse practitioner: RN with a master's or doctorate</td><td>Yes</td><td>Yes, within state law</td><td>Yes</td></tr>
  <tr><td><b>PA</b> (PA-C)</td><td>Physician assistant</td><td>Yes, always working with a physician</td><td>Yes, within state law</td><td>Yes</td></tr>
  <tr><td><b>CNM</b></td><td>Certified nurse-midwife: prenatal care, deliveries, postpartum, routine gynecology</td><td>Yes</td><td>Yes, within state law</td><td>Yes</td></tr>
  <tr><td><b>RN</b></td><td>Registered nurse: triage, education, injections</td><td>Nurse visits only, on a provider's order</td><td>No</td><td>No</td></tr>
  <tr><td><b>LPN / LVN</b></td><td>Licensed practical / vocational nurse ("LVN" in Texas and California)</td><td>No</td><td>No</td><td>No</td></tr>
  <tr><td><b>MA</b></td><td>Medical assistant: rooming, vitals, chart updates; usually not licensed</td><td>No</td><td>No</td><td>No</td></tr>
</tbody></table></div>
<ul>
  <li><b>State law decides NP scope.</b> NPs practice on their own in 27 states + D.C. (for example Nevada and New York). In others (for example Texas, Florida, North Carolina, Kentucky) they need a written agreement with a physician.</li>
  <li>MDs and DOs are called "Doctor." Don't introduce an NP or PA as "Doctor": "You'll be seeing Jordan Smith, our nurse practitioner, who works with Dr. Carter."</li>
  <li>You, the VMA, never give medical advice. Clinical questions go to the nurse or provider.</li>
</ul>
<h3>Before you book a provider, check</h3>
<ol class="steps">
  <li><span><b>Visit-type rules:</b> many practices book new patients, new OB visits or surgery consults with the physician only.</span></li>
  <li><span><b>Network:</b> every provider must be credentialed with the patient's payer. A new NP may not be in network yet.</span></li>
  <li><span><b>The patient's choice:</b> if they ask for a doctor, offer the physician's next opening.</span></li>
  <li><span><b>Payment:</b> Medicare pays an NP or PA 85% of the physician rate under their own NPI. The billing team handles the rules.</span></li>
</ol>
"""

N3 = """
<p class="lead">Every provider who bills insurance has an <b>NPI</b> (National Provider Identifier): <b>10 digits</b>, issued free by CMS through <b>NPPES</b>, never changes, and public in the NPPES NPI Registry. It's an ID, not a license, and it doesn't prove network status.</p>
<div class="cards">
  <div class="c"><span class="tag">Type 1 · Individual</span><h4>One per person, for life</h4><p>Every MD, DO, NP, PA and CNM. Examples (training numbers): Emily Carter, MD · 1234567893; Jordan Smith, NP · 1112223338.</p></div>
  <div class="c"><span class="tag">Type 2 · Organization</span><h4>Practice, group, clinic, hospital, lab</h4><p>Example (training number): Lakeview Women's Health, PLLC · 1987654328. A group can have more than one.</p></div>
</div>
""" + note("You can't tell the type from the number: both types start with 1 or 2. Check the type in the NPI Registry.") + """
<h3>On the professional claim (CMS-1500)</h3>
<ul>
  <li><b>Box 17 / 17b:</b> referring provider and their Type 1 NPI.</li>
  <li><b>Box 24J:</b> rendering provider's Type 1 NPI (who saw the patient).</li>
  <li><b>Box 25:</b> the practice's Federal Tax ID (EIN).</li>
  <li><b>Box 33 / 33a:</b> billing provider and its Type 2 NPI (who gets paid). A solo doctor without a group may use a Type 1 NPI for both.</li>
</ul>
<h3>Tax ID and taxonomy</h3>
<ul>
  <li><b>TIN / EIN:</b> 9 digits from the IRS (for example 12-3456789). Payers pay the Tax ID, and contracts are signed with it.</li>
  <li><b>Taxonomy code:</b> the provider's specialty, for example <b>207V00000X</b> = Obstetrics &amp; Gynecology. A wrong taxonomy can cause denials.</li>
</ul>
<h3>Credentialing: how a provider gets in network</h3>
<ol class="steps">
  <li><span><b>CAQH profile:</b> licenses, board certification, malpractice insurance, work history. Re-attest every 120 days.</span></li>
  <li><span><b>Apply to each payer, for each provider.</b> In network with Aetna says nothing about Cigna.</span></li>
  <li><span><b>Payer review:</b> often 2 to 4 months.</span></li>
  <li><span><b>Approved with an effective date.</b> Before that date the provider is out of network and claims deny. Re-credentialing about every 3 years.</span></li>
</ol>
""" + note("Know the practice's payer list (who is in network with which payers, from what date). Ask before booking a new provider's patients. Never guess network status. Keep the NPI and Tax ID handy for payer calls.", "warn")

N4 = """
<p class="lead">Every insurance call starts with the card. Always get the <b>front and the back</b>.</p>
<div class="dd">
  <div class="do"><h4>Front</h4><ul>
    <li><b>Member name</b>: must match the legal name exactly</li>
    <li><b>Member ID</b>: on Blue Cross Blue Shield cards, the first 3 letters (the <b>prefix</b>) show the member's Blue plan</li>
    <li><b>Group number</b>: the employer's plan</li>
    <li><b>Plan name and type</b> (PPO, HMO…) and network name</li>
    <li><b>Copays</b>: helpful, but confirm them; cards go out of date</li></ul></div>
  <div class="do"><h4>Back</h4><ul>
    <li><b>Provider phone</b> for eligibility, benefits and claims (not the member line)</li>
    <li><b>Pre-certification</b> / prior authorization phone</li>
    <li><b>Electronic payer ID</b> and paper claims address</li>
    <li>Separate <b>pharmacy benefit</b> company, if any</li></ul></div>
</div>
<p>If the subscriber isn't the patient, get the subscriber's <b>name, date of birth and relationship</b> (for example, Maria is a dependent on her husband's plan).</p>
<h3>Where commercial plans come from</h3>
<ul>
  <li><b>Employer group plan</b>: most people. Often changes on January 1 or with a new job.</li>
  <li><b>Individual / Marketplace</b>: bought on HealthCare.gov or a state marketplace (Ambetter, Oscar, Blue Cross marketplace plans).</li>
  <li><b>COBRA</b>: keeps the employer plan after leaving a job; the person pays the full premium.</li>
</ul>
""" + note("<b>Marketplace grace period:</b> members with a premium subsidy who stop paying get 3 months. Month 1 claims are paid; months 2 and 3 are held and denied if the premium isn't paid. Note it and tell the office.", "warn") + """
<h3>Fully insured vs self-funded</h3>
<p><b>Fully insured:</b> the insurance company takes the risk and pays claims. <b>Self-funded:</b> the employer pays claims and a <b>TPA</b> runs the plan (UMR is part of UnitedHealthcare; Meritain Health is part of Aetna). A self-funded plan has its own benefits, phone number and claims address, so always verify with the phone number and payer ID on the card.</p>
<h3>The big commercial payers</h3>
<ul>
  <li><b>Blue Cross Blue Shield</b>: about 33 independent companies by state or region (Blue Cross Blue Shield of Texas, Florida Blue, Blue Cross NC, Anthem in Kentucky and Nevada).</li>
  <li><b>UnitedHealthcare</b>: the largest; employer, individual, Medicare Advantage and Medicaid plans.</li>
  <li><b>Aetna</b> (CVS Health) · <b>Cigna</b> (mostly employer plans) · <b>Humana</b> (now mostly Medicare Advantage).</li>
</ul>
"""

N5 = """
<p class="lead">Medicare is federal health insurance run by <b>CMS</b>, for people <b>65+</b>, people under 65 after <b>24 months of disability benefits</b>, and people with <b>ESRD</b> (permanent kidney failure) or <b>ALS</b>.</p>
<div class="tw"><table><thead><tr><th>Part</th><th>Covers</th></tr></thead><tbody>
  <tr><td><b>A</b></td><td>Inpatient hospital, skilled nursing, hospice</td></tr>
  <tr><td><b>B</b></td><td>Doctor visits, outpatient care, labs, preventive care: what we bill most</td></tr>
  <tr><td><b>C</b></td><td>Medicare Advantage: private plans that replace A and B (Humana, UnitedHealthcare, Aetna, Wellcare)</td></tr>
  <tr><td><b>D</b></td><td>Prescription drugs, through private drug plans</td></tr>
</tbody></table></div>
<p>Original Medicare claims go to the regional <b>MAC</b> (Medicare Administrative Contractor): Texas → Novitas Solutions · Nevada → Noridian · Kentucky → CGS · Florida → First Coast · North Carolina → Palmetto GBA.</p>
<h3>The red, white and blue card</h3>
<p>Shows the <b>MBI</b> (Medicare Beneficiary Identifier, 11 letters and numbers, for example the CMS sample <b>1EG4-TE5-MK73</b>) and the Part A and Part B start dates. No group number, no copays. Many Advantage members still carry it, so always ask: <b>"Do you have a Medicare Advantage plan, or any other card?"</b></p>
<h3>What Original Medicare patients pay</h3>
<p>A yearly Part B deductible, then <b>20% coinsurance</b>. Example: visit allowed at $150, deductible met → Medicare pays $120, patient owes $30 (or the supplement pays it). Original Medicare has <b>no out-of-pocket maximum</b>.</p>
<div class="dd">
  <div class="do"><h4>Medicare Advantage</h4><ul><li><b>Replaces</b> Original Medicare: bill the plan</li><li>HMO or PPO networks; may need referrals and authorizations</li><li>Copays and an out-of-pocket maximum</li></ul></div>
  <div class="do"><h4>Medicare Supplement (Medigap)</h4><ul><li><b>Works with</b> Original Medicare: bill Medicare first</li><li>Pays second (Plan G, Plan N…); claims often cross over automatically</li><li>No network</li></ul></div>
</div>
""" + note("Company card (Humana, AARP, Aetna) plus the Medicare card? Check eligibility: it could be an Advantage plan, a supplement or a drug plan. Billing Original Medicare for an Advantage member is a top front-desk denial.", "warn") + """
<h3>When Medicare pays second</h3>
<ul>
  <li>65+ and still working (or covered by a working spouse) where the employer has <b>20+ employees</b> → employer plan first, Medicare second.</li>
  <li>Retired with retiree coverage → Medicare first.</li>
  <li>Medicare + Medicaid (dual eligible) → Medicare first, Medicaid last.</li>
  <li>Military retiree → Medicare first, <b>TRICARE For Life</b> second.</li>
  <li><b>QMB</b> (Qualified Medicare Beneficiary) patients can't be billed for Medicare deductibles, coinsurance or copays.</li>
</ul>
"""

N6 = """
<p class="lead">Medicaid is paid for by each state and the federal government, but <b>every state runs its own program</b>: its own name, eligibility, covered services, payers and forms. Never assume one state's rules apply to another.</p>
<div class="tw"><table><thead><tr><th>State</th><th>Medicaid</th><th>CHIP (children)</th></tr></thead><tbody>
  <tr><td>Texas</td><td>STAR, STAR+PLUS, STAR Kids, STAR Health</td><td>Texas CHIP · CHIP Perinatal</td></tr>
  <tr><td>California</td><td>Medi-Cal</td><td></td></tr>
  <tr><td>Florida</td><td>Statewide Medicaid Managed Care</td><td>Florida KidCare</td></tr>
  <tr><td>Nevada</td><td>Nevada Medicaid</td><td>Nevada Check Up</td></tr>
  <tr><td>Kentucky</td><td>Kentucky Medicaid</td><td>KCHIP</td></tr>
  <tr><td>North Carolina</td><td>NC Medicaid Managed Care</td><td></td></tr>
  <tr><td>Tennessee · Arizona · Massachusetts · Washington</td><td>TennCare · AHCCCS ("access") · MassHealth · Apple Health</td><td></td></tr>
  <tr><td>New York · Georgia</td><td>NY Medicaid · Georgia Medicaid</td><td>Child Health Plus · PeachCare for Kids</td></tr>
</tbody></table></div>
<h3>Managed care</h3>
<p>Most members are in a <b>managed care organization (MCO)</b>, a private plan the state pays. Verify and bill the plan. Examples: Texas: Superior HealthPlan, Molina, UnitedHealthcare Community Plan · Kentucky: Humana Healthy Horizons, Passport by Molina, WellCare · Nevada: Anthem, Molina. The rest is <b>fee-for-service</b> ("traditional"), paid by the state directly. A member may carry the state card (like the <b>Your Texas Benefits</b> card) and a plan card; eligibility shows which plan to bill.</p>
<h3>Rules to check every time</h3>
<ol class="steps">
  <li><span><b>Verify every visit</b>: eligibility can change month to month.</span></li>
  <li><span>Our provider must be <b>enrolled in that state's Medicaid</b> and <b>contracted with the patient's plan</b>.</span></li>
  <li><span><b>Out-of-state Medicaid</b> usually won't pay for routine care unless our provider is enrolled in that state.</span></li>
  <li><span>Check the <b>assigned PCP</b> on the card.</span></li>
  <li><span><b>Payer of last resort</b>: bill other insurance first.</span></li>
  <li><span><b>No balance billing</b>: patients can't be charged for covered services beyond the state's small copays.</span></li>
</ol>
<h3>Pregnancy and Medicaid</h3>
<ul>
  <li>Many women qualify only while pregnant (higher income limits).</li>
  <li>Coverage can start fast and can often be backdated. If a pregnant patient says she applied, note it; billing may hold claims.</li>
  <li>Every state except Arkansas now covers mothers for <b>12 months postpartum</b>.</li>
  <li>Texas <b>CHIP Perinatal</b> covers prenatal care for the unborn child when the mother doesn't qualify for Medicaid.</li>
</ul>
"""

N7 = """
<div class="tw"><table><thead><tr><th>Payer</th><th>Key rules</th><th>Collect</th></tr></thead><tbody>
  <tr><td><b>TRICARE</b></td><td><b>Prime</b> works like an HMO (primary care manager, referrals); <b>Select</b> like a PPO; <b>TRICARE For Life</b>: Medicare first, TRICARE second. East region: Humana Military; West: TriWest Healthcare Alliance (since Jan 1, 2025). Pays after any other health insurance except Medicaid.</td><td>Sponsor's details, plan, referral for Prime</td></tr>
  <tr><td><b>VA Community Care</b></td><td>Only with a VA referral and <b>authorization number</b>. Schedule within the approved services and dates. A VA card alone authorizes nothing.</td><td>Referral and authorization</td></tr>
  <tr><td><b>Workers' comp</b></td><td>Bill the workers' comp carrier, never the health plan. Patient usually owes nothing for an approved claim. Each state runs its own system. In Texas many employers can opt out; ask the office.</td><td>Claim #, date of injury, employer, carrier and adjuster, body part</td></tr>
  <tr><td><b>Auto accident</b></td><td>In no-fault states like Florida, the patient's own car insurance (<b>PIP</b>) pays first. Elsewhere the at-fault driver's insurer or the health plan may pay. Flag every accident visit.</td><td>Accident date, insurer, claim #, adjuster, attorney</td></tr>
  <tr><td><b>Self-pay</b></td><td>Uninsured and self-pay patients have the right to a <b>Good Faith Estimate</b> (No Surprises Act) when they schedule ahead or ask. Follow the practice's self-pay prices. Insured patients can pay in full and ask that the visit not be billed to their plan.</td><td>Estimate, payment per policy</td></tr>
</tbody></table></div>
""" + note("If a self-pay patient might qualify for Medicaid or a Marketplace plan, tell the office. It could really help the patient.")

N8 = """
<div class="tw"><table><thead><tr><th>Plan</th><th>PCP required?</th><th>Referral for a specialist?</th><th>Out-of-network covered?</th></tr></thead><tbody>
  <tr><td><b>HMO</b> · Health Maintenance Organization</td><td>Yes</td><td>Yes</td><td>No (emergencies only)</td></tr>
  <tr><td><b>POS</b> · Point of Service</td><td>Yes</td><td>Yes</td><td>Yes, at a higher cost</td></tr>
  <tr><td><b>EPO</b> · Exclusive Provider Organization</td><td>Usually no</td><td>Sometimes</td><td>No (emergencies only)</td></tr>
  <tr><td><b>PPO</b> · Preferred Provider Organization</td><td>No</td><td>No</td><td>Yes, at a higher cost</td></tr>
</tbody></table></div>
<h3>Plan names don't always say the type</h3>
<ul>
  <li><b>Blue Essentials</b> (Blue Cross Blue Shield of Texas): HMO, referral from the PCP.</li>
  <li><b>Choice Plus</b> (UnitedHealthcare): PPO-style with out-of-network benefits, usually no referrals.</li>
  <li><b>Open Access Plus</b> (Cigna): in-network specialists without referrals.</li>
  <li><b>Humana Gold Plus</b>: Medicare Advantage HMO, often needs referrals.</li>
</ul>
""" + note("Same company, different rules. Always check the plan type in the eligibility response.") + """
<h3>High-deductible plans (HDHP)</h3>
<p>Any plan type with a large deductible, often with an <b>HSA</b> (health savings account card, used like a debit card). Example: Priya's deductible is $3,500 and she has paid $0; a sick visit allowed at $180 → Priya pays all $180, plan pays $0. Preventive care is usually covered in full even before the deductible.</p>
<div class="scen">
  <div><div class="q">HMO patient wants Dr. Carter, our OB/GYN, for her annual exam.</div><div class="a"><b>Right move:</b> most plans allow an in-network OB/GYN without a PCP referral. Verify network status, then book.</div></div>
  <div><div class="q">HMO patient wants our cardiologist.</div><div class="a"><b>Right move:</b> get the PCP's name and confirm a valid referral (visits and dates) is on file before the visit.</div></div>
</div>
"""

N9 = """
<p class="lead"><b>In network</b> = the provider signed a contract with the payer and accepts its rates (the <b>allowed amount</b>). The difference between the charge and the allowed amount is a <b>write-off</b> (contractual adjustment). In network, the patient never pays it.</p>
<div class="tw"><table><thead><tr><th>Example</th><th>Charge</th><th>Allowed</th><th>Plan pays</th><th>Patient owes</th><th>Write-off</th></tr></thead><tbody>
  <tr><td><b>1 · In network</b>: Maria, Blue Cross PPO, $30 copay</td><td class="num">$250</td><td class="num">$120</td><td class="num">$90</td><td class="num">$30</td><td class="num">$130</td></tr>
  <tr><td><b>2 · Out of network, PPO</b>: Ahmed, Cigna PPO, OON deductible met, 40% coinsurance</td><td class="num">$250</td><td class="num">$100 (OON)</td><td class="num">$60</td><td class="num">up to $190</td><td class="num">none</td></tr>
  <tr><td><b>2b</b>: same, OON deductible <b>not</b> met</td><td class="num">$250</td><td class="num">$100</td><td class="num">$0</td><td class="num">$250</td><td class="num">none</td></tr>
  <tr><td><b>3 · Out of network, HMO/EPO</b>: routine visit</td><td class="num">$250</td><td class="num">—</td><td class="num">$0</td><td class="num">$250</td><td class="num">none</td></tr>
</tbody></table></div>
<p>Emergencies are covered even out of network, and the <b>No Surprises Act</b> protects patients from surprise bills from out-of-network doctors at in-network hospitals.</p>
<h3>Network traps</h3>
<ul>
  <li><b>The plan:</b> in network with Aetna's employer PPO isn't in network with Aetna Medicare Advantage. Networks are per plan.</li>
  <li><b>The provider:</b> the practice is in network, but a new NP isn't approved yet.</li>
  <li><b>The Medicaid plan:</b> contracted with Superior HealthPlan doesn't cover a Molina member.</li>
  <li><b>Location or date:</b> in network at one address, or only from an effective date.</li>
</ul>
<h3>How to check</h3>
<p>Practice payer list → payer portal or eligibility (by NPI and Tax ID) → still unsure, call the payer and note the rep's name and reference number → write the result in the appointment note.</p>
<p class="script"><b>You:</b> "Thank you for waiting, Mr. Ahmed. I checked, and Dr. Carter is not in network with your Cigna plan. Your plan may pay less, or nothing, and you could owe more. Would you like to check your out-of-network benefits with Cigna, use our self-pay rate, or would you like help finding an in-network provider?"</p>
""" + note("Never promise coverage. Note what you told the patient and what they chose.", "warn")

N10 = """
<div class="cards">
  <div class="c"><span class="tag">Referral</span><h4>From the PCP</h4><p>For a specialist visit. HMO, POS, TRICARE Prime and many Medicaid and Medicare Advantage plans. Has a number of visits and a date range, for example 3 visits, 11/01/2026–04/30/2027.</p></div>
  <div class="c"><span class="tag">Prior authorization</span><h4>From the payer</h4><p>Before surgery, MRI or CT, some procedures and drugs. Has an authorization number, approved services and dates, for example a laparoscopic hysterectomy approved 12/03/2026–01/31/2027.</p></div>
</div>
""" + note("A patient may need both. Write the numbers and dates in the appointment note. Outside the dates or out of visits, it won't be paid.", "warn") + """
<h3>Coordination of benefits (COB)</h3>
<p>The <b>primary</b> pays first up to its limits; the <b>secondary</b> looks at what's left using the primary's EOB; the patient owes the rest. If the payer's COB record is out of date, the claim is denied.</p>
<div class="tw"><table><thead><tr><th>Situation</th><th>Primary</th><th>Secondary</th></tr></thead><tbody>
  <tr><td>Own employer plan + spouse's plan</td><td>Own plan</td><td>Spouse's plan</td></tr>
  <tr><td>Child on both parents' plans (Mom born Feb 10, Dad born Sept 2)</td><td>Mom's plan: <b>birthday rule</b> (month and day only)</td><td>Dad's plan</td></tr>
  <tr><td>Divorced parents</td><td>Per court order; if none, usually the custodial parent's</td><td>The other parent's</td></tr>
  <tr><td>Commercial + Medicaid</td><td>Commercial</td><td>Medicaid (always last)</td></tr>
  <tr><td>Age 66, working, employer has 50 employees, + Medicare</td><td>Employer plan</td><td>Medicare</td></tr>
  <tr><td>Medicare + Medicaid</td><td>Medicare</td><td>Medicaid</td></tr>
  <tr><td>TRICARE + employer plan</td><td>Employer plan</td><td>TRICARE</td></tr>
</tbody></table></div>
<p><b>Example:</b> allowed $150 at Aetna (primary), deductible met, 20% coinsurance → Aetna pays $120, Maria's share $30 → Blue Cross (secondary) may pay some or all of the $30 → Maria owes what's left.</p>
<h3>What you do</h3>
<ol class="steps">
  <li><span>Ask every patient: <b>"Do you have any other insurance?"</b></span></li>
  <li><span>Enter both plans in the right order, each with the subscriber's name and date of birth.</span></li>
  <li><span>Check eligibility on both. Watch for "COB update needed" or "other coverage on file."</span></li>
  <li><span>If the payer's COB is wrong, the patient usually must call the member number on their card to fix it.</span></li>
  <li><span>Write it all in the appointment note.</span></li>
</ol>
"""

# =============================================================================== quizzes
Q_PROVIDERS = [
    q("Provider vs payer", "In our work, what do we call the insurance company or government program that pays for care?",
      ["The provider", "The payer", "The guarantor", "The rendering party"], 1,
      "Payer = whoever pays (Blue Cross, Aetna, Medicare, Medicaid). Provider = whoever gives the care and bills for it."),
    q("Provider vs payer", "Dr. Carter sees Maria at Lakeview Women's Health. On the claim, who is the rendering provider?",
      ["Lakeview Women's Health", "Blue Cross Blue Shield of Texas", "Dr. Carter", "Maria"], 2,
      "The rendering provider is the person who actually saw the patient. The practice is the billing provider."),
    q("Provider vs payer", "What's the difference between a facility claim and a professional claim?",
      ["The facility claim is for the doctor's work in the hospital; the professional claim is for office visits", "The facility claim is for the hospital's room and equipment; the professional claim is for the doctor's work", "The professional claim is for surgeries and procedures; the facility claim is for every other kind of visit", "There's no real difference: both go to the same payer, so the practice only needs to send one of them"], 1,
      "Most of our work is the professional side."),
    q("Provider types", "What is a DO?",
      ["A Doctor of Optometry, who checks vision and prescribes glasses and contact lenses", "A Doctor of Osteopathic Medicine, a fully licensed physician like an MD", "A nurse with a doctorate degree who works under a physician's supervision", "A doctor licensed only for muscle and bone treatment, who can't prescribe drugs"], 1,
      "DOs have the same license and rights as MDs, plus extra training in the muscles and bones."),
    q("Provider types", "Which of these can see patients for a visit and bill insurance under their own NPI?",
      ["Registered nurse (RN)", "Medical assistant (MA)", "Nurse practitioner (NP)", "Licensed vocational nurse (LVN)"], 2,
      "NPs, PAs, CNMs, MDs and DOs bill under their own NPI. RNs, LPNs/LVNs and MAs don't."),
    q("Provider types", "Which statement about a physician assistant (PA) is correct?",
      ["A PA always works with a physician", "A PA can't see patients", "A PA is called “Doctor”", "A PA is the same as a medical assistant"], 0,
      "PAs see patients, diagnose and prescribe within state law, always working with a physician."),
    q("Provider types", "A caller asks a clinical question about her symptoms. What do you do?",
      ["Give general advice, since you've heard the same question many times", "Route it to the nurse or the provider", "Look it up on a trusted medical website and read her the answer", "Tell her to wait and ask the doctor at her next visit"], 1,
      "VMAs never give medical advice."),
    q("Provider types", "Jordan Smith, NP, joined last month. Her UnitedHealthcare credentialing is pending. A UnitedHealthcare patient wants her opening tomorrow. What do you do?",
      ["Book Jordan, since the practice is already in network with UnitedHealthcare", "Offer Dr. Carter or another in-network provider instead", "Book Jordan and ask billing to send the claim under Dr. Carter's NPI", "Book Jordan; the credentialing will be finished before the claim is sent"], 1,
      "Until UnitedHealthcare approves her, Jordan is out of network and the claim would deny."),
    q("NPI", "A Type 1 NPI belongs to…",
      ["An organization such as a clinic, group or hospital", "An individual person, such as a doctor or NP", "The practice's billing company, for sending claims", "Each office location where the doctor sees patients"], 1,
      "Type 2 belongs to an organization: practice, group, clinic, hospital or lab."),
    q("NPI", "How can you tell whether an NPI is Type 1 or Type 2?",
      ["Type 1 numbers start with 1, Type 2 with 2", "Look it up in the NPPES NPI Registry", "Type 2 numbers have 11 digits", "Ask the patient"], 1,
      "Both types start with 1 or 2, so the number itself doesn't tell you."),
    q("NPI", "On a CMS-1500 claim, where does the practice's Type 2 NPI go?",
      ["Box 24J, with the rendering provider", "Box 17b, with the referring provider", "Box 33a, with the billing provider", "Box 25, with the practice's federal Tax ID"], 2,
      "24J is the rendering provider (Type 1); 25 is the Tax ID; 17b is the referring provider."),
    q("Credentialing", "Dr. Carter's Cigna credentialing was approved with an effective date of December 1. A Cigna patient was seen November 20. What happens?",
      ["The claim pays as in network, because the approval came before the claim was sent to Cigna", "The visit was before the effective date, so Dr. Carter was out of network and the claim may deny", "Cigna backdates every approval to the date the application was received, so the visit is covered", "Nothing changes; the practice's Tax ID is in network, so every doctor in it is covered too"], 1,
      "A provider is in network only from the effective date."),
]

Q_INSURANCE = [
    q("The card", "Which phone number on the back of the card should you use to check benefits?",
      ["The member services line", "The provider line", "The pharmacy line", "Any number on the card"], 1,
      "Use the provider line for eligibility, benefits and claims."),
    q("The card", "The card shows the husband as the subscriber and Maria is the patient. What do you collect?",
      ["Only the husband's phone number and employer, in case the plan needs to reach him", "The subscriber's name, date of birth and relationship to the patient", "The husband's Social Security number and his employer's address", "Nothing extra: the member ID on the card covers everyone on the policy, so it's enough"], 1,
      "Maria is a dependent on her husband's plan."),
    q("Commercial", "A Marketplace patient with a premium subsidy is in month 2 of a grace period. What can happen to her claims?",
      ["They're paid as usual, because the subsidy covers the grace period", "They're held, and denied if the premium isn't paid", "They're denied right away, and can never be resubmitted", "They're paid at half the allowed amount until the premium is paid"], 1,
      "Month 1 claims are paid; months 2 and 3 are held. Note it and tell the office."),
    q("Commercial", "A card shows a big network logo, but the plan is administered by UMR. What does that tell you?",
      ["It's the network's own fully insured plan, so use the network's phone number and address", "It's likely a self-funded employer plan with its own benefits, phone number and claims address", "It's a Medicare Advantage plan that uses the network's providers but its own card", "It's a discount card, not real insurance, so the patient should be treated as self-pay"], 1,
      "UMR is UnitedHealthcare's TPA. Always verify using the phone number and payer ID on the card."),
    q("Medicare", "Which Medicare part does a doctor's office bill most?",
      ["Part A", "Part B", "Part D", "None"], 1,
      "Part B covers doctor visits and outpatient care."),
    q("Medicare", "A patient shows a Humana card and the red, white and blue Medicare card. What do you do?",
      ["Bill Original Medicare first, because the red, white and blue card is primary", "Check eligibility: if Humana is a Medicare Advantage plan, bill Humana", "Bill both at the same time and let them sort out who pays first", "Ask the patient which card they'd like us to bill for today's visit"], 1,
      "The Humana card could be an Advantage plan, a supplement or a drug plan. Billing Medicare for an Advantage member is a top denial."),
    q("Medicare", "Original Medicare, deductible met, visit allowed at $150. What does the patient owe (no supplement)?",
      ["$0", "$15", "$30", "$150"], 2,
      "Medicare pays 80% ($120); the patient owes 20% ($30)."),
    q("Medicare", "A 67-year-old still works for a company with 200 employees and has its health plan plus Medicare. Who pays first?",
      ["Medicare", "The employer plan", "Medicaid", "Whichever is cheaper"], 1,
      "Employer with 20+ employees pays first for a working patient 65 or older."),
    q("Medicare", "Eligibility shows the patient is a QMB. What does that mean for billing?",
      ["Medicare won't pay for the visit, so the patient owes the full allowed amount", "The patient can't be billed for Medicare deductibles, coinsurance or copays", "The patient pays only the copay; the deductible and coinsurance are waived by Medicare", "The patient has Medicare Part D only, so office visits aren't covered"], 1,
      "QMB = Qualified Medicare Beneficiary. Note it for the billing team."),
    q("Medicaid", "Which statement about Medicaid is true?",
      ["It's the same program in every state, with the same rules and the same name", "Each state runs its own program with its own name, rules and payers", "It's run only by the federal government, through the Medicare contractors", "It always pays first, before any other insurance the patient may have"], 1,
      "For example: STAR in Texas, Medi-Cal in California, TennCare in Tennessee."),
    q("Medicaid", "A patient in Texas says she has “STAR.” What kind of coverage is that?",
      ["A Texas commercial HMO plan", "A Medicare Advantage plan in Texas", "Texas Medicaid managed care", "TRICARE for Texas military families"], 2,
      "STAR, STAR+PLUS, STAR Kids and STAR Health are Texas Medicaid programs."),
    q("Medicaid", "A patient has an employer plan and Medicaid. Who is billed first?",
      ["Medicaid, as the state plan", "The employer plan", "Whichever the patient prefers", "Both at once"], 1,
      "Medicaid is the payer of last resort."),
    q("Other payers", "A veteran wants to use VA benefits for a visit. What do you need first?",
      ["Only the VA health card, scanned into the chart", "A VA referral with an authorization number", "The veteran's DD-214 discharge papers", "A copy of the veteran's most recent VA visit note"], 1,
      "No authorization, no payment."),
    q("Other payers", "A patient hurt her wrist at work. Who do you bill?",
      ["Her health plan first, then workers' comp if the plan denies it", "The workers' compensation carrier, with the claim number", "Medicaid, since work injuries are a state program", "The patient, who then sends the bill to her employer herself"], 1,
      "Health plans deny work injuries. Collect the claim number, date of injury, employer and adjuster."),
]

Q_PLANS = [
    q("Plan types", "Which plan type covers in-network care only, needs a PCP, and needs referrals for specialists?",
      ["PPO", "HMO", "POS", "Original Medicare"], 1,
      "HMO: in network only (except emergencies), PCP and referrals."),
    q("Plan types", "Which plan type covers out-of-network care at a higher cost and needs no referrals?",
      ["HMO", "EPO", "PPO", "TRICARE Prime"], 2,
      "PPO gives the most freedom."),
    q("Plan types", "A card says “Blue Essentials” from Blue Cross Blue Shield of Texas. What should you check?",
      ["It's a PPO, so the patient can see any specialist without a referral", "It's an HMO: check for a PCP referral before a specialist visit", "It's a Texas Medicaid plan, so check STAR eligibility in the state portal instead", "It's a Medicare supplement, so bill Original Medicare first"], 1,
      "Plan names don't always say HMO or PPO. Check the plan type in eligibility."),
    q("HDHP", "Priya's HDHP deductible is $3,500 and she has paid $0. A sick visit is allowed at $180. Who pays?",
      ["The plan pays the $180, since sick visits aren't subject to the deductible", "Priya pays $180, which counts toward her deductible", "Priya pays 20% ($36) and the plan pays the other 80% ($144)", "The plan pays $180 now and bills Priya later for her deductible"], 1,
      "Until the deductible is met, the patient pays the full allowed amount (preventive care is usually covered in full)."),
    q("Networks", "What is a write-off (contractual adjustment)?",
      ["The part of the allowed amount the patient owes after insurance pays, like coinsurance", "The difference between the charge and the allowed amount, which an in-network patient never pays", "A late fee added when the patient doesn't pay the bill within 30 days of the statement", "The copay the patient pays at check-in, subtracted from what the plan pays the practice"], 1,
      "In network, the practice writes it off."),
    q("Networks", "In network: charge $250, allowed $120, copay $30. What does the plan pay?",
      ["$250", "$120", "$90", "$30"], 2,
      "Allowed $120 − copay $30 = $90. The remaining $130 is written off."),
    q("Networks", "Out of network, Cigna PPO: charge $250, out-of-network allowed $100, deductible met, plan pays 60%. What may the patient owe?",
      ["$40", "$100", "$190", "$0"], 2,
      "Cigna pays $60. With no contract there's no write-off, so the patient may owe $250 − $60 = $190."),
    q("Networks", "Dr. Carter is in network with Aetna's employer PPO. Is she automatically in network with Aetna Medicare Advantage?",
      ["Yes, Aetna contracts once for all of its plans", "No, networks are per plan, not per company", "Yes, as long as the patient is an existing patient", "No, unless the Medicare plan is a PPO as well"], 1,
      "Check network status for the patient's specific plan."),
    q("Networks", "The provider is out of network with the patient's plan. What do you say?",
      ["Tell the patient the plan will still pay, just a little less, and book the visit as usual", "Explain the plan may pay less or nothing and offer: check OON benefits, self-pay rate, or an in-network provider", "Book the visit without mentioning it, since the billing team will sort out the network question after the claim is sent", "Tell the patient we can't see them and end the call, since out-of-network visits aren't allowed at all"], 1,
      "Never promise coverage, and note what the patient chose."),
    q("Referrals & auths", "What's the difference between a referral and a prior authorization?",
      ["They're the same approval, so once the PCP sends a referral no prior authorization is ever needed", "A referral comes from the PCP for a specialist; a prior authorization comes from the payer before certain services", "A referral comes from the payer before certain services; a prior authorization comes from the PCP for a specialist", "Only Medicare plans use referrals; commercial plans use prior authorizations for everything instead"], 1,
      "A patient may need both. Write numbers and dates in the appointment note."),
    q("COB", "A child is on both parents' plans. Mom was born March 3, 1990 and Dad was born January 20, 1985. Under the birthday rule, which plan is primary?",
      ["Mom's, because she's the younger of the two parents", "Dad's, because January comes before March", "The plan with the lower deductible, since it saves the family money", "Mom's, because the mother's plan always pays first for a child"], 1,
      "Only the month and day count, not the year."),
    q("COB", "Eligibility shows “COB update needed.” Who usually has to fix it with the payer?",
      ["The billing team, by correcting the claim and sending it again", "The patient, by calling the member number on their card", "The front desk, by updating the insurance order in the chart", "Nobody; the payer fixes it on its own"], 1,
      "Payers usually need the member to confirm other coverage."),
]

# video lengths in seconds
DUR = {
    "ins-01-provider-vs-payer": 184.267,
    "ins-02-provider-types": 294.033,
    "ins-03-npi-credentialing": 226.6,
    "ins-04-card-commercial": 215.433,
    "ins-05-medicare": 255.933,
    "ins-06-medicaid-chip": 261.8,
    "ins-07-other-payers": 205.6,
    "ins-08-plan-types": 187.467,
    "ins-09-in-vs-out-of-network": 226.9,
    "ins-10-referrals-auth-cob": 242.133,
}
