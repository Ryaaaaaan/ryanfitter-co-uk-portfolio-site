"""Deterministic opportunity estimates using documented experience and listing evidence."""
from __future__ import annotations

import re
from dataclasses import dataclass

PROFILE_VERSION = 8


@dataclass(frozen=True)
class WorkingPreferences:
    """Points for the user's stated preferences, independently of evidence confidence."""
    ideal_hours: tuple[float, float] = (15, 20)
    attractive_hours: tuple[float, float] = (10, 14)
    suitable_hours: tuple[float, float] = (21, 30)
    lower_priority_hours: tuple[float, float] = (31, 35)
    full_time_points: int = 35
    unknown_hours_points: int = 70
    remote_points: int = 100
    unknown_remote_points: int = 65
    uk_points: int = 100
    worldwide_points: int = 87
    unknown_uk_points: int = 75


PREFERENCES = WorkingPreferences()

# The strength reflects the primary specialism. A specialist does not need
# unrelated skill tags to score well. Project evidence supports transferable
# systems/product work without claiming formal consulting or SaaS account roles.
ROLE_FAMILIES = {
    "Ecommerce": (r"e[ -]?commerce|online trading|digital trading|web trading|shopify", 84,
                  r"shopify|magento|bigcommerce|online stor|trading|product catalog|stock|pricing"),
    "Merchandising": (r"merchandis|category (?:manager|management|executive|specialist)|product listings?", 85,
                      r"categor|promotion|pricing|product listing|range|catalog|onsite"),
    "Product data & PIM": (r"product (?:data|information|content)|\bpim\b|catalog(?:ue)? (?:manager|specialist|coordinator|executive|analyst)|akeneo", 86,
                          r"product data|attribute|catalog|\bpim\b|akeneo|enrich|sku"),
    "Marketplace": (r"marketplace|\bebay\b|multi.channel", 82, r"ebay|marketplace|listing|inventory|stock|multi.channel"),
    "SEO": (r"\bseo\b|search engine optimi", 79, r"seo|organic search|keyword|search console|site audit"),
    "CRM & email": (r"\bcrm\b|email marketing|email campaign", 77, r"email|crm|campaign|segmentation|retention"),
    "Analytics & CRO": (r"\banalyst\b|analytic|\bcro\b|conversion", 76, r"analytics|\bga4\b|conversion|reporting|excel|tableau|customer journey"),
    "UX": (r"\bux\b|user experience|customer journey", 72, r"website|conversion|customer journey|usability|redesign"),
    "UI": (r"\bui\b|user interface|visual design", 41, r"website|ux|customer journey"),
    "Marketing": (r"\bmarketing\b|\bgrowth\b|\bppc\b|paid media", 74, r"campaign|seo|paid search|google ads|email|ecommerce|promotion"),
    "Content": (r"website|web content|\bcms\b|content (?:manager|executive|specialist)|digital content", 79,
                r"website|cms|product content|seo|catalog|content management"),
    "Ecommerce systems": (r"ecommerce systems|business systems|systems integration|automation|implementation specialist|solutions consultant", 70,
                          r"integration|api|shopify|pim|catalog|inventory|workflow|automation|troubleshoot"),
    "Product operations": (r"digital product|product operations|digital project|business analyst|project manager|product manager", 68,
                           r"ecommerce|catalog|workflow|delivery|requirements|shopify|integration|product operations"),
    "Customer / merchant success": (r"customer success|merchant success|technical account|customer onboarding|onboarding specialist|technical support|support specialist", 64,
                                    r"ecommerce|shopify|merchant|catalog|retail platform|inventory|integration|troubleshoot"),
}
CONTEXTUAL = {"Ecommerce systems", "Product operations", "Customer / merchant success"}
CONTEXT = r"e[ -]?commerce|shopify|magento|bigcommerce|akeneo|\bpim\b|merchant|retail platform|product catalog|inventory|marketplace|storefront"
EXCLUDED_TITLE = r"\b(?:chief|ceo|cmo|vice president|vp|intern|unpaid|volunteer|director|head of|call cent(?:re|er)|sales executive|sales development|account executive|software engineer|software developer|backend engineer|frontend engineer|data scientist|recruiter|business development|demand generation|governance|risk & compliance|compliance|legal counsel|financial analyst|finance manager|accountant|human resources|talent acquisition|office manager|warehouse (?:support|operative|associate|manager)|fulfill?ment operations|ai growth strategist)\b"
CV_TOOLS = ("shopify", "bigcommerce", "akeneo", "magento", "google analytics", "ga4", "excel", "tableau",
            "seo", "google ads", "ebay")
REQUIRED_PLATFORM_GAPS = {
    "Salesforce Commerce Cloud": r"\b(?:salesforce commerce cloud|sfcc)\b",
    "SAP Commerce Cloud": r"\b(?:sap commerce cloud|hybris)\b",
    "Oracle Commerce": r"\boracle commerce\b",
    "Specialist visual UI design": r"\b(?:figma|adobe xd|design systems)\b",
    "Formal customer success portfolio": r"\b(?:enterprise csm|enterprise customer success|quota carrying)\b",
    "Specialist data engineering": r"\b(?:databricks|snowflake|spark|power bi)\b",
}
SUPPORT_PATTERNS = {
    "Flexible working mentioned": r"flexible working|flexible hours|flexible schedule|flexitime|flexi.time",
    "Adjustments mentioned": r"reasonable adjustments?|reasonable accommodations?|disability confident",
    "Accessibility commitment mentioned": r"accessible recruitment|inclusive recruitment",
}
ONSITE_WEB = re.compile(r"\bon[- ]?site\s+(?:merchandising|search|optimi[sz]ation|content|conversion|navigation|seo|experience|analytics|promotions)\b", re.I)
NUMBER = r"(?<![\d.])(\d{1,2}(?:\.\d+)?)(?![\d.])"
WEEK = r"(?:\s*(?:/|per|a|each)\s*week|\s+weekly|\s+pw\b)"
HOUR = r"\s*(?:hours?|hrs?|h)\b"
RANGE = re.compile(NUMBER + r"\s*(?:to|[-–—])\s*" + NUMBER + HOUR + r"(?:" + WEEK + r")?", re.I)
SINGLE = re.compile(NUMBER + HOUR + WEEK, re.I)
REVERSED = re.compile(r"(?:weekly (?:contracted )?hours|hours per week|contracted hours)\s*[:=–-]?\s*" + NUMBER + r"(?:\s*(?:to|[-–—])\s*" + NUMBER + r")?", re.I)


def _found(text: str, pattern: str) -> bool:
    return re.search(pattern, text or "", re.I) is not None


def classify(title: str, description: str = "") -> tuple[list[str], str]:
    text = description or ""
    tags = [name for name, (pattern, _, _) in ROLE_FAMILIES.items() if _found(title, pattern)]
    if not tags or all(tag in CONTEXTUAL for tag in tags):
        tags += [name for name, (_, _, evidence) in ROLE_FAMILIES.items() if name not in tags and
                 name not in CONTEXTUAL and _found(text, evidence) and _found(text, ROLE_FAMILIES[name][0])]
    if _found(title, r"\b(head of|director|vp|chief)\b"):
        seniority = "Head / director"
    elif _found(title, r"\b(senior|principal|lead)\b"):
        seniority = "Senior / lead"
    elif _found(title, r"\b(junior|assistant|graduate|entry.level|apprentice|trainee)\b"):
        seniority = "Junior / entry"
    elif _found(title, r"\b(manager|management)\b"):
        seniority = "Managerial title"
    else:
        seniority = "Not stated"
    return tags[:8], seniority


def eligibility(title: str, description: str = "") -> tuple[bool, str]:
    if _found(title, EXCLUDED_TITLE):
        return False, "Unrelated or executive title"
    direct = [name for name, (pattern, _, _) in ROLE_FAMILIES.items() if _found(title, pattern)]
    # Generic analyst, project, support and commercial titles require meaningful
    # domain evidence. Marketing and UI remain discoverable but have lower fit.
    if "Marketing" in direct and len(direct) == 1 and not _found(title + " " + description,
            r"digital|e[ -]?commerce|seo|crm|analytics|paid search|google ads|email marketing|ppc|growth marketing"):
        return False, "Generic marketing without relevant digital evidence"
    if any(name not in CONTEXTUAL for name in direct):
        if direct == ["Analytics & CRO"] and not _found(title + " " + description, CONTEXT + r"|digital|marketing|web|customer journey|\bga4\b|conversion"):
            return False, "Analyst without relevant domain evidence"
        return True, "Relevant role family"
    if direct and (_found(title + " " + description, CONTEXT) or _found(description, r"saas.{0,80}(?:integration|implementation|automation|onboarding|technical configuration)")):
        return True, "Contextual role with commerce evidence"
    matches = {name for name, (_, _, evidence) in ROLE_FAMILIES.items()
               if name not in CONTEXTUAL and _found(description, evidence)}
    responsibilities = r"(?:manage|maintain|optimi[sz]e|enrich|update|administer|implement|configure|integrate|analyse|analyze|improve|own|oversee|support)\b[^.;]{0,65}(?:product data|catalog|shopify|inventory|storefront|merchant onboarding|ecommerce operations|marketplace listings|website content)"
    if _found(description, CONTEXT) and len(matches) >= 2 and _found(description, responsibilities) and _found(title, r"specialist|coordinator|executive|manager|analyst|consultant|assistant|operations|officer"):
        return True, "Relevant responsibilities in a broader title"
    return False, "Insufficient relevant role or responsibility evidence"


def eligible_title(title: str) -> bool:
    return eligibility(title)[0]


def parse_hours(text: str, *, structured=False) -> tuple[float | None, float | None]:
    """Read weekly contracted hours, avoiding operating-hours references."""
    words = {"ten":10,"eleven":11,"twelve":12,"thirteen":13,"fourteen":14,"fifteen":15,
             "sixteen":16,"seventeen":17,"eighteen":18,"nineteen":19,"twenty":20,
             "twenty-five":25,"thirty":30,"thirty-five":35,"forty":40}
    text = re.sub(r"\b(" + "|".join(sorted(words,key=len,reverse=True)) + r")\b", lambda m: str(words[m.group().lower()]), text or "", flags=re.I)
    if structured and re.fullmatch(r"\s*\d{1,2}(?:\.\d+)?\s*",text):
        value = float(text)
        return (value,value) if 0 < value <= 80 else (None,None)
    contextual = re.compile(r"(?:contracted|part[ -]time|working week(?: of)?|work(?:ing)?)\s*[:=–-]?\s*" + NUMBER + HOUR, re.I)
    for regex in (REVERSED, RANGE, SINGLE, contextual):
        for match in regex.finditer(text or ""):
            before = text[max(0, match.start() - 65):match.start()]
            after = text[match.end():match.end() + 40]
            clause = re.split(r"[.!?;\n]", before)[-1]
            if not structured and _found(clause + " " + after.split(".")[0],
                r"opening hours|operating hours|business hours|customer support (?:is )?available|support (?:coverage|hours)|coverage window|service availability|response time|within |per day|hours of operation|24/7"):
                continue
            if regex is RANGE and not structured and not _found(match.group(), r"week|weekly|\bpw\b") and not _found(clause, r"contract|part.time|working hours|work(?:ing)?|hours"):
                continue
            numbers = [float(n) for n in match.groups() if n is not None]
            if numbers and 0 < numbers[0] <= numbers[-1] <= 80:
                return numbers[0], numbers[-1]
    return None, None


def hours_label(low, high):
    if low is None:
        return ""
    return (f"{low:g}–{high:g}" if low != high else f"{low:g}") + " hours/week"


def hours_points(low, high, employment, preferences):
    def points(value):
        if preferences.ideal_hours[0] <= value <= preferences.ideal_hours[1]:
            return 100
        if preferences.attractive_hours[0] <= value < preferences.ideal_hours[0]:
            return 90
        if preferences.ideal_hours[1] < value <= preferences.suitable_hours[1]:
            return 82
        if preferences.suitable_hours[1] < value <= preferences.lower_priority_hours[1]:
            return 58
        if value > preferences.lower_priority_hours[1]:
            return preferences.full_time_points
        return 65
    if low is not None:
        return round((points(low) + points(high)) / 2), hours_label(low, high)
    if _found(employment, r"\bfull[ -]?time\b"):
        return preferences.full_time_points, "Full-time (hours unconfirmed)"
    if _found(employment, r"part[ -]?time|flexible hours"):
        return 85, "Part-time / flexible (hours unconfirmed)"
    if _found(employment, r"freelanc|contract"):
        return 74, "Contract / freelance (hours unconfirmed)"
    return preferences.unknown_hours_points, "Hours not specified"


OFFICE_DAYS = re.compile(r"\b([1-5]|one|two|three|four|five)\s*days?\s*(?:a week|per week|weekly)?\s*(?:(?:in|at|on)\s*(?:the\s*)?(?:office|site)|on[- ]?site)\b", re.I)
NEGATED_OFFICE = re.compile(r"\b(?:no|without|zero)\s+(?:mandatory |compulsory |required )?(?:office attendance|office visits?|office days?|travel|on[- ]?site attendance)(?:\s+(?:is )?required)?\b|\b(?:office attendance|office visits?|travel|on[- ]?site attendance)\s+(?:is |are )?(?:not required|optional)\b|\bnot (?:required|expected) to (?:attend|visit) (?:the )?office\b", re.I)
OPTIONAL_OFFICE = re.compile(r"\b(?:optional office|office (?:attendance|visits?|days?|access|working) (?:is |are )?optional|option to (?:work|visit) (?:in |the )?office|office available|office if you (?:wish|prefer))\b", re.I)


def remote_pattern(title, description, location, metadata, preferences):
    spec = ONSITE_WEB.sub(" ", title + " " + description + " " + location)
    no_office = NEGATED_OFFICE.search(spec)
    optional = OPTIONAL_OFFICE.search(spec)
    physical = NEGATED_OFFICE.sub(" ", OPTIONAL_OFFICE.sub(" ", spec))
    optional_days = re.compile(r"\b(?:optional)\s+" + OFFICE_DAYS.pattern + r"|"+ OFFICE_DAYS.pattern + r"\s+(?:are |is )?optional", re.I)
    if optional_days.search(physical):
        optional = True
        physical = optional_days.sub(" ", physical)
    day = OFFICE_DAYS.search(physical)
    days = None if not day else int(day[1]) if day[1].isdigit() else ["one","two","three","four","five"].index(day[1].lower()) + 1
    # Explicit remote requirements are strongest; a board label is merely a clue.
    explicit_remote = bool(no_office) or _found(title + " " + description, r"\b(?:fully remote|100\s*% remote|remote[ -]first|remote only|work from home|home[ -]based)\b")
    remote_label = bool(metadata.get("remote_label")) or _found(location, r"\b(?:remote|worldwide|anywhere|home[ -]based)\b")
    office = _found(physical, r"\b(?:office[ -]based|office[ -]only|on[- ]?site only|in[ -]office|in person only|no remote|remote work (?:is )?not (?:available|permitted))\b")
    hybrid = _found(physical, r"\bhybrid\b") or metadata.get("workplace") == "hybrid"
    mandatory = _found(physical, r"\b(?:mandatory|compulsory|required|regular) (?:office|on[- ]?site|travel)|(?:office attendance|office visits?|travel) (?:is )?(?:required|mandatory|compulsory)|\b(?:must|expected to) (?:attend|visit|travel to)\b")
    occasional = _found(physical, r"\b(?:occasional|quarterly|monthly|annual) (?:mandatory |required )?(?:office|on[- ]?site|travel|team meetings?)\b")
    if day and _found(physical[day.end():day.end()+25], r"per month|a month|monthly|per quarter|quarterly|per year|annual"):
        return "occasional", "Occasional office attendance · verify frequency", 74, None, .9
    if days is not None:
        return "hybrid", f"Hybrid: {days} office day(s) per week (verify frequency)", max(5, 69 - 12 * days), days, 1.0
    if office or metadata.get("workplace") == "onsite":
        return "office", "Office-based" + (" · conflicting remote evidence" if explicit_remote or remote_label else ""), 7, None, 0.9
    if occasional and (mandatory or explicit_remote or remote_label):
        return "occasional", "Occasional attendance mentioned · confirm requirements", 70, None, 0.8
    if mandatory:
        return "hybrid", "Compulsory attendance / travel mentioned", 30, None, 0.9
    if hybrid:
        if explicit_remote or optional or no_office:
            return "contradictory", "Hybrid and remote evidence conflict · verify", 62, None, 0.4
        return "hybrid", "Hybrid · attendance frequency unconfirmed", 42, None, 0.8
    if optional:
        return "optional", "Remote with optional office attendance", 98, None, 1.0
    if no_office:
        return "remote", "Remote · no office attendance required", preferences.remote_points, None, 1.0
    if _found(title + " " + description, r"remote[ -]first"):
        return "remote_first", "Remote-first · verify any attendance", 94, None, .85
    if explicit_remote or metadata.get("workplace") == "remote":
        return "remote", "Fully remote / remote-first claimed in listing (unverified)", preferences.remote_points, None, 1.0
    if remote_label or _found(title, r"\bremote\b"):
        return "remote_labelled", "Remote-labelled (unverified)", 88, None, 0.65
    return "unknown", "Remote arrangement unclear", preferences.unknown_remote_points, None, 0.0


def profile(title: str, description: str = "", employment: str = "", hours: str = "",
            location: str = "", warning: str = "", source: str = "", *, metadata=None,
            preferences=PREFERENCES) -> dict:
    # warning and source are display/provenance inputs, never employer requirements.
    metadata = dict(metadata or {})
    if source in ("Reed","Adzuna"):
        metadata.setdefault("uk_market", True)
    description, title, employment, hours, location = (str(v or "") for v in (description,title,employment,hours,location))
    if not eligibility(title, description)[0]:
        return {}
    tags, seniority = classify(title, description)
    primary_tags = [name for name, (pattern, _, _) in ROLE_FAMILIES.items() if _found(title, pattern)]
    candidates = primary_tags or tags
    if not candidates:
        candidates = [name for name, (_,_,pattern) in ROLE_FAMILIES.items() if _found(description,pattern)]
        if not candidates:
            return {}
    contextual = [tag for tag in primary_tags if tag in CONTEXTUAL]
    primary = max(contextual or candidates, key=lambda tag: ROLE_FAMILIES[tag][1])
    strength = ROLE_FAMILIES[primary][1] - (7 if not primary_tags else 0)
    overlap = [tool for tool in CV_TOOLS if _found(title + " " + description, r"\b" + re.escape(tool) + r"\b")]
    responsibility = _found(description, ROLE_FAMILIES[primary][2])
    cv = strength + (7 if responsibility else 0) + min(7, len(overlap) * 2)
    if seniority == "Senior / lead":
        cv -= 6
    if seniority == "Junior / entry":
        cv -= 3
    if seniority == "Head / director":
        cv -= 22
    gaps = []
    for name, pattern in REQUIRED_PLATFORM_GAPS.items():
        if _found(description, r"(?:\b(?:essential|required|mandatory|must have)\b[^.;]{0,65}" + pattern +
                  r"|" + pattern + r"[^.;]{0,55}\b(?:essential|required|mandatory|must have)\b)"):
            gaps.append(name)
    cv = max(0, min(100, cv - min(30, 14 * len(gaps))))
    group, remote, remote_points, office_days, remote_evidence = remote_pattern(title, description, location, metadata, preferences)
    low, high = parse_hours(hours, structured=True)
    if low is None:
        low, high = parse_hours(description + " " + title)
    contract_evidence = employment + " " + title
    if not _found(contract_evidence,r"full[ -]?time|part[ -]?time"):
        stated = re.search(r"\b(full[ -]?time|part[ -]?time)\s+(?:role|position|contract|job|permanent|employment)\b|(?:employment type|job type|working pattern)\s*:\s*(full[ -]?time|part[ -]?time)",description,re.I)
        if stated:
            contract_evidence += " " + (stated.group(1) or stated.group(2))
    hour_score, hours_fit = hours_points(low, high, contract_evidence, preferences)
    combined = " ".join((title, description, employment, location))
    contractor = _found(employment + " " + title, r"contractor|freelanc|self.employed|outside ir35|b2b") or _found(description, r"\b(?:independent contractor|self.employed|b2b contract)\b")
    route = "Independent contractor" if contractor else "Fixed-term / contract" if _found(employment, r"contract|temporary|fixed.term") else "Employment indicated" if _found(contract_evidence, r"permanent|employee|full[ -]?time|part[ -]?time") else "Engagement type unconfirmed"
    codes = metadata.get("country_codes")
    uk = _found(location, r"\b(?:united kingdom|great britain|uk|gb listed|gb eligible)\b") or bool(codes and "GB" in codes)
    worldwide = _found(location, r"\b(?:worldwide|global|anywhere|all countries)\b") or codes == []
    restricted = bool(codes and "GB" not in codes) or _found(combined,
        r"\b(?:us|usa|united states|canada|australia|india|germany|france|eu) (?:only|residents only)\b|\b(?:must|require[sd]?) (?:be |reside )?(?:based |located )?in (?:the )?(?:united states|usa|us|canada|australia|india|germany|france|eu)\b|\buk applicants not eligible\b")
    if re.fullmatch(r"(?:remote\s*[-,]?\s*)?(?:usa?|united states|canada|australia|india|germany|france)(?:\s*(?:only|remote))?",location.strip(),re.I):
        restricted = True
    uk_group = "restricted" if restricted else "uk_listed" if uk or metadata.get("uk_market") else "worldwide" if worldwide else "unverified"
    uk_status = {"restricted":"Explicit location restriction · UK eligibility requires review",
                 "uk_listed":"UK market / eligibility indicated · employment terms unverified",
                 "worldwide":"Worldwide remote · UK employment or contracting terms unconfirmed",
                 "unverified":"UK eligibility not established"}[uk_group]
    geo = {"restricted":0,"uk_listed":preferences.uk_points,"worldwide":preferences.worldwide_points,"unverified":preferences.unknown_uk_points}[uk_group]
    support = [label for label, pattern in SUPPORT_PATTERNS.items() if _found(description, pattern)]
    engagement = 95 if route == "Employment indicated" else 87 if route != "Engagement type unconfirmed" else 75
    lifestyle = round(.60 * remote_points + .27 * hour_score + .09 * geo + .04 * engagement)
    if group == "hybrid":
        lifestyle = max(0,lifestyle - 8 - 5 * (office_days or 2))
    elif group == "office":
        lifestyle = max(0,lifestyle - 12)
    if metadata.get("timezone_conflict"):
        lifestyle = max(0,lifestyle - 9)
    if any("Flexible" in item for item in support):
        lifestyle = min(100,lifestyle + 2)
    quality = metadata.get("description_quality")
    description_coverage = 1 if len(description) >= 250 and quality in (None,"full") else .65 if description.strip() else 0
    confidence = round(30 * description_coverage + 15 * responsibility + 20 * remote_evidence +
                       15 * (1 if low is not None else .45 if route != "Engagement type unconfirmed" else 0) +
                       12 * (1 if uk_group != "unverified" else 0) + 8 * (route != "Engagement type unconfirmed"))
    blended = .56 * cv + .44 * lifestyle
    # Confidence gently shrinks an estimate toward a neutral review score.
    overall = round(blended * (.82 + .18 * confidence / 100) + 65 * (.18 - .18 * confidence / 100))
    if restricted:
        overall = min(overall, 20)
    if hour_score <= preferences.full_time_points:
        overall -= round(4 + max(0,90-cv)*.35)
    if group == "office":
        overall -= 24
    elif group == "hybrid":
        overall -= 7 + (office_days or 2) * 3
    overall = max(0, min(100, overall))
    evidence = {
        "Ecommerce":"Shopify retail operations, trading, stock, pricing and multi-channel selling",
        "Merchandising":"Large catalogue merchandising, categories and promotions",
        "Product data & PIM":"Product data enrichment, Akeneo PIM and catalogue automation",
        "Marketplace":"eBay marketplace operations and multichannel retail",
        "Ecommerce systems":"LOPT catalogue and inventory workflows, Shopify integration and technical delivery",
        "Product operations":"LOPT product workflows and delivery, retail operations and website improvements",
        "Customer / merchant success":"Merchant-side ecommerce operations, platform troubleshooting and integrations; transferable experience",
        "UX":"Website redesign, customer journeys and conversion improvement",
        "UI":"Website UX overlap; specialist UI craft requires further evidence",
        "Marketing":"Ecommerce campaigns, paid marketing and promotions",
        "SEO":"Search optimisation and product/website content",
        "CRM & email":"Ecommerce email campaigns and customer engagement",
        "Analytics & CRO":"Analytics, conversion optimisation and performance reporting",
        "Content":"Product data, website content and CMS improvements",
    }
    positives = [evidence[primary]]
    if responsibility:
        positives.append("Relevant responsibilities present in listing")
    if overlap:
        positives.append("Documented tools: " + ", ".join(overlap))
    mismatches = ["Essential requirement not evidenced: " + gap for gap in gaps]
    if restricted:
        mismatches.append("Explicit geographic restriction")
    if group in ("office","hybrid"):
        mismatches.append(remote)
    if hour_score <= 58:
        mismatches.append("Higher contracted hours than preferred")
    unknowns = []
    if group in ("unknown","remote_labelled","contradictory","occasional"):
        unknowns.append(remote)
    if low is None:
        unknowns.append("Contracted weekly hours require confirmation")
    if uk_group != "restricted":
        unknowns.append(uk_status)
    if route == "Engagement type unconfirmed":
        unknowns.append(route)
    if metadata.get("timezone_conflict"):
        unknowns.append("Listed timezones may exclude UK working hours")
    if group in ("hybrid","occasional","office"):
        unknowns.append("Confirm office location, travel frequency and journey feasibility")
    if quality in ("excerpt","summary","legacy_excerpt"):
        unknowns.append("Only a partial or summarised description is available")
    if route == "Independent contractor" and uk_group in ("worldwide","unverified"):
        unknowns.append("Confirm invoicing, payment terms and working-time overlap")
    if not description.strip():
        unknowns.append("Employer description unavailable")
    return {
        "profile_version": PROFILE_VERSION, "role_tags": tags or [primary], "role_family": primary,
        "seniority": seniority, "cv_score": cv, "lifestyle_score": lifestyle, "evidence_score": confidence,
        "score": overall, "fit_evidence": positives + mismatches + unknowns + [hours_fit, remote] + support,
        "positive_factors": positives, "mismatches": mismatches, "unknowns": unknowns,
        "remote_status": remote, "remote_group": group, "office_days": office_days,
        "hours_fit": hours_fit, "hours_min": low, "hours_max": high, "support_signals": support,
        "engagement_route": route, "uk_eligibility": uk_status, "uk_group": uk_group,
        "cross_border_review": contractor and uk_group == "worldwide", "uk_restricted": restricted,
        "geography_adjustment": 0, "source_adjustment": 0,
        "score_basis": "Primary demonstrated specialism, relevant responsibilities, working preferences and evidence coverage. Confirmed incompatibilities reduce priority.",
    }
