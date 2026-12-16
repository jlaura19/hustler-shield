# Fictional borrower personas

These personas are fictional and illustrative. They are based on publicly reported patterns, not real interviews.

Every person and quote below is an **Illustrative persona (fictional)**, created
for product exploration. No real lender is represented. Loan examples are
invented demo inputs, not offers or financial advice.

**How the numbers are calculated** (same formula as `calculate_cost()`):
upfront fees are deducted from the principal, repayment is principal plus the
interest/fees entered, and the annualised cost is a simple annualisation over
365 days.

**Limitations:** the calculator assumes a single repayment at the end of the
term. Late fees, rollover or extension fees, instalments and compounding are
not modelled yet, so real costs may be higher.

## Amina: Illustrative persona (fictional)

- **Age:** 32
- **Occupation and region:** Mama mboga, Kisumu
- **Phone type:** Entry-level Android smartphone
- **Story:** Amina sees a KES 40,000 loan on the app screen. After she accepts,
  KES 4,000 is deducted before the money reaches her phone. She only notices
  when she compares what she received with what is due in 30 days.
- **Loan example (KES):** Principal 40,000; upfront fees 4,000; interest/fees
  at repayment 4,000; term 30 days.
- **Calculator output:** Amount received 36,000; total repaid 44,000; total
  cost 8,000; cost over term 22.2%; annualised cost (simple) 270.4%; level
  `very_high`.
- **Quote — Illustrative persona (fictional):** "The app said 40,000. 36,000
  reached my phone. Nobody told me before I pressed accept."

## Brian: Illustrative persona (fictional)

- **Age:** 21
- **Occupation and region:** University student, Nairobi
- **Phone type:** Shared Android smartphone with limited storage
- **Story:** Brian needs a small amount until his next allowance. He can repay
  on the due date, but he worries about what happens if he cannot. He wants to
  see the full total and any extension cost before he agrees.
- **Loan example (KES):** Principal 15,000; upfront fees 0; interest/fees at
  repayment 1,200; term 30 days.
- **Calculator output:** Amount received 15,000; total repaid 16,200; total
  cost 1,200; cost over term 8.0%; annualised cost (simple) 97.3%; level
  `high`.
- **Quote — Illustrative persona (fictional):** "I can pay on the due date.
  But if I can't, what happens next? They never show that."
- **Limitation shown:** extension and rollover fees are not modelled yet.

## Neema: Illustrative persona (fictional)

- **Age:** 29
- **Occupation and region:** Salon owner, Mombasa
- **Phone type:** Android smartphone
- **Story:** Neema wants working capital for stock. A friend told her that
  after a late payment, a lender messaged people in the friend's contact list.
  (This is part of the fictional scenario; contact-list harassment is a widely
  reported complaint about digital lenders.) Neema wants to check both the cost
  and the permissions before installing. In the demo she scans a test app that
  requests READ_CONTACTS.
- **Loan example (KES):** Principal 80,000; upfront fees 8,000; interest/fees
  at repayment 12,000; term 30 days.
- **Calculator output:** Amount received 72,000; total repaid 92,000; total
  cost 20,000; cost over term 27.8%; annualised cost (simple) 338.0%; level
  `extremely_high` (shown as "Extremely high cost").
- **Quote — Illustrative persona (fictional):** "Why does a loan app want my
  contacts? Those are my customers."

## Otieno: Illustrative persona (fictional)

- **Age:** 40
- **Occupation and region:** Boda boda rider, Eldoret
- **Phone type:** Basic Android smartphone
- **Story:** Otieno wants to repair his motorbike and is offered a one-year
  loan. He wants to see what reaches his phone and what he owes at the end.
  He is the **low-cost contrast example**, showing that Hustler Shield can
  also confirm when a loan looks reasonable.
- **Loan example (KES):** Principal 50,000; upfront fees 5,000; interest/fees
  at repayment 2,500; term 365 days.
- **Calculator output:** Amount received 45,000; total repaid 52,500; total
  cost 7,500; cost over term 16.7%; annualised cost (simple) 16.7%; level
  `low`.
- **Quote — Illustrative persona (fictional):** "Just tell me what reaches
  my phone and what I pay back. Plainly."
- **Limitation shown:** assumes a single repayment at the end of the term;
  most real digital loans are shorter or paid in instalments.
