# Security baseline

## Status

This baseline is a set of required design goals, not evidence that controls are implemented or independently assessed. Regulatory applicability requires qualified review.

## Required controls

- Enforce tenant and role authorization at every data access and connector action; default deny.
- Minimize sensitive data; encrypt transit and storage; segregate secrets; redact logs and traces.
- Use least-privilege, revocable provider scopes; never place credentials in prompts, source, or test fixtures.
- Treat prompts, uploads, retrieved pages, and tool results as untrusted; constrain model tools and outbound destinations.
- Validate model output against domain rules and evidence; expose provenance, uncertainty, and missing data.
- Require human approval for consequential external effects; bind approval to the exact action and recheck policy before execution.
- Log actor, workspace, policy/model version, action, approval, and outcome; keep audit records protected from alteration.
- Test tenant isolation, prompt injection, access revocation, retries, and recovery with synthetic data.
- Run code/dependency/secret scanning and reviewed CI checks before merge; keep an incident and vulnerability-reporting path.

## Product-specific risk

Hallucinated or misattributed citations, stale sources, source licensing, prompt injection in retrieved pages, and accidental exposure of private documents. Validate links and evidence coverage.

## MVP controls and limitations

- The API accepts only bounded text and HTTPS citation URLs, rejects embedded URL credentials and undeclared fields, and caps each request to 20 sources and 100,000 combined characters.
- Source URLs are displayed as citations and are never fetched. The URL check is input hygiene, not source validation.
- The MVP has no authentication or persistence. Run it on loopback only and use public or synthetic content; do not expose the API to a network or submit confidential/personal data.
- The excerpt overlap ordering is not semantic relevance assessment, source verification, or a confidence score. No model or search provider is connected.

## Compliance boundary

Assess legal obligations from actual data, customer relationship, compensation, workflow, and jurisdiction. Do not rely on product disclaimers alone. No HIPAA, GLBA/FTC Safeguards, securities, tax, legal-practice, or other compliance claim is made by this document.

## References

- [NIST AI Risk Management Framework](https://www.nist.gov/itl/ai-risk-management-framework) (voluntary risk-management framework)
- [NIST Secure Software Development Framework, SP 800-218](https://csrc.nist.gov/pubs/sp/800/218/final)
- [OWASP GenAI Security Project: LLM Top 10](https://genai.owasp.org/llm-top-10/)
- [HHS HIPAA Security Rule](https://www.hhs.gov/hipaa/for-professionals/security/index.html) (when applicable)
- [IRS Publication 4557: Safeguarding Taxpayer Data](https://www.irs.gov/pub/irs-pdf/p4557.pdf) and [FTC Safeguards Rule](https://www.ftc.gov/business-guidance/resources/ftc-safeguards-rule-what-your-business-needs-to-know) (when applicable)
- [SEC: Investment Advisers](https://www.sec.gov/resources-small-businesses/capital-raising-building-blocks/investment-advisers) (scope requires legal review)
- [FTC CAN-SPAM compliance guide](https://www.ftc.gov/business-guidance/resources/can-spam-act-compliance-guide-business)
- [IETF RFC 9700: OAuth 2.0 Security Best Current Practice](https://www.rfc-editor.org/rfc/rfc9700.html)
