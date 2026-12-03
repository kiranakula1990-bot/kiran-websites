/* Marvel Consultants - plan approval planner: rates and rules.
   EDIT THIS FILE when a rate or rule changes, and mirror the change in tools/planner/content.py.
   Every number has a source key (see SOURCES) and the date it was checked. Percentages are percent values
   (0.10 means 0.10%). Last full check: 3 Dec 2026. */
window.MARVEL_PLAN_RULES = {
  checked: '3 Dec 2026',

  // GBA (former BBMP) building approval fees, July 2026 notification under the GBA Act, as reported (notification text not seen).
  // Our reading: fee = rate% x max(guidance value per sq m, floor) x total built-up area in sq m.
  gba: {
    gvFloorPerSqm: 50000,
    components: [
      { id: 'inspection', label: 'Inspection fee', when: 'At sanction', res: 0.009, nonres: 0.014, src: 'gbaFee' },
      { id: 'amenities', label: 'Basic amenities and environmental impact fee (covers the 5-year licence period)', when: 'At sanction', res: 0.10, nonres: 0.25, src: 'gbaFee' },
      { id: 'plinth', label: 'Plinth certificate fee', when: 'Later, at plinth stage', res: 0.11, nonres: 0.18, src: 'gbaFee' }
    ],
    notEstimated: [
      'Any older heads still charged (licence fee, betterment, security deposit, plan copy) and service charges',
      'KTCP Section 18A cess and surcharges, where levied',
      'Water and sewer connection and pro-rata charges (BWSSB), power connection (BESCOM)',
      'Penalty or regularisation fees for deviations'
    ]
  },

  // Premium FAR in GBA: 28% of guidance value per sq m of extra floor area; extra FAR allowed by road width (premium part).
  premiumFar: { pctOfGv: 28, extraByRoad: { lt9: 0, '9to12': 0.2, '12to18': 0.4, gt18: 0.4 }, tdrNote: 'Over 18 m roads also allow 0.2 through TDR.', src: 'premFar', checked: '7 Dec 2025' },

  // Building and Other Construction Workers Welfare Cess Act, 1996: 1% of construction cost, where cost exceeds Rs 10 lakh.
  // No official deemed cost per sq ft: the planner asks for it and shows the default as an assumption.
  labourCess: { pct: 1, threshold: 1000000, defaultCostPerSqft: 2000, src: 'bocw' },

  // B Khata to A Khata conversion (GBA portal, read 3 Dec 2026): 5% of guidance value for applications from 24 Aug 2026.
  bkhata: { pct: 5, from: '24 Aug 2026', oldPct: 2, oldUntil: '23 Aug 2026', src: 'gbaBtoA' },

  // RMP-2015 Table 8 as amended by UDD/235/MNJ 2025(E), 5 Jan 2026. Buildings up to 12 m height (excluding stilt).
  setbacks: [
    { upTo: 60, front: 0.75, rear: 0, side: 0.6, oneSide: true },
    { upTo: 150, front: 0.9, rear: 0.7, side: 0.7, oneSide: true },
    { upTo: 250, front: 1.0, rear: 0.8, side: 0.8 },
    { upTo: 4000, frontPctDepth: 0.12, rearPctDepth: 0.08, sidePctWidth: 0.08 },
    { upTo: Infinity, front: 5, rear: 5, side: 5 }
  ],
  setbackSrc: 'rmpAmend',
  // RMP-2015 Table 10 (Residential Main): ground coverage by plot size, FAR by road width. Table 14 for commercial.
  coverage: [ { upTo: 360, pct: 75 }, { upTo: 1000, pct: 65 }, { upTo: 2000, pct: 60 }, { upTo: 4000, pct: 55 }, { upTo: Infinity, pct: 50 } ],
  farByRoad: { lt9: 1.75, '9to12': 1.75, '12to18': 2.25, gt18: 2.5 },
  commercial: { lt9: { far: 1.5, cov: 55 }, '9to12': { far: 1.75, cov: 50 }, '12to18': { far: 2.25, cov: 50 }, gt18: { far: 2.5, cov: 45 } },
  farSrc: 'rmp2015',
  // Height: sources disagree for small plots (12 m excluding stilt vs 15 m including stilt). Shown as "confirm".
  smallPlotHeight: { upToSqm: 250, lawFirmM: 12, newsM: 15 },
  narrowRoad: { belowM: 9, maxHeightM: 15 },
  tallBuildingM: 12,       // above this, Table 9 all-round setbacks (5 m up to 15 m height, more above)
  fireNocAboveM: 15,
  unitCaps: [ { from: 200, to: 360, units: 6 }, { from: 360, to: 750, units: 8 } ],
  apartmentsMinRoadM: 9,

  ocExempt: { maxPlotSqft: 1200, floors: ['g1', 'g2', 's3'], src: 'ocExempt', note: 'A June 2026 order reported by a law firm extends the OC exemption in GBA to plots up to 2,400 sq ft (ground + 3); we have not confirmed it yet.' },
  nambikeNakshe: { maxPlotSqft: 4000, maxUnits: 4, src: 'nn' },
  floorHeightM: 3.2,

  // Shown in the "How we estimate" note.
  uncertainties: [
    'GBA fee rates come from news reports of the July 2026 notification; we have not seen the notification itself, and older fee heads may still be charged on top.',
    'Labour cess uses the construction cost you enter; the authority may use its own figure.',
    'Sources disagree on the height limit for plots up to 250 sq m (12 m excluding stilt, or 15 m including stilt). Confirm with your architect.',
    'Panchayat, BDA, local planning authority and other town fees are not published in a form we can verify, so we do not estimate them.',
    'Premium FAR is 28% of guidance value per sq m, as reported in December 2025.'
  ],

  SOURCES: {
    gbaFee: { name: 'GBA building approval fee notification (reported 28 Jul 2026)', url: 'https://newsfirstprime.com/bengaluru/greater-bengaluru-authority-notifies-fresh-fee-structure-for-building-plan-approvals-under-gba-act-12204405' },
    premFar: { name: 'Deccan Herald: premium FAR now open in GBA (Dec 2025)', url: 'https://www.deccanherald.com/india/karnataka/bengaluru/premium-far-now-open-gba-eyes-rs-2-000-cr-annual-revenue-3822532' },
    bocw: { name: 'Building and Other Construction Workers Welfare Cess Act, 1996', url: 'https://www.indiacode.nic.in/handle/123456789/1880' },
    gbaBtoA: { name: 'GBA B to A Khata portal', url: 'https://bbmp.karnataka.gov.in/BtoAKhata/' },
    rmpAmend: { name: 'RMP-2015 Zoning Regulations as amended 5 Jan 2026', url: 'https://www.deccanherald.com/india/karnataka/karnataka-govt-eases-norms-up-to-6-flats-allowed-on-60x40-sites-3853685' },
    rmp2015: { name: 'BDA Zoning Regulations, RMP-2015', url: 'https://data-opencity.sgp1.cdn.digitaloceanspaces.com/Documents/DocumentCloud/bda-zoning-regulations-rmp2015.pdf' },
    ocExempt: { name: 'OC exemption, Section 241(7) GBA Act (Deccan Herald)', url: 'https://www.deccanherald.com/india/karnataka/bengaluru/it-s-official-no-oc-needed-for-buildings-on-plots-of-up-to-1-200-sqft-3720236' },
    nn: { name: 'Nambike Nakshe rolled out across the city (Deccan Herald)', url: 'https://www.deccanherald.com/india/karnataka/bengaluru/nambike-nakshe-rolled-out-across-city-3174333' },
    ktcp15: { name: 'KTCP Act 1961, Section 15', url: 'https://indiankanoon.org/doc/126924414/' }
  }
};
