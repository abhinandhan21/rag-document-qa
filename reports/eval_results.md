# Retrieval Evaluation Results

Generated: 2026-07-07T13:03:38

Generation backend used: `local-hf`

## Summary

- **Test questions:** 10
- **Hit-rate@4:** 10/10 = 100.0%
  (fraction of questions where the correct source document appeared anywhere in the top-4 retrieved chunks)
- **Mean Reciprocal Rank (MRR):** 1.000
  (average of 1/rank of the first correct source; 1.0 = always ranked first)

## Per-question results

| # | Question | Expected source | Retrieved sources (top-k, ranked) | Hit? | Rank |
|---|----------|------------------|-------------------------------------|------|------|
| 1 | How many days of PTO do employees get in their first two years? | pto_leave_policy.md | pto_leave_policy.md, pto_leave_policy.md, onboarding_guide.md, pto_leave_policy.md | YES | 1 |
| 2 | How many weeks of paid parental leave does the primary caregiver get? | pto_leave_policy.md | pto_leave_policy.md, pto_leave_policy.md, pto_leave_policy.md, pto_leave_policy.md | YES | 1 |
| 3 | Which days of the week are the company-wide anchor days for hybrid employees? | remote_work_policy.md | remote_work_policy.md, pto_leave_policy.md, pto_leave_policy.md, onboarding_guide.md | YES | 1 |
| 4 | How many business days per year can an employee work from a foreign country without extra approval? | remote_work_policy.md | remote_work_policy.md, remote_work_policy.md, pto_leave_policy.md, pto_leave_policy.md | YES | 1 |
| 5 | What password manager does the company require employees to use? | security_policy.md | security_policy.md, security_policy.md, onboarding_guide.md, security_policy.md | YES | 1 |
| 6 | How quickly must a lost or stolen company device be reported? | security_policy.md | security_policy.md, security_policy.md, security_policy.md, security_policy.md | YES | 1 |
| 7 | How many approvals does a pull request touching motion-planning code require? | engineering_practices.md | engineering_practices.md, remote_work_policy.md, engineering_practices.md, remote_work_policy.md | YES | 1 |
| 8 | How often does AuroraOS ship a new release to the fleet? | engineering_practices.md | engineering_practices.md, customer_support_sla.md, auroraos_product_overview.md, remote_work_policy.md | YES | 1 |
| 9 | What is the maximum fleet size AuroraOS supports per warehouse site? | auroraos_product_overview.md | auroraos_product_overview.md, company_overview.md, auroraos_product_overview.md, company_overview.md | YES | 1 |
| 10 | What response time does the Enterprise support tier guarantee for a Severity 1 fleet-down issue? | customer_support_sla.md | customer_support_sla.md, customer_support_sla.md, customer_support_sla.md, customer_support_sla.md | YES | 1 |

## Qualitative answer samples

### Q1: How many days of PTO do employees get in their first two years?

- **Expected source:** `pto_leave_policy.md`
- **Retrieved sources (top-4):** pto_leave_policy.md, pto_leave_policy.md, onboarding_guide.md, pto_leave_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 15 days

### Q2: How many weeks of paid parental leave does the primary caregiver get?

- **Expected source:** `pto_leave_policy.md`
- **Retrieved sources (top-4):** pto_leave_policy.md, pto_leave_policy.md, pto_leave_policy.md, pto_leave_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 12 weeks

### Q3: Which days of the week are the company-wide anchor days for hybrid employees?

- **Expected source:** `remote_work_policy.md`
- **Retrieved sources (top-4):** remote_work_policy.md, pto_leave_policy.md, pto_leave_policy.md, onboarding_guide.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** Tuesday and Thursday

### Q4: How many business days per year can an employee work from a foreign country without extra approval?

- **Expected source:** `remote_work_policy.md`
- **Retrieved sources (top-4):** remote_work_policy.md, remote_work_policy.md, pto_leave_policy.md, pto_leave_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 20

### Q5: What password manager does the company require employees to use?

- **Expected source:** `security_policy.md`
- **Retrieved sources (top-4):** security_policy.md, security_policy.md, onboarding_guide.md, security_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 1Password

### Q6: How quickly must a lost or stolen company device be reported?

- **Expected source:** `security_policy.md`
- **Retrieved sources (top-4):** security_policy.md, security_policy.md, security_policy.md, security_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 1 hour

### Q7: How many approvals does a pull request touching motion-planning code require?

- **Expected source:** `engineering_practices.md`
- **Retrieved sources (top-4):** engineering_practices.md, remote_work_policy.md, engineering_practices.md, remote_work_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** two approvals

### Q8: How often does AuroraOS ship a new release to the fleet?

- **Expected source:** `engineering_practices.md`
- **Retrieved sources (top-4):** engineering_practices.md, customer_support_sla.md, auroraos_product_overview.md, remote_work_policy.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** every two weeks on a Wednesday

### Q9: What is the maximum fleet size AuroraOS supports per warehouse site?

- **Expected source:** `auroraos_product_overview.md`
- **Retrieved sources (top-4):** auroraos_product_overview.md, company_overview.md, auroraos_product_overview.md, company_overview.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 200 robots

### Q10: What response time does the Enterprise support tier guarantee for a Severity 1 fleet-down issue?

- **Expected source:** `customer_support_sla.md`
- **Retrieved sources (top-4):** customer_support_sla.md, customer_support_sla.md, customer_support_sla.md, customer_support_sla.md
- **Retrieval hit:** YES (rank 1)
- **Generated answer (local-hf):** 15-minute
