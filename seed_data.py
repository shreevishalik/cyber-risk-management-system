"""Fictional initial risk register for NovaCart Retail Ltd.

All company details, systems, owners, and scenarios are 100% fictional and
created solely for educational / portfolio purposes.

Scores and levels are intentionally NOT listed here — they are calculated at
runtime by scoring.py from likelihood × impact.

NIST CSF 2.0 controls are mapped at the Function level only (Govern, Identify,
Protect, Detect, Respond, Recover) with no invented control IDs.
"""

INITIAL_RISKS = [
    {
        "risk_code": "RSK-001",
        "title": "Weak Passwords and Missing MFA",
        "description": (
            "Staff and customer admin accounts permit short, easily guessed passwords "
            "without multi-factor authentication (MFA), making unauthorised sign-ins likely."
        ),
        "category": "Access Control",
        "asset_affected": "Customer admin portal and staff email accounts",
        "threat": "Credential stuffing, brute-force, or password guessing by attackers",
        "vulnerability": "No password complexity rule, no lockout threshold, and MFA not enforced",
        "likelihood": 5,
        "impact": 4,
        "existing_controls": "Basic username and password login; manual annual password reminders.",
        "recommended_controls": (
            "Enforce MFA on all staff and admin accounts, require strong passphrases (12+ chars), "
            "enable rate limiting and account lockout, and offer password manager tooling."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "IT Manager",
        "status": "In Progress",
        "review_date": "2027-02-15",
        "residual_likelihood": 2,
        "residual_impact": 4,
    },
    {
        "risk_code": "RSK-002",
        "title": "Customer Data Leakage via Cloud Storage Misconfiguration",
        "description": (
            "Exported customer contact lists and invoices stored in cloud buckets could "
            "be exposed publicly if access permissions are set incorrectly."
        ),
        "category": "Cloud Security",
        "asset_affected": "Cloud object storage holding order invoices and CSV exports",
        "threat": "Automated internet scanners discovering and downloading exposed files",
        "vulnerability": "Buckets lack mandatory private-by-default rules and periodic access audits",
        "likelihood": 4,
        "impact": 5,
        "existing_controls": "Manual setup checklist used when creating new storage buckets.",
        "recommended_controls": (
            "Block public access at the account level, automate configuration drift alerts, "
            "apply least-privilege IAM policies, and encrypt stored files at rest."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "Cloud Engineer",
        "status": "Open",
        "review_date": "2027-02-01",
        "residual_likelihood": 1,
        "residual_impact": 5,
    },
    {
        "risk_code": "RSK-003",
        "title": "Malware and Ransomware Infection",
        "description": (
            "Malicious attachments or downloads on employee computers could encrypt "
            "internal files, spread across the office network, and halt order fulfilment."
        ),
        "category": "Malware & Threats",
        "asset_affected": "Employee workstations, file shares, and internal operations server",
        "threat": "Ransomware or trojan malware delivered via email or compromised websites",
        "vulnerability": "Inconsistent endpoint protection updates and standard staff having local admin rights",
        "likelihood": 4,
        "impact": 5,
        "existing_controls": "Default built-in antivirus running on most office laptops.",
        "recommended_controls": (
            "Deploy centrally managed endpoint detection and response (EDR), remove local admin rights, "
            "enable email attachment sandboxing, and maintain network segmentation."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "Security Lead",
        "status": "In Progress",
        "review_date": "2027-02-10",
        "residual_likelihood": 2,
        "residual_impact": 4,
    },
    {
        "risk_code": "RSK-004",
        "title": "SQL Injection on Customer Portal",
        "description": (
            "Unsanitised search and order-tracking inputs on the website could allow "
            "an attacker to read, alter, or dump the customer database."
        ),
        "category": "Application Security",
        "asset_affected": "E-commerce web application and customer SQL database",
        "threat": "External attacker exploiting insecure database queries",
        "vulnerability": "Legacy PHP/Python endpoints concatenate user input directly into SQL strings",
        "likelihood": 3,
        "impact": 5,
        "existing_controls": "Basic web server request logging and occasional code reviews.",
        "recommended_controls": (
            "Refactor all queries to parameterised statements, apply strict server-side input validation, "
            "deploy a web application firewall (WAF), and schedule regular penetration testing."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "Lead Developer",
        "status": "Open",
        "review_date": "2027-02-20",
        "residual_likelihood": 1,
        "residual_impact": 5,
    },
    {
        "risk_code": "RSK-005",
        "title": "Phishing Leading to Staff Account Takeover",
        "description": (
            "Support and finance staff may click deceptive links impersonating leadership "
            "or IT, handing over login credentials or approving fraudulent refunds."
        ),
        "category": "Social Engineering",
        "asset_affected": "Corporate email, customer support platform, and refund portal",
        "threat": "Targeted phishing and business email compromise campaigns",
        "vulnerability": "Infrequent staff phishing awareness training and missing email spoofing filters",
        "likelihood": 5,
        "impact": 3,
        "existing_controls": "Standard spam filter enabled on the email server.",
        "recommended_controls": (
            "Configure SPF, DKIM, and DMARC email authentication, run quarterly phishing simulations, "
            "add external-sender banners, and create an easy report-phishing button."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "Security Lead",
        "status": "In Progress",
        "review_date": "2027-03-01",
        "residual_likelihood": 2,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-006",
        "title": "Customer Data Loss from Unverified Backups",
        "description": (
            "Hardware failure, accidental deletion, or corruption could permanently erase "
            "customer order histories because backups are not tested for restoration."
        ),
        "category": "Availability & Resilience",
        "asset_affected": "Primary customer database and order history archive",
        "threat": "Accidental record deletion, storage failure, or destructive cyberattack",
        "vulnerability": "Automated backups run nightly, but no offline copy or restore drill exists",
        "likelihood": 3,
        "impact": 5,
        "existing_controls": "Nightly same-region cloud snapshot schedule with no restore alerts.",
        "recommended_controls": (
            "Implement immutable off-site backups following the 3-2-1 backup strategy, "
            "alert on failed jobs immediately, and perform quarterly test restorations."
        ),
        "nist_function": "Recover",
        "treatment": "Mitigate",
        "owner": "IT Manager",
        "status": "Open",
        "review_date": "2027-02-28",
        "residual_likelihood": 1,
        "residual_impact": 4,
    },
    {
        "risk_code": "RSK-007",
        "title": "Unpatched Web Server Vulnerabilities",
        "description": (
            "Delayed operating system and framework security patches leave public-facing "
            "servers exposed to publicly documented exploits."
        ),
        "category": "Application Security",
        "asset_affected": "Production web servers and API gateway",
        "threat": "Opportunistic attackers scanning for known unpatched CVEs",
        "vulnerability": "No routine vulnerability scanning or defined patching SLA",
        "likelihood": 3,
        "impact": 4,
        "existing_controls": "Updates applied ad hoc during major feature releases.",
        "recommended_controls": (
            "Run monthly automated vulnerability scans, maintain a current software inventory, "
            "and patch critical vulnerabilities within 7 days and high ones within 30 days."
        ),
        "nist_function": "Identify",
        "treatment": "Mitigate",
        "owner": "Cloud Engineer",
        "status": "In Progress",
        "review_date": "2027-03-10",
        "residual_likelihood": 1,
        "residual_impact": 4,
    },
    {
        "risk_code": "RSK-008",
        "title": "Third-Party Vendor Data Breach",
        "description": (
            "An external courier or email-marketing vendor handling customer names and "
            "delivery addresses could suffer a breach exposing NovaCart customer data."
        ),
        "category": "Third-Party Risk",
        "asset_affected": "Customer shipping and marketing records shared with partners",
        "threat": "Security incident or compromise at a contracted supplier",
        "vulnerability": "Contracts lack strict breach-notification terms and vendor security reviews",
        "likelihood": 3,
        "impact": 4,
        "existing_controls": "Standard commercial service agreements with major suppliers.",
        "recommended_controls": (
            "Conduct annual supplier security assessments, minimise data shared with vendors, "
            "add breach-notification clauses, and maintain cyber liability insurance coverage."
        ),
        "nist_function": "Govern",
        "treatment": "Transfer",
        "owner": "Operations Director",
        "status": "Open",
        "review_date": "2027-04-01",
        "residual_likelihood": 2,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-009",
        "title": "Delayed Security Incident Detection",
        "description": (
            "Suspicious logins, bulk data downloads, or firewall blocks are not centrally "
            "reviewed, meaning attackers could stay inside the network for weeks unnoticed."
        ),
        "category": "Incident Response",
        "asset_affected": "Production infrastructure, authentication logs, and database audit trails",
        "threat": "Prolonged unauthorised access or silent data exfiltration",
        "vulnerability": "Logs are scattered across separate servers with no automated alerting",
        "likelihood": 3,
        "impact": 4,
        "existing_controls": "Local server logs retained for 14 days and checked only after complaints.",
        "recommended_controls": (
            "Centralise logs into a SIEM-style dashboard, configure real-time alerts for "
            "anomalous downloads and repeated failed logins, and extend retention to 90+ days."
        ),
        "nist_function": "Detect",
        "treatment": "Mitigate",
        "owner": "Security Lead",
        "status": "Open",
        "review_date": "2027-03-15",
        "residual_likelihood": 1,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-010",
        "title": "Inadequate Incident Response Readiness",
        "description": (
            "Without a practiced incident response plan and clear contact roles, staff may "
            "react slowly during a data breach, increasing downtime and regulatory exposure."
        ),
        "category": "Incident Response",
        "asset_affected": "All customer-facing services and business operations",
        "threat": "Major security breach or prolonged outage requiring rapid containment",
        "vulnerability": "Outdated response document that has never been tested in a tabletop exercise",
        "likelihood": 2,
        "impact": 5,
        "existing_controls": "Two-page IT emergency contact sheet stored on the intranet.",
        "recommended_controls": (
            "Publish a formal incident response playbook with containment, legal, and customer "
            "communication steps; run annual tabletop exercises with leadership and IT."
        ),
        "nist_function": "Respond",
        "treatment": "Mitigate",
        "owner": "Security Lead",
        "status": "In Progress",
        "review_date": "2027-04-15",
        "residual_likelihood": 1,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-011",
        "title": "Unencrypted Customer Data on Staff Laptops",
        "description": (
            "A lost or stolen remote employee laptop could expose cached customer spreadsheets "
            "and support exports if full-disk encryption is turned off."
        ),
        "category": "Data Protection",
        "asset_affected": "Remote employee laptops and locally downloaded reports",
        "threat": "Physical theft or loss of a company device in transit",
        "vulnerability": "Full-disk encryption is optional and remote-wipe is not enrolled on all devices",
        "likelihood": 2,
        "impact": 5,
        "existing_controls": "Laptop lock screen timeout set to 10 minutes; device asset tag issued.",
        "recommended_controls": (
            "Mandate full-disk encryption across all company laptops, enforce remote-wipe capability, "
            "and instruct staff to store customer exports only in approved encrypted cloud folders."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "IT Manager",
        "status": "In Progress",
        "review_date": "2027-03-20",
        "residual_likelihood": 1,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-012",
        "title": "Excessive Staff Access Privileges",
        "description": (
            "Employees retain permissions from previous roles or have broad database access "
            "beyond what their daily job requires, raising insider mistake and misuse risk."
        ),
        "category": "Access Control",
        "asset_affected": "Customer CRM, order database, and cloud administration console",
        "threat": "Accidental bulk changes or misuse by compromised or departing staff accounts",
        "vulnerability": "No quarterly access review and informal offboarding checklist",
        "likelihood": 3,
        "impact": 3,
        "existing_controls": "Manager approval email required when granting initial system access.",
        "recommended_controls": (
            "Implement role-based access control (RBAC), run quarterly user-access recertifications, "
            "and revoke all accounts automatically on the employee's final day."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "HR & IT Lead",
        "status": "Open",
        "review_date": "2027-03-25",
        "residual_likelihood": 1,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-013",
        "title": "DDoS Attack Disrupting Online Storefront",
        "description": (
            "High volumes of junk traffic during peak sales could overwhelm the storefront "
            "and prevent genuine customers from placing orders."
        ),
        "category": "Availability & Resilience",
        "asset_affected": "Public e-commerce website and DNS infrastructure",
        "threat": "Volumetric distributed denial-of-service (DDoS) attack",
        "vulnerability": "Direct origin server exposure with minimal traffic scrubbing capacity",
        "likelihood": 3,
        "impact": 3,
        "existing_controls": "Basic cloud provider network firewall and manual traffic throttling.",
        "recommended_controls": (
            "Route public traffic through a managed CDN with DDoS protection SLA (transferring "
            "absorption risk to the provider) and restrict origin access strictly to proxy IPs."
        ),
        "nist_function": "Respond",
        "treatment": "Transfer",
        "owner": "Cloud Engineer",
        "status": "Open",
        "review_date": "2027-04-05",
        "residual_likelihood": 2,
        "residual_impact": 2,
    },
    {
        "risk_code": "RSK-014",
        "title": "Unmonitored Unusual Account Login Patterns",
        "description": (
            "Multiple impossible-travel logins or after-hours admin sign-ins could indicate "
            "stolen credentials but currently trigger no automated alert to IT."
        ),
        "category": "Endpoint Security",
        "asset_affected": "Single sign-on (SSO) directory and admin dashboard",
        "threat": "Stealthy account takeover using valid compromised credentials",
        "vulnerability": "Identity provider logs exist but alerting rules for risky sign-ins are disabled",
        "likelihood": 2,
        "impact": 3,
        "existing_controls": "Authentication history stored inside the identity provider console.",
        "recommended_controls": (
            "Enable automated risky sign-in alerts for impossible travel, unfamiliar devices, "
            "and after-hours admin access; require step-up verification when triggered."
        ),
        "nist_function": "Detect",
        "treatment": "Mitigate",
        "owner": "Security Lead",
        "status": "Closed",
        "review_date": "2027-06-01",
        "residual_likelihood": 1,
        "residual_impact": 3,
    },
    {
        "risk_code": "RSK-015",
        "title": "Unauthorised Physical Access to Office Server Room",
        "description": (
            "Contractors or visitors could accidentally unplug networking gear or tamper "
            "with local hardware if the server closet door is left propped open."
        ),
        "category": "Physical Security",
        "asset_affected": "On-premise network switches, router, and local backup appliance",
        "threat": "Tailgating, theft, or accidental physical disruption by visitors",
        "vulnerability": "Shared physical key kept at reception with no visitor entry log",
        "likelihood": 1,
        "impact": 4,
        "existing_controls": "Standard key lock on server room door and main office CCTV.",
        "recommended_controls": (
            "Install keycard access restricted to IT staff, keep an entry log, and ensure "
            "the door auto-locks behind visitors."
        ),
        "nist_function": "Protect",
        "treatment": "Mitigate",
        "owner": "Facilities Manager",
        "status": "Closed",
        "review_date": "2027-07-01",
        "residual_likelihood": 1,
        "residual_impact": 2,
    },
    {
        "risk_code": "RSK-016",
        "title": "Shadow IT Tools Storing Customer Lists",
        "description": (
            "Marketing staff occasionally upload customer CSV snippets into unapproved free "
            "online converters or personal notes apps outside IT visibility."
        ),
        "category": "Governance & Compliance",
        "asset_affected": "Customer names, email addresses, and promotional lists",
        "threat": "Data exposure through unmanaged third-party consumer websites",
        "vulnerability": "No clear approved-software list or simple workflow for requesting tools",
        "likelihood": 2,
        "impact": 2,
        "existing_controls": "Verbal reminders during team meetings not to use personal tools.",
        "recommended_controls": (
            "Prohibit uploading customer data to unapproved services (risk avoidance), "
            "publish a shortlist of approved internal tools, and streamline tool requests."
        ),
        "nist_function": "Identify",
        "treatment": "Avoid",
        "owner": "Operations Director",
        "status": "In Progress",
        "review_date": "2027-05-01",
        "residual_likelihood": 1,
        "residual_impact": 2,
    },
    {
        "risk_code": "RSK-017",
        "title": "Outdated Security Awareness Tracking Records",
        "description": (
            "Spreadsheets tracking which employees completed onboarding security briefings "
            "are occasionally behind by a few weeks."
        ),
        "category": "Governance & Compliance",
        "asset_affected": "HR compliance training records",
        "threat": "Minor audit finding due to incomplete documentation",
        "vulnerability": "Manual spreadsheet updates rather than automated reminders",
        "likelihood": 2,
        "impact": 1,
        "existing_controls": "Annual manager sign-off confirming new hires attended induction.",
        "recommended_controls": (
            "Accept minor administrative lag for now and revisit automated LMS tracking "
            "during the next annual budget cycle."
        ),
        "nist_function": "Govern",
        "treatment": "Accept",
        "owner": "HR & IT Lead",
        "status": "Closed",
        "review_date": "2027-09-01",
        "residual_likelihood": 1,
        "residual_impact": 1,
    },
    {
        "risk_code": "RSK-018",
        "title": "Brief Storefront Downtime During Planned Maintenance",
        "description": (
            "Short, scheduled overnight updates occasionally make the checkout page "
            "unavailable for 5 to 10 minutes with negligible sales impact."
        ),
        "category": "Availability & Resilience",
        "asset_affected": "Online storefront checkout service",
        "threat": "Temporary service interruption during routine upgrades",
        "vulnerability": "Single deployment slot without full zero-downtime blue/green cutover",
        "likelihood": 1,
        "impact": 2,
        "existing_controls": "Maintenance banner posted 48 hours ahead during lowest-traffic hours.",
        "recommended_controls": (
            "Accept brief scheduled maintenance windows for now; evaluate zero-downtime "
            "deployments if overnight traffic grows significantly."
        ),
        "nist_function": "Recover",
        "treatment": "Accept",
        "owner": "Cloud Engineer",
        "status": "Closed",
        "review_date": "2027-10-01",
        "residual_likelihood": 1,
        "residual_impact": 1,
    },
]

