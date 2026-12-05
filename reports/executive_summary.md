# Olist E-Commerce: Commercial Growth & Logistics Performance

**Capstone Analytics Executive Brief · Track A (Retail & E-Commerce)**  
**Prepared for:** Chief Commercial Officer & Head of Logistics  
**Scope:** 95,122 Delivered Orders (Oct 2016 – Aug 2018)

> **Big Idea:** Olist generated **BRL 15.22M** in delivered Gross Merchandise Value (GMV), but monthly revenue has plateaued since May 2018 while **BRL 6.01M** in top-spender value sits dormant and **>13% late delivery rates** in Rio de Janeiro and Bahia threaten retention. Prioritizing a targeted retention pilot for dormant high-spenders, regional delivery-SLA improvements in RJ and BA, and controlled testing of credit-card installment offers can help protect repeat volume and test incremental GMV recovery.

## Core Performance & RFM Segment Snapshot

Quartile-based RFM segmentation (`R` and `M` quartiles over cleaned order-level customer totals; targeting hypothesis, not a validated churn label):

| Customer Segment / Metric | Volume / Count | Avg Recency / SLA | Avg Value (BRL) | Total GMV (BRL) |
| --- | --- | --- | --- | --- |
| High-Value Active Buyers (R ≥ 3, M ≥ 3) | 23,491 buyers | 111.0 days recency | 266.89 | 6,269,512.02 |
| At-Risk Big Spenders (R ≤ 2, M ≥ 3) | 22,454 buyers | 363.6 days recency | 267.76 | 6,012,337.40 |
| Standard / Low-Value Buyers (M ≤ 2) | 46,130 buyers | 240.0 days recency | 63.62 | 2,934,662.20 |
| **Total Delivered Marketplace Portfolio** | **95,122 orders** | **7.89% late rate** | **159.97 AOV** | **15,216,511.62** |

## Key Analytical Findings

1. **Growth Softened After May 2018 Peak:** Monthly GMV peaked in **May 2018 at BRL 1.12M** (up from BRL 1.10M in March), then declined **-10.3%** in June (BRL 1.01M) and ended **-3.8%** lower in August (BRL 0.98M vs. BRL 1.02M in July).
2. **Category & Regional Concentration:** *Beleza e Saúde* (`beleza_saude`, **BRL 1.23M** product revenue; **BRL 1.41M** GMV) and *Relógios e Presentes* (`relogios_presentes`, **BRL 1.17M** product revenue; **BRL 1.26M** GMV) lead category sales, while **São Paulo (SP)** drives **37.4%** of GMV (BRL 5.70M) with fast **8.7-day** average delivery (5.73% late).
3. **Regional Delivery Delays Threaten Loyalty:** **Rio de Janeiro (RJ, BRL 2.03M GMV)** suffers a **13.01% late rate** (15.2 days avg) and **Bahia (BA)** hits **13.74% late** (19.3 days avg)—more than double SP's delay rate and well above the **7.89%** national rate.
4. **Payment Method Association With Order Value:** Among single-method delivered orders, mean **credit card** order payment value (**n = 71,113; mean BRL 166.14**) exceeds **Boleto** cash vouchers (**n = 18,926; mean BRL 144.34**) by **BRL 21.80** (95% CI **18.36–25.24**; Welch's *t* = 12.42, *p* < 0.001). This observational association does not establish causality or profit impact.

## Prioritised Recommendations & Expected Impact

- **Pilot RFM Win-Back Vouchers (Controlled Holdout First):** Test time-bound BRL 25–40 loyalty vouchers on a holdout-controlled sample of the **22,454 At-Risk Big Spenders** before scaling; reactivating 12%–15% at their historical BRL 267.76 average spend represents a **BRL 720K–900K** gross GMV recovery scenario subject to incremental margin validation.
- **Audit & Renegotiate RJ & BA Carrier SLAs (Target: <8.0% Late):** Reallocate line-haul volume in RJ and BA to regional hubs and enforce stricter seller dispatch cutoffs to bring late deliveries below the **8.0%** pilot target and protect **BRL 2.5M+** in regional delivered volume.
- **Evaluate Zero-Interest Installments on Top Categories via A/B Test:** Test 6x–10x credit card installment promotions on watches and health/beauty SKUs and measure incremental contribution margin rather than observational basket differences alone.

## Limitations & Governance Caveat

- **Scope & Causal Caveat:** Customer identifiers are pseudonymous per extract/order cycle and the dataset ends in August 2018. Records lack marketing spend, acquisition/voucher margin costs, and post-delivery return rates; observed associations (such as payment method vs. basket size) and retention targeting require controlled A/B testing before full budget rollout.
