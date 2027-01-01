"""Build the static portfolio and its project case studies."""

from __future__ import annotations

import html
import json
import shutil
from datetime import date
from hashlib import sha256
from pathlib import Path
from string import Template
from urllib.parse import urlparse
from xml.sax.saxutils import escape as xml_escape


ROOT = Path(__file__).resolve().parent
OUTPUT = ROOT / "dist"
SITE = "https://abualnajjar.com"
DATA = json.loads((ROOT / "content" / "portfolio.json").read_text(encoding="utf-8"))
PERSON = DATA["person"]
PROJECTS = DATA["projects"]
PROJECT_BY_SLUG = {project["slug"]: project for project in PROJECTS}
BASE = Template((ROOT / "templates" / "base.html").read_text(encoding="utf-8"))
ASSET_VERSION = sha256(b"".join(
    (ROOT / "assets" / name).read_bytes()
    for name in ("site.css", "site.js", "globe.js", "globe-land.js")
)).hexdigest()[:12]
CATEGORIES = {
    "security": "Security",
    "cloud": "Cloud & reliability",
    "ai": "Applied AI",
    "desktop": "Desktop apps",
}


def esc(value: object) -> str:
    return html.escape(str(value), quote=True)


def link(url: str, label: str, css: str = "text-link", *, external: bool = False) -> str:
    attributes = ' target="_blank" rel="noopener noreferrer"' if external else ""
    return f'<a class="{esc(css)}" href="{esc(url)}"{attributes}>{esc(label)}</a>'


def project_url(prefix: str, project: dict) -> str:
    return f"{prefix}projects/{project['slug']}/"


def tags(items: list[str], limit: int | None = None) -> str:
    values = items if limit is None else items[:limit]
    return '<ul class="tags" aria-label="Technologies">' + "".join(
        f"<li>{esc(item)}</li>" for item in values
    ) + "</ul>"


def header(prefix: str, active: str) -> str:
    home = prefix or "./"
    nav_items = [
        ("work", f"{home}#work", "Work"),
        ("experience", f"{home}#experience", "Experience"),
        ("about", f"{home}#about", "About"),
        ("contact", f"{home}#contact", "Contact"),
    ]
    nav_links = []
    for key, url, title in nav_items:
        current = ' aria-current="location"' if active == key else ""
        nav_links.append(f'<a href="{esc(url)}"{current}>{esc(title)}</a>')
    resume_current = ' aria-current="page"' if active == "resume" else ""
    return f"""
<header class="site-header">
  <div class="container header-inner">
    <a class="wordmark" href="{home}" aria-label="Abu Al-Najjar, home">
      <span class="brand-mark" aria-hidden="true"><span>A</span></span>
      <span>Abu Al-Najjar</span>
    </a>
    <button class="menu-toggle" type="button" aria-expanded="false" aria-controls="site-navigation" hidden>
      <span class="menu-lines" aria-hidden="true"></span> Menu
    </button>
    <nav class="site-nav" id="site-navigation" aria-label="Primary navigation">
      {''.join(nav_links)}
      <a class="nav-resume" href="{home}resume/"{resume_current}>Resume</a>
    </nav>
  </div>
</header>"""


def footer(prefix: str) -> str:
    home = prefix or "./"
    return f"""
<footer class="site-footer">
  <div class="container footer-inner">
    <a class="footer-name" href="{home}">Abu Al-Najjar</a>
    <p>© {date.today().year} Abu Al-Najjar</p>
    <nav aria-label="Footer navigation">
      {link(PERSON['github'], 'GitHub', 'footer-link', external=True)}
      {link(PERSON['linkedin'], 'LinkedIn', 'footer-link', external=True)}
      {link(f'{home}privacy/', 'Privacy', 'footer-link')}
    </nav>
  </div>
</footer>"""


def page(path: str, title: str, description: str, body: str, *, active: str = "", body_class: str = "") -> None:
    destination = OUTPUT / path
    destination.parent.mkdir(parents=True, exist_ok=True)
    depth = len(Path(path).parts) - 1
    prefix = "../" * depth or "./"
    canonical_path = "/" + path.removesuffix("index.html")
    destination.write_text(
        BASE.substitute(
            title=esc(title),
            description=esc(description),
            canonical=esc(f"{SITE}{canonical_path}"),
            social_image=f"{SITE}/assets/images/materials.webp",
            prefix=prefix,
            asset_version=ASSET_VERSION,
            body_class=esc(body_class),
            header=header(prefix, active),
            content=body,
            footer=footer(prefix),
        ),
        encoding="utf-8",
    )


def flow(project: dict, *, compact: bool = False) -> str:
    css = "architecture architecture--compact" if compact else "architecture"
    nodes = "".join(
        f'<li class="architecture-node"><strong>{esc(item["title"])}</strong><span>{esc(item["text"])}</span></li>'
        for item in project["flow"]
    )
    return f'<ol class="{css}" aria-label="System components in processing order">{nodes}</ol>'


def network_atlas() -> str:
    scenarios = (
        ("detection", "Detection", "beacon", "Log ingestion → Sigma rule match → triage"),
        ("resilience", "Resilience", "kubernetes-resilience-lab", "1/60 → 60/60 usable responses in a recorded lab"),
        ("release", "Release", "slo-release-gate", "Canary evidence → policy check → release decision"),
    )
    initial_key, _, initial_slug, initial_description = scenarios[0]
    initial_project = PROJECT_BY_SLUG[initial_slug]
    controls = []
    for key, label, slug, description in scenarios:
        project = PROJECT_BY_SLUG[slug]
        controls.append(
            f'<button type="button" data-atlas-mode="{key}" aria-pressed="{str(key == initial_key).lower()}" '
            f'data-project-url="{project_url("./", project)}" data-project-name="{esc(project["name"])}" '
            f'data-description="{esc(description)}">{label}</button>'
        )
    return f"""
<section class="network-atlas" data-network-atlas data-atlas-module="assets/globe.js?v={ASSET_VERSION}" aria-labelledby="atlas-title">
  <div class="atlas-header">
    <div>
      <h2 id="atlas-title">Network atlas</h2>
      <p class="atlas-subtitle"><span aria-hidden="true"></span> Simulated network routes</p>
    </div>
    <button class="atlas-motion" type="button" data-atlas-motion aria-label="Pause globe rotation" hidden><span data-atlas-motion-icon aria-hidden="true">Ⅱ</span><span data-atlas-motion-label>Pause</span></button>
  </div>
  <div class="atlas-stage" data-atlas-stage>
    <img class="atlas-poster" src="assets/images/globe-poster.webp" width="1000" height="820" alt="Dotted world globe with example network locations" fetchpriority="high">
    <canvas data-atlas-canvas width="1000" height="820" tabindex="0" role="img" aria-label="World globe with animated example network routes. Use the arrow keys to rotate." aria-describedby="atlas-gesture" hidden></canvas>
    <span class="atlas-gesture" id="atlas-gesture" data-atlas-gesture hidden>Drag or swipe to rotate</span>
  </div>
  <div class="atlas-modes" data-atlas-options role="group" aria-label="Explore a network scenario" hidden>{''.join(controls)}</div>
  <div class="atlas-readout">
    <p data-atlas-description aria-live="polite">{esc(initial_description)}</p>
    <a class="atlas-project" href="{project_url('./', initial_project)}" data-atlas-project><span data-atlas-project-name>{esc(initial_project['name'])}</span><span aria-hidden="true">↗</span></a>
  </div>
</section>"""


def evidence_panel() -> str:
    return """
<div class="evidence-panel" data-evidence-widget>
  <div class="evidence-top">
    <div>
      <p class="eyebrow"><span class="signal-dot"></span> Recorded experiment</p>
      <h3>What survived the outage?</h3>
    </div>
    <span class="evidence-sample">60 requests<br>per variant</span>
  </div>
  <p class="evidence-project">Kubernetes Resilience Lab · local HTTP test</p>
  <div class="metric-toggle" role="group" aria-label="Response measurement">
    <button type="button" data-evidence-mode="usable" aria-pressed="true">Timely usable</button>
    <button type="button" data-evidence-mode="full" aria-pressed="false">Full quality</button>
  </div>
  <div class="evidence-chart" aria-label="Response success percentages">
    <div class="chart-row">
      <div class="chart-label"><span>Baseline</span><strong data-baseline-value>1.67%</strong></div>
      <div class="chart-track"><div class="chart-fill chart-fill--baseline" data-baseline-bar style="--value: 1.67%"></div></div>
    </div>
    <div class="chart-row">
      <div class="chart-label"><span>Hardened</span><strong data-hardened-value>100%</strong></div>
      <div class="chart-track"><div class="chart-fill" data-hardened-bar style="--value: 100%"></div></div>
    </div>
  </div>
  <p class="evidence-explainer" data-evidence-description aria-live="polite">59 of 60 hardened responses degraded gracefully. One retained full quality. Baseline returned one usable response.</p>
</div>"""


def release_gate_panel(*, compact: bool = False) -> str:
    if compact:
        return """
<div class="gate-preview" aria-label="Three release decisions">
  <div class="gate-preview-row"><span>Healthy</span><strong class="decision decision--promote">PROMOTE</strong></div>
  <div class="gate-preview-row"><span>Regression</span><strong class="decision decision--reject">REJECT</strong></div>
  <div class="gate-preview-row"><span>Missing evidence</span><strong class="decision decision--hold">HOLD</strong></div>
</div>"""
    return """
<div class="gate-demo" data-gate-widget>
  <p class="eyebrow">Deterministic demo scenarios</p>
  <h3>Should the release advance?</h3>
  <div class="gate-options" role="group" aria-label="Release gate scenarios">
    <button type="button" data-gate-mode="healthy" aria-pressed="true">Healthy canary</button>
    <button type="button" data-gate-mode="regression" aria-pressed="false">Regression</button>
    <button type="button" data-gate-mode="missing" aria-pressed="false">Missing data</button>
  </div>
  <div class="gate-result" aria-live="polite">
    <span class="decision decision--promote" data-gate-decision>PROMOTE</span>
    <span class="gate-exit" data-gate-exit>Exit code 0</span>
    <p data-gate-description>Complete observation windows meet the policy. The orchestrator may advance one rollout step.</p>
  </div>
  <p class="panel-note">Illustrative outcomes from the project's documented fixture scenarios.</p>
</div>"""


def project_visual(project: dict, prefix: str) -> str:
    visual = project["visual"]
    if visual == "career-workspace":
        return f"""<figure class="project-figure project-figure--screen"><img src="{prefix}assets/images/career-workspace-dashboard.webp" width="1440" height="900" alt="RoleTenon public dashboard with fictional opportunities and qualification scores"><figcaption>RoleTenon 1.0 · fictional workspace</figcaption></figure>"""
    if visual == "jobpilot":
        return f"""<figure class="project-figure project-figure--screen"><img src="{prefix}assets/images/jobpilot-dashboard.webp" width="1280" height="933" alt="JobPilot opportunities dashboard with fictional Security Engineer listings, fit scores, and application tracking"><figcaption>JobPilot dashboard · fictional example workspace</figcaption></figure>"""
    if visual == "resumeforge":
        return f"""<figure class="project-figure project-figure--document"><img src="{prefix}assets/images/resumeforge-preview.webp" width="980" height="1268" alt="Checked one-page resume generated from the fictional Jordan Morgan profile"><figcaption>Actual ResumeForge output · fictional applicant</figcaption></figure>"""
    if visual == "resilience":
        return evidence_panel()
    if visual == "release-gate":
        return release_gate_panel()
    return f'<div class="architecture-panel"><p class="eyebrow">System design</p>{flow(project)}</div>'


def featured_project(project: dict, prefix: str) -> str:
    visual = release_gate_panel(compact=True) if project["visual"] == "release-gate" else flow(project, compact=True)
    meta = f'{project["type"]} · {project["status"]}'
    return f"""
<article class="feature-card">
  <div class="feature-card-visual">{visual}</div>
  <div class="feature-card-body">
    <p class="project-meta">{esc(meta)}</p>
    <h3>{link(project_url(prefix, project), project['name'], 'heading-link')}</h3>
    <p>{esc(project['summary'])}</p>
    {tags(project['stack'], 4)}
    {link(project_url(prefix, project), 'View case study')}
  </div>
</article>"""


def experience_rows(*, resume: bool = False) -> str:
    rows = []
    for job in PERSON["experience"]:
        bullets = "".join(f"<li>{esc(item)}</li>" for item in job["highlights"])
        details = "" if resume else f'<p class="role-summary">{esc(job["summary"])}</p>'
        skill_tags = "" if resume else tags(job["skills"])
        rows.append(f"""
<article class="experience-row">
  <div class="experience-meta"><p class="experience-company">{esc(job['company'])}</p><p>{esc(job['dates'])}</p><p>{esc(job['location'])}</p></div>
  <div class="experience-content"><h3>{esc(job['title'])}</h3>{details}<ul class="experience-bullets">{bullets}</ul>{skill_tags}</div>
</article>""")
    return "".join(rows)


def skill_groups() -> str:
    return "".join(
        f'<article class="skill-group"><h3>{esc(group["title"])}</h3><ul>'
        + "".join(f"<li>{esc(item)}</li>" for item in group["items"])
        + "</ul></article>"
        for group in PERSON["skill_groups"]
    )


def certifications() -> str:
    return '<ul class="credential-list">' + "".join(f"<li>{esc(item)}</li>" for item in PERSON["certifications"]) + "</ul>"


def home_page() -> str:
    interests = "".join(f"<li>{esc(item)}</li>" for item in PERSON["interests"])
    about_paragraphs = "".join(f"<p>{esc(paragraph)}</p>" for paragraph in PERSON["about"])
    education = PERSON["education"]
    return f"""
<section class="hero" id="top" aria-labelledby="hero-title">
  <div class="container hero-grid">
    <div class="hero-identity">
      <p class="eyebrow hero-location"><span class="location-mark" aria-hidden="true"></span>{esc(PERSON['location'])}</p>
      <h1 id="hero-title"><span>Abu</span> <span>Al-Najjar<span class="hero-period" aria-hidden="true">.</span></span></h1>
      <p class="hero-role">Security engineer <span>&amp;</span> software developer.</p>
    </div>
    {network_atlas()}
    <div class="hero-content">
      <p class="hero-intro">{esc(PERSON['intro'])}</p>
      <div class="button-row">
        {link('#work', 'Explore my work', 'button button--primary')}
        {link('resume/', 'View my resume', 'button button--secondary')}
      </div>
      <div class="hero-socials">
        {link(PERSON['github'], 'GitHub', 'social-link', external=True)}
        {link(PERSON['linkedin'], 'LinkedIn', 'social-link', external=True)}
      </div>
    </div>
  </div>
</section>
<section class="results-strip" aria-label="Selected experience and project results">
  <div class="container results-grid">
    <div class="result"><strong>127</strong><p>ISO 27001 audit controls<br><span>Zero nonconformities</span></p></div>
    <div class="result"><strong>200+</strong><p>Bug bounty submissions<br><span>Managed and triaged</span></p></div>
    <div class="result"><strong>{len(PROJECTS):02d}</strong><p>Public engineering projects<br><span>Available to explore</span></p></div>
  </div>
</section>
<section class="section work-section" id="work" aria-labelledby="work-heading">
  <div class="container">
    <div class="section-heading section-heading--split">
      <div><p class="eyebrow">Open source &amp; independent work</p><h2 id="work-heading">Selected projects</h2></div>
      {link('projects/', f'All {len(PROJECTS)} projects', 'button button--secondary')}
    </div>
    <article class="suite-feature">
      <div class="suite-art">
        <img class="suite-dashboard" src="assets/images/jobpilot-dashboard.webp" width="1280" height="933" alt="JobPilot job search dashboard" loading="lazy">
        <img class="suite-paper" src="assets/images/resumeforge-preview.webp" width="980" height="1268" alt="A fictional resume produced in ResumeForge" loading="lazy">
        <p class="suite-caption">Demonstration profiles</p>
      </div>
      <div class="suite-copy">
        <p class="project-meta">Desktop software · Released</p>
        <h3>JobPilot &amp;<br>ResumeForge</h3>
        <p>Two desktop tools that connect job discovery with resume creation and application tracking. Built to put the applicant in control of their own workspace.</p>
        {tags(['Python', 'FastAPI', 'SQLite', 'Local models'])}
        <div class="suite-links">
          {link('projects/jobpilot/', 'JobPilot case study', 'button button--secondary')}
          {link('projects/resumeforge/', 'ResumeForge case study', 'button button--secondary')}
        </div>
        <p class="suite-roadmap">A free, general-audience edition is in planning.</p>
      </div>
    </article>
    <div class="feature-grid">
      {featured_project(PROJECT_BY_SLUG['beacon'], './')}
      {featured_project(PROJECT_BY_SLUG['slo-release-gate'], './')}
    </div>
    <div class="archive-prompt">
      <p>Explore my other work in cloud security, policy-as-code, applied AI, and reliability.</p>
      {link('projects/', 'Browse the complete project library', 'text-link')}
    </div>
  </div>
</section>
<section class="section experience-section" id="experience" aria-labelledby="experience-heading">
  <div class="container">
    <div class="section-heading section-heading--split"><div><p class="eyebrow">Professional background</p><h2 id="experience-heading">Experience</h2></div>{link('resume/', 'Full resume', 'text-link')}</div>
    <div class="experience-list">{experience_rows()}</div>
  </div>
</section>
<section class="section skills-section" id="skills" aria-labelledby="skills-heading">
  <div class="container">
    <div class="section-heading"><p class="eyebrow">Work and project tooling</p><h2 id="skills-heading">Technical practice</h2></div>
    <div class="skills-grid">{skill_groups()}</div>
    <div class="credentials"><h3>Certifications &amp; training</h3>{certifications()}</div>
  </div>
</section>
<section class="section about-section" id="about" aria-labelledby="about-heading">
  <div class="container about-grid">
    <div class="about-copy">
      <p class="eyebrow">A little about me</p>
      <h2 id="about-heading">I like making things.</h2>
      {about_paragraphs}
    </div>
    <div class="about-profile">
      <div class="portrait-row"><img src="assets/images/avatar.webp" width="252" height="252" alt="Abu Al-Najjar wearing a suit" loading="lazy"><div><p class="about-name">{esc(PERSON['name'])}</p><p>{esc(PERSON['location'])}</p></div></div>
      <div class="about-education"><p class="eyebrow">Education</p><h3>{esc(education['institution'])}</h3><p>{esc(education['degree'])}</p><p>{esc(education['dates'])}</p></div>
      <div class="about-interests"><p class="eyebrow">Away from work</p><ul>{interests}</ul></div>
    </div>
  </div>
</section>
<section class="section contact-section" id="contact" aria-labelledby="contact-heading">
  <div class="container contact-grid">
    <div><p class="eyebrow">Get in touch</p><h2 id="contact-heading">Let's talk.</h2><p>I'm interested in security engineering, infrastructure, applied AI, and building useful software. Reach out about a role, a project, or something you're working on.</p></div>
    <div class="contact-details">
      <div class="contact-email"><span class="eyebrow">Email</span><div>{link('mailto:' + PERSON['email'], PERSON['email'], 'contact-address')}<button type="button" class="copy-button" data-copy-email="{esc(PERSON['email'])}" hidden>Copy</button></div><span class="copy-feedback" aria-live="polite"></span></div>
      <div class="contact-socials">{link(PERSON['github'], 'GitHub', 'button button--secondary', external=True)}{link(PERSON['linkedin'], 'LinkedIn', 'button button--secondary', external=True)}</div>
    </div>
  </div>
</section>"""


def archive_card(project: dict) -> str:
    searchable = " ".join([project["name"], project["summary"], project["type"], *project["stack"]])
    meta = project["type"] + (f" · {project['license']}" if project.get("license") else "")
    return f"""
<article class="archive-card" data-project-card data-categories="{esc(' '.join(project['categories']))}" data-search="{esc(searchable.lower())}">
  <div class="archive-card-top"><p class="project-meta">{esc(meta)}</p><span class="status-text">{esc(project['status'])}</span></div>
  <h2>{link(project_url('../', project), project['name'], 'heading-link')}</h2>
  <p>{esc(project['summary'])}</p>
  {tags(project['stack'], 4)}
  <div class="archive-card-links">{link(project_url('../', project), 'Case study')}{link(project['links'][0]['url'], 'GitHub', 'muted-link', external=True)}</div>
</article>"""


def projects_page() -> str:
    filters = '<button type="button" data-project-filter="all" aria-pressed="true">All projects</button>'
    filters += "".join(f'<button type="button" data-project-filter="{key}" aria-pressed="false">{esc(label)}</button>' for key, label in CATEGORIES.items())
    cards = "".join(archive_card(project) for project in PROJECTS)
    return f"""
<section class="archive-heading">
  <div class="container">
    {link('../#work', 'Back to portfolio', 'back-link')}
    <p class="eyebrow">Open source &amp; independent work</p><h1>Project library<span class="hero-period" aria-hidden="true">.</span></h1>
    <p>Security tools, infrastructure references, local software, and applied AI experiments. Each case study explains the implementation and evidence behind it.</p>
  </div>
</section>
<section class="container archive-section" aria-label="Projects">
  <div class="archive-controls" data-project-controls hidden>
    <div class="project-filters" role="group" aria-label="Filter projects by category">{filters}</div>
    <label class="project-search"><span>Search projects</span><input type="search" placeholder="Python, security, Terraform…" data-project-search></label>
  </div>
  <p class="archive-count" data-project-count aria-live="polite">Showing {len(PROJECTS)} projects</p>
  <div class="archive-grid" data-project-library>{cards}</div>
  <div class="empty-state" data-project-empty hidden><h2>No matches found</h2><p>Try a different search or category.</p><button class="button button--secondary" type="button" data-project-reset>Reset filters</button></div>
</section>"""


def detail_page(project: dict) -> str:
    prefix = "../../"
    links = "".join(
        link(item["url"], item["label"], "button button--primary" if index == 0 else "button button--secondary", external=True)
        for index, item in enumerate(project["links"])
    )
    features = "".join(f'<article><h3>{esc(item["title"])}</h3><p>{esc(item["text"])}</p></article>' for item in project["built"])
    metadata = f'<span>{esc(project["status"])}</span>'
    if project.get("license"):
        metadata += f'<span>{esc(project["license"])} license</span>'
    extra_flow = "" if project["visual"] == "flow" else f'<section class="case-section case-section--flow"><h2>System design</h2>{flow(project)}</section>'
    downloads = career_downloads() if project["slug"] == "roletenon" else ""
    related = [item for item in PROJECTS if item["slug"] != project["slug"] and set(item["categories"]) & set(project["categories"])][:2]
    related_links = "".join(
        f'<a href="{project_url(prefix, item)}" class="related-link"><span>{esc(item["type"])}</span><strong>{esc(item["name"])}</strong></a>'
        for item in related
    )
    return f"""
<div class="container detail-page">
  {link('../', 'All projects', 'back-link')}
  <section class="detail-hero">
    <div class="detail-intro"><p class="eyebrow">{esc(project['type'])}</p><h1>{esc(project['name'])}</h1><p class="detail-summary">{esc(project['summary'])}</p><div class="detail-metadata">{metadata}</div><div class="button-row">{links}</div></div>
    <div class="detail-visual">{project_visual(project, prefix)}</div>
  </section>
  {downloads}
  <section class="case-section case-problem"><h2>The problem</h2><p>{esc(project['problem'])}</p></section>
  <section class="case-section"><h2>What I built</h2><div class="case-feature-grid">{features}</div></section>
  {extra_flow}
  <section class="case-section case-evidence"><h2>Evidence &amp; scope</h2><p>{esc(project['evidence'])}</p></section>
  <section class="case-section case-stack"><h2>Technology</h2>{tags(project['stack'])}</section>
  <section class="case-related"><div class="section-heading section-heading--split"><h2>More projects</h2>{link('../', 'View the library')}</div><div class="related-grid">{related_links}</div></section>
</div>"""


def career_downloads() -> str:
    release = "https://github.com/abedabadoo/career-workspace/releases/download/v1.0.0/"
    files = [
        ("Windows 11 x64", "RoleTenon-1.0.0-windows-x64-setup.exe"),
        ("Intel Mac", "RoleTenon-1.0.0-macos-x64.dmg"),
        ("Apple Silicon Mac", "RoleTenon-1.0.0-macos-arm64.dmg"),
    ]
    buttons = "".join(link(release + filename, label, "button button--secondary", external=True) for label, filename in files)
    return f"""<section class="case-section"><h2>Download RoleTenon</h2>
      <p>Version 1.0.0 is available for Windows and macOS. Choose the download matching your processor. These installers are unsigned and distributed manually; Windows signing, macOS notarization and physical Mac verification remain pending.</p>
      <div class="button-row">{buttons}</div>
      <p>Writing without a model is available offline. The optional model chooser checks available memory, processor, graphics and storage before recommending a download. An advanced user-owned writing endpoint is also available for manual drafting. Technology roles are the primary supported search focus.</p>
      <div class="button-row">{link('privacy/', 'Product privacy policy')}{link('https://github.com/abedabadoo/career-workspace/blob/main/docs/code-signing-policy.md', 'Code signing policy', external=True)}{link('https://github.com/abedabadoo/career-workspace/issues', 'Report an issue', external=True)}</div>
    </section>"""


def career_privacy_page() -> str:
    return f"""<article class="container plain-page">
      {link('../', 'Back to RoleTenon', 'back-link')}
      <h1>RoleTenon Privacy Policy</h1>
      <p>RoleTenon is a local-first desktop application. Applicant information, job history, drafts and checked PDFs are saved on your computer. The application has no account service, advertising, telemetry or developer-operated applicant database.</p>
      <h2>Optional network access</h2><p>When enabled by you, public job-board searches, model downloads, update checks and email connections contact their respective providers. Providers may receive connection information and requests necessary for those features. Fit analysis and managed writing models run locally.</p>
      <h2>User-owned writing endpoint</h2><p>You may explicitly test and select a compatible endpoint you operate. Manual writing requests send selected role requirements, relevant source experience, letter text and your instructions to that endpoint. Your endpoint operator controls how it handles those requests. Any API key is kept in your operating system credential vault. Automatic drafts use offline writing while this optional endpoint is active.</p>
      <h2>Gmail and Outlook</h2><p>Mailbox connections are optional. The application requests read-only permission, reads recent matching job-alert messages, extracts job links and verifies supported employer postings. It does not send email, alter your mailbox, fetch attachments or store full message bodies. Account tokens remain in your operating system credential vault. Extracted URLs and resulting job records remain local. Mailbox information is never sold, used for advertising or model training, or transferred to the developer. Disconnect deletes the local credential; revoke access through your provider's account settings.</p>
      <p>RoleTenon's use of information received from Google APIs will adhere to the {link('https://developers.google.com/terms/api-services-user-data-policy', 'Google API Services User Data Policy', external=True)}, including the Limited Use requirements.</p>
      <h2>Portability and control</h2><p>You may explicitly export an encrypted archive, choose a shared private folder, or pair the Chrome companion to capture an active job posting. You decide what is shared. The app preserves local records during uninstall; delete them separately if desired.</p>
      <h2>Contact</h2><p>For privacy or product questions, use the {link('https://github.com/abedabadoo/career-workspace/issues', 'project issue tracker', external=True)}. Do not include private documents, mailbox content or credentials in a public report. Security concerns can be reported using the {link('https://github.com/abedabadoo/career-workspace/security', 'repository security page', external=True)}.</p>
    </article>"""


def resume_page() -> str:
    education = PERSON["education"]
    return f"""
<div class="container resume-page">
  <div class="resume-actions"><p>{link('../', 'Back to portfolio', 'back-link')}</p><button type="button" class="button button--secondary" data-print-resume hidden>Print / save PDF</button></div>
  <article class="web-resume">
    <div class="resume-header"><h1>{esc(PERSON['name'])}</h1><p class="resume-title">{esc(PERSON['role'])}</p><div class="resume-contact"><span>{esc(PERSON['location'])}</span>{link('mailto:' + PERSON['email'], PERSON['email'], 'resume-link')}{link(PERSON['linkedin'], 'LinkedIn', 'resume-link', external=True)}{link(PERSON['github'], 'GitHub', 'resume-link', external=True)}</div></div>
    <section><h2>Professional experience</h2><div class="resume-experience">{experience_rows(resume=True)}</div></section>
    <section><h2>Skills</h2><div class="resume-skills">{skill_groups()}</div></section>
    <section><h2>Certifications &amp; training</h2>{certifications()}</section>
    <section><h2>Education</h2><h3>{esc(education['institution'])}</h3><p>{esc(education['degree'])} · {esc(education['dates'])} · {esc(education['detail'])}</p></section>
    <section><h2>Interests</h2><p>{esc(', '.join(PERSON['interests']))}</p></section>
  </article>
</div>"""


def privacy_page() -> str:
    return f"""
<article class="container plain-page">
  {link('../', 'Back to portfolio', 'back-link')}
  <h1>Privacy</h1><p>This is a static personal website. It uses self-hosted fonts and assets and has no analytics scripts, advertising pixels, accounts, or tracking cookies.</p>
  <h2>Contact and links</h2><p>Contact links open your own email client. External links take you to other services, such as GitHub or LinkedIn, where their own privacy policies apply.</p>
  <h2>Hosting</h2><p>As with most websites, the hosting provider may keep standard logs required to operate and secure its service. This site does not run a separate visitor analytics or data collection service.</p>
  <h2>Questions</h2><p>If you have a question about this site, you can reach me at {link('mailto:' + PERSON['email'], PERSON['email'], 'text-link')}.</p>
</article>"""


def validate_content() -> None:
    if len(PROJECT_BY_SLUG) != len(PROJECTS):
        raise ValueError("Every project must have a unique slug.")
    for project in PROJECTS:
        slug = project["slug"]
        if not slug or any(char not in "abcdefghijklmnopqrstuvwxyz0123456789-" for char in slug):
            raise ValueError(f"Invalid project slug: {slug}")
        if not set(project["categories"]) <= set(CATEGORIES):
            raise ValueError(f"Invalid project category: {slug}")
        for item in project["links"]:
            if urlparse(item["url"]).scheme != "https":
                raise ValueError(f"Expected an HTTPS project link: {item['url']}")


def build() -> None:
    validate_content()
    if OUTPUT.is_symlink() or OUTPUT.resolve().parent != ROOT or OUTPUT.name != "dist":
        raise RuntimeError("Refusing to replace a directory outside the site project.")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    OUTPUT.mkdir()
    shutil.copytree(ROOT / "assets", OUTPUT / "assets")

    page("index.html", "Abu Al-Najjar | Security Engineering & Software", PERSON["intro"], home_page(), body_class="home-page")
    page("projects/index.html", "Projects | Abu Al-Najjar", "Independent engineering projects in security, cloud infrastructure, applied AI, and desktop software.", projects_page(), active="work")
    for project in PROJECTS:
        page(f"projects/{project['slug']}/index.html", f"{project['name']} | Abu Al-Najjar", project["summary"], detail_page(project), active="work")
    page("resume/index.html", "Resume | Abu Al-Najjar", "Professional experience, technical skills, education, and certifications of Abu Al-Najjar.", resume_page(), active="resume", body_class="resume-layout")
    page("privacy/index.html", "Privacy | Abu Al-Najjar", "Privacy information for abualnajjar.com.", privacy_page())
    page("projects/roletenon/privacy/index.html", "RoleTenon Privacy Policy", "Local data, mailbox permissions, user control and privacy for RoleTenon.", career_privacy_page(), active="work")
    page("404.html", "Page not found | Abu Al-Najjar", "The requested portfolio page could not be found.", '<div class="container plain-page"><h1>Page not found</h1><p>This address may have changed.</p><a class="button button--primary" href="/">Return home</a></div>')

    for old, new in (("projects/career-workspace/index.html", "/projects/roletenon/"),
                     ("projects/career-workspace/privacy/index.html", "/projects/roletenon/privacy/")):
        destination = OUTPUT / old
        destination.parent.mkdir(parents=True, exist_ok=True)
        destination.write_text(
            f'<!doctype html><html lang="en"><head><meta charset="utf-8"><title>RoleTenon</title>'
            f'<link rel="canonical" href="{SITE}{new}"><meta http-equiv="refresh" content="0; url={new}">'
            f'</head><body><p><a href="{new}">Continue to RoleTenon</a></p></body></html>',
            encoding="utf-8")

    routes = ["/", "/projects/", "/resume/", "/privacy/", "/projects/roletenon/privacy/"] + [f"/projects/{project['slug']}/" for project in PROJECTS]
    sitemap = '<?xml version="1.0" encoding="UTF-8"?>\n<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">\n'
    sitemap += "\n".join(f"  <url><loc>{xml_escape(SITE + route)}</loc></url>" for route in routes)
    (OUTPUT / "sitemap.xml").write_text(sitemap + "\n</urlset>\n", encoding="utf-8")
    (OUTPUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\nSitemap: {SITE}/sitemap.xml\n", encoding="utf-8")
    (OUTPUT / ".nojekyll").touch()
    print(f"Built {len(routes)} pages and the 404 page in {OUTPUT}")


if __name__ == "__main__":
    build()
