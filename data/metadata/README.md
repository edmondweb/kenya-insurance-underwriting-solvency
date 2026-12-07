# Data specification

Populate source_registry.csv with one record per report edition; retain revised editions separately. Record exact report URLs and local SHA-256 hashes. Do not insert unverified observations.

Underwriting template grain: source edition × entity × insurance class × reporting period × period basis × accounting basis. Entity level is industry or insurer; insurer_id is required only for insurer rows. Use ISO dates and KES amounts in full shillings (not thousands or millions). Preserve original units in extraction notes. Use period_basis values annual, ytd, or quarter; never sum YTD periods. Record accounting_basis as documented in the source; do not assume IFRS 17 insurance revenue equals earned premium. Blank values mean unknown, not zero.

Expense and loss ratios use net earned premium when compatible with the reporting basis. Verify expense definitions before harmonising reports. Never average ratios across firms without appropriate premium weights. Keep reported and recomputed underwriting results separate. Flag differences rather than forcing reconciliation.

Capital adequacy data must retain eligible capital, required capital, reported CAR, regulatory basis, applicable thresholds and provenance when available. Do not infer solvency from the combined ratio.
