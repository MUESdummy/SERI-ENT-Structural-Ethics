# Independent security assessment · Request for quotation

**Planning document only. No appointment, access, permission to test, or release approval is granted.**

## Commission and independence

Please propose an evidence-based review of the proposed offline archive workflow and a multilingual AI application's security design. Identify the lead assessor, their relevant work, dependencies on hosting or model providers, conflicts of interest, subcontractors and reporting line. The lead must be independent of the implementation team and free to report negative results directly to the owner.

Quote separately for an initial design and code review, an assessment of the exact future staging build, and one retest after remediation. State currency, taxes, fixed maximum charge, exclusions, delivery dates, data location, retention, deletion confirmation and whether bilingual evidence review is available. No real participant records, private keys, model-training data or unrestricted repository access are part of this request.

## Phase A · Evidence review

- Review custody of the two original research archives, both operational kits and their immutable identifiers. Witness offline owner recovery from a separate device or medium. Verify full-file hashes, loss and recovery procedures, revocation, failure handling and accounting for earlier plaintext copies. The owner handles all private material.
- Review the intended deployment diagram and trust boundaries. Examine evidence for network separation, inherited access, process permissions, storage isolation and disposal, build provenance, credentials and model permissions. Distinguish the current offline CPU test from the target host.
- Review the boundary between public research and restricted storage. Confirm that intake cannot authorize publication or learning. Verify records of changed evidence, deleted material, conflicting claims and failed checks. Treat private and public outputs according to their classification.
- Review authentication, least privilege, consent, withdrawal, expiration, data minimization, retention, audit records, independent labeling, multilingual presentation and how access to future turns and answer keys is withheld. Assess recovery, rollback and emergency suspension.

## Phase B · Before any real beta

Obtain a separate signed authorization specifying the staging build and hardware, owner, test data, allowed checks, timing, limits, emergency contacts and stop conditions. Use only the isolated staging environment and synthetic records. Exclude public endpoints, third parties, production data and any unapproved systems. Verify the actual runtime and controls under representative load. Confirm that suspension preserves withdrawal where safe and that a restore does not reinstate revoked access or withdrawn records.

## Deliverables and decision

Supply a signed report bound to the reviewed revisions and configuration. For each control give the evidence, date, result, limitations, severity, owner and remediation. Mark missing evidence as unverified. Separate local reproduction, independent observation and assertions. Include a private findings register, a redacted summary, and separate confirmation of fixes against the new build. No findings may be removed when a retest succeeds. The assessor must be able to recommend a hold. The owner retains the release decision.

**Stop immediately** for any suspected unauthorized disclosure, access outside scope, data corruption or loss of control. Notify the designated owner, preserve minimal authorized evidence, and wait for written clearance. A security review cannot certify scientific validity, perfect security or future deployments.
