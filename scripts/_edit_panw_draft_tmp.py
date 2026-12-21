#!/usr/bin/env python3
"""Surgical precision edits to the Gemini draft (facts/labels only, no rewriting)."""
import pathlib, sys

p = pathlib.Path('/tmp/draft2-panw-clutch-security-ai-agent-identity-2026.md')
s = p.read_text()

edits = [
    # 1. title: "Rogue" overstates (Clutch maps shadow/unregistered agents) -> plain, accurate
    ("TITLE: Palo Alto Networks Buys Clutch Security to Map Rogue AI Agents",
     "TITLE: Palo Alto Networks Buys Clutch Security to Map AI Agents' Keys"),
    # 2. subtitle: $500M is press-reported, never confirmed -> keep the hedge
    ("Palo Alto bets roughly $500 million on the machine credential layer",
     "Palo Alto makes a reported $500 million bet on the machine credential layer"),
    # 3. Klarich's actual title in the release
    ("Lee Klarich, chief product officer at Palo Alto",
     "Lee Klarich, chief product and technology officer at Palo Alto"),
    # 4. NGS ARR is ARR, not revenue, and the target is already 11.475-11.525B
    ("We are watching whether management raises its $11.5 billion full-year target for next-generation security revenue.",
     "We are watching whether management lifts its full-year next-generation security ARR target above $11.5 billion."),
    # 5. prose-lint sentence-splitter: a sentence ending in `."` never breaks, so put the
    #    attribution AFTER the quote (wording unchanged) to end on a plain period.
    ('Ofir Har-Chen detailed the findings in Clutch\u2019s research blog. He wrote: "Between them they drove 29 credentialed tools holding 88 distinct credentials across twelve services, reaching production databases, cloud IAM roles, source control, and ten SaaS platforms."',
     '"Between them they drove 29 credentialed tools holding 88 distinct credentials across twelve services, reaching production databases, cloud IAM roles, source control, and ten SaaS platforms," Clutch co-founder and CEO Ofir Har-Chen wrote in the company\u2019s July research post.'),
    ('Har-Chen added: "An attacker who lands on that laptop inherits the union of everything those four agents, 29 tools, and 88 credentials can reach." "The developer\u2019s own access is the least of it."',
     '"An attacker who lands on that laptop inherits the union of everything those four agents, 29 tools, and 88 credentials can reach," Har-Chen added. "The developer\u2019s own access is the least of it."'),
]

for old, new in edits:
    if old not in s:
        # try with straight apostrophes as a fallback check
        alt = old.replace("\u2019", "'")
        if alt in s:
            old, new = alt, new.replace("\u2019", "'")
        else:
            sys.exit(f"EDIT NOT FOUND: {old[:80]}")
    if s.count(old) != 1:
        sys.exit(f"EDIT AMBIGUOUS ({s.count(old)}x): {old[:80]}")
    s = s.replace(old, new)

p.write_text(s)
print("edits applied:", len(edits))
for line in s.splitlines():
    if line.startswith(("TITLE:", "SUBTITLE:", "SUMMARY:")):
        print(line)
