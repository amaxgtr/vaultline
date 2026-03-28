# Vaultline

> A simulated fintech payment infrastructure codebase built to demonstrate
> [Gitrama](https://gitrama.ai) — AI-powered repository intelligence that
> tells you what your codebase is becoming before production does.

---

## About This Repository

Vaultline is a **realistic simulated codebase**, not a real company.
It was purpose-built to show what Gitrama sees when it analyzes a mature,
messy, real-world engineering history — the kind every team actually has
but nobody talks about.

**300 commits · 5 developers · 9 months of history · 6 development phases**

All developer names, VAULT ticket references, and source files are fictional.
No real company data was used. The decay patterns, ownership drift, and
hotfix storms are simulated — but they mirror what Gitrama finds in
production codebases every day.

---

## The Team

| Developer | Role | Primary Ownership |
|---|---|---|
| Marcus Webb | Backend Lead | `src/auth/`, `src/core/` |
| Priya Sharma | Payments Engineer | `src/payments/`, `src/ledger/` |
| Alex Chen | Infrastructure | `src/notifications/`, `src/api/` |
| Jordan Ellis | Product Engineering | `src/merchants/`, `src/reporting/` |
| Sofia Reyes | Compliance & Enterprise | `src/compliance/`, `src/enterprise/` |

---

## Development Timeline

### Phase 1 — Foundation *(Jun–Aug 2025)*
Marcus and Priya build the core from scratch. JWT auth, payment processor,
database layer, initial test suite. Clean commits. Clear ownership.
Everything is intentional.

### Phase 2 — Stability *(Aug–Oct 2025)*
Alex joins to build the webhook delivery system. Almost immediately:
`VAULT-998` — signature mismatch on redirect endpoints. The first hotfix.
The rate limiter gets added. The codebase starts to show its first stress
fractures under real load.

### Phase 3 — Scale *(Oct–Dec 2025)*
The full financial backbone ships — double-entry ledger, dispute management,
recurring billing, merchant portal, analytics pipeline. Jordan and Alex
drive most of this sprint. `VAULT-1043` — proration off by one day.
The codebase is complex now. Five modules deep in some flows.

### Phase 4 — Growth *(Dec 2025–Jan 2026)*
KYC onboarding, fraud scoring, audit trails, compliance controls. Sofia
arrives and takes ownership of compliance and enterprise modules. The ML
fraud model ships. `VAULT-1067` — scoring model stale after rule update.
The team is moving fast. Too fast.

### Phase 5 — Enterprise *(Jan–Feb 2026)*
Multi-tenant isolation, SAML SSO, PCI DSS controls, AML monitoring.
`VAULT-1089` — OIDC token refresh failing after 24 hours.
`VAULT-1094` — billing period timezone inconsistency.
The complexity is compounding. Ownership is starting to drift.

### Phase 6 — Decay *(Feb–Mar 2026)*
This is where it gets interesting.

A single commit — `feat(processor): added feature flag for new payment flow — untested` — starts a cascade. Almost every major module shows repeated
identical or near-identical fixes after that change. Quick patches.
Emergency patches. The same bugs reappearing. The root cause was never
properly addressed.

**Gitrama identified the inflection point in 4 seconds.**

---

## What Gitrama Found

Running `gtr ask` against this history produced the following fragility
ranking — entirely from commit pattern analysis, no manual annotation:

| File | Churn | Signal |
|---|---|---|
| `src/reporting/analytics.py` | 29x | Raw SQL introduced, N+1 query |
| `src/compliance/pci.py` | 29x | PCI log gaps during patches |
| `src/notifications/webhook.py` | 26x | Signature bypass, retry storms |
| `src/payments/fraud.py` | 25x | Model loading failures post-deploy |
| `src/payments/processor.py` | 24x | Race conditions, timeout cascades |
| `src/merchants/portal.py` | 24x | Rushed features, session bugs |
| `src/core/rate_limiter.py` | 21x | Config rename broke Redis key prefix |

**The decay narrative AskGIT produced:**

> *"Clear inflection point is the untested feature flag for the new payment
> flow. Almost every major fragile module shows repeated identical or
> near-identical fixes after that change. The pattern of 'quick patch',
> 'emergency patch', and identical bugs reappearing strongly indicates the
> root cause was never properly addressed. The codebase entered a decay
> cycle in the payment core and adjacent services from that point forward."*

No human wrote that analysis. No one manually tagged commits or annotated
files. Gitrama read the git history and told the story.

---

## Try It Yourself

Clone this repo and run Gitrama against it:

```bash
# Install Gitrama
pip install gitrama

# Clone Vaultline
git clone https://github.com/YOURUSERNAME/vaultline.git
cd vaultline

# Ask the question that started this
gtr ask "cluster all commits by date and theme, who drove each phase, which files are most fragile, and where did decay start"

# Run the full scan
gtr scan

# Find the riskiest file
gtr ask "which file is most likely to cause a production incident and why"

# Check ownership drift
gtr ask "who owns the payments module and is there any ownership drift"
```

---

## The Point

Every team has a Vaultline in production right now.

A codebase that started clean, shipped under pressure, accumulated patches
on top of patches, and is now held together by institutional knowledge that
lives only in the heads of the engineers who were there.

Most teams find out the codebase is fragile when production breaks.

Gitrama tells you before that happens.

---

## Built With

- **[Gitrama](https://gitrama.ai)** — AI-powered repository intelligence
- **Python** — simulation script available on request
- **5 fictional engineers** who did their best under pressure

---

*Vaultline is a demo repository. All code, developers, and incidents are fictional.*
*Built by [Alfonso Harding](https://gitrama.ai) · Gitrama LLC · Charlotte, NC*
