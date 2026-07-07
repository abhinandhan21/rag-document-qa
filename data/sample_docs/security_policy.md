# Information Security Policy

This policy applies to all Aurora Robotics employees and contractors who access company systems, source code, or customer data, including the fleet-telemetry data collected from deployed Aurora Scout robots.

## Password and Authentication Requirements

All employees must use multi-factor authentication (MFA) on their company Okta account, email, GitHub organization access, and VPN. Passwords must be at least 14 characters long and are managed exclusively through the company-approved password manager (1Password); password reuse across personal and work accounts is prohibited. Passwords must be rotated immediately if a breach is suspected, though routine forced rotation on a fixed schedule is not required, consistent with current NIST guidance.

## Device Security

Company laptops must have full-disk encryption enabled and are enrolled in the Jamf mobile device management (MDM) system, which enforces automatic security patching. Employees may not install unapproved software that requires administrator privileges without an IT Security review. Lost or stolen devices must be reported to IT Security within 1 hour of discovery.

## Data Classification

Aurora Robotics classifies data into three tiers: Public, Internal, and Restricted. Customer warehouse layout data and robot telemetry logs are classified Restricted and may only be accessed by engineers on a need-to-know basis through the audited AuroraOS data platform. Source code for AuroraOS and firmware is classified Internal and must never be pushed to public GitHub repositories.

## Incident Reporting

Any suspected security incident, including phishing emails, lost devices, or unauthorized access, must be reported immediately to security@aurorarobotics.example or via the #security-incidents Slack channel, which is monitored 24/7 by the on-call security engineer. Aurora Robotics maintains a no-blame incident reporting culture to encourage fast disclosure.

## Third-Party Vendor Access

Any third-party vendor requiring access to Restricted data must sign a data processing agreement (DPA) and undergo a security review by the IT Security team before access is granted. Vendor access is reviewed quarterly and revoked automatically if unused for 90 days.

## Annual Security Training

All employees must complete an annual security-awareness training module within 30 days of their hire anniversary. Failure to complete training may result in suspension of system access until the training is completed.
