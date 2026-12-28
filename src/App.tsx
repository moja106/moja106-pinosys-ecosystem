import { useEffect, useMemo, useState } from "react";
import Workspace from "./Workspace";
import { filterProducts, products, type Domain, type Maturity } from "./catalog";

type Locale = "fa" | "en";
type Filter = Domain | "all";

const copy = {
  fa: {
    navEcosystem: "اکوسیستم", navProducts: "محصولات", navManager: "مدیریت R&D",
    explore: "کاوش محصولات", eyebrow: "اکوسیستم پژوهش، فناوری و توسعه محصول",
    title: "از پرسش پژوهشی\nتا محصول قابل اتکا.", lead: "PinoSys مجموعه‌ای از محصولات تخصصی و به‌هم‌پیوسته برای مدیریت دانش، توسعه فناوری و مهندسی محصول است؛ با یک لایه مدیریتی مرکزی برای راهبری تحقیق و توسعه.",
    principle1: "محصولات مستقل", principle2: "قابلیت‌های مشترک", principle3: "یکپارچگی مبتنی بر قرارداد", principle4: "مدیریت شواهدپذیر",
    ecosystemEyebrow: "ساختار اکوسیستم", ecosystemTitle: "محصولات تخصصی، در یک محیط منسجم",
    ecosystemLead: "هر محصول مرز دامنه و مالکیت داده خود را حفظ می‌کند و از طریق قراردادهای مشخص با سایر اجزای اکوسیستم ارتباط می‌گیرد.",
    research: "پژوهش و مدیریت دانش", researchText: "فضای کار پژوهشی، مرور منابع، روش‌شناسی و مدیریت داده‌های پژوهش.",
    technology: "توسعه فناوری", technologyText: "پایش فناوری، بلوغ، آزمایش، شبیه‌سازی و ارزیابی فناوری.",
    product: "توسعه محصول", productText: "نیازمندی، طراحی مهندسی، نمونه‌سازی، آزمون و کیفیت.",
    catalogEyebrow: "کاتالوگ محصول", catalogTitle: "خانواده محصولات PinoSys", catalogLead: "بلوغ هر محصول بر اساس قابلیت‌های پیاده‌سازی‌شده و شواهد آزمون و بهره‌برداری نمایش داده می‌شود.",
    all: "همه", researchFilter: "پژوهش", technologyFilter: "فناوری", productFilter: "محصول", managementFilter: "مدیریت R&D",
    search: "جست‌وجوی محصول...", maturity: { concept: "مفهومی", research: "در پژوهش", design: "در طراحی", development: "در توسعه", implemented: "پیاده‌سازی‌شده", tested: "آزموده‌شده", verified: "تأییدشده", operational: "عملیاتی" } satisfies Record<Maturity, string>, noResults: "محصولی با این مشخصات پیدا نشد.",
    managerEyebrow: "مدیریت مرکزی تحقیق و توسعه", managerTitle: "دید مدیریتی یکپارچه؛ بدون سلب مالکیت محصولات",
    managerText: "PinoSys R&D Manager سبدها، برنامه‌ها، پروژه‌ها، دروازه‌های تصمیم، منابع، هزینه، ریسک و شاخص‌های عملکرد را مدیریت می‌کند. این سامانه داده‌های مدیریتی کنترل‌شده را از محصولات دریافت می‌کند و جایگزین سامانه‌های تخصصی نمی‌شود.",
    sharedTitle: "PinoSys Shared Platform", sharedText: "هویت و دسترسی، سازمان و تیم، گردش‌کارهای مشترک، اسناد و دانش، اعلان‌ها، ثبت رویداد و قراردادهای یکپارچگی؛ با حفظ استقلال دامنه محصولات.",
    statusNote: "نمایش مرحلهٔ بلوغ به معنی دسترس‌پذیری عمومی یا پذیرش مالک نیست؛ هر مرحله فقط با شواهد متناظر قابل ارتقا است.",
    footer: "PinoSys — اکوسیستم تحقیق و توسعه", workspace: "ورود به فضای کار", workspaceStatus: "فضای پژوهش یک برش عملیاتی اولیه دارد؛ مدل کامل چرخه پژوهش و مدیریت R&D همچنان در حال توسعه است.",
  },
  en: {
    navEcosystem: "Ecosystem", navProducts: "Products", navManager: "R&D Manager",
    explore: "Explore products", eyebrow: "Research, technology and product development ecosystem",
    title: "From research question\nto dependable product.", lead: "PinoSys is a connected suite of specialized products for knowledge management, technology development and product engineering, coordinated through a central R&D management layer.",
    principle1: "Independent products", principle2: "Shared capabilities", principle3: "Contract-based integration", principle4: "Evidence-led management",
    ecosystemEyebrow: "Ecosystem structure", ecosystemTitle: "Specialized products in one coherent environment",
    ecosystemLead: "Each product retains its domain boundary and data ownership, integrating with the ecosystem through explicit contracts.",
    research: "Research & Knowledge", researchText: "Research workspace, literature review, methodology and research data management.",
    technology: "Technology Development", technologyText: "Technology scouting, readiness, experiments, simulation and assessment.",
    product: "Product Development", productText: "Requirements, engineering design, prototyping, testing and quality.",
    catalogEyebrow: "Product catalog", catalogTitle: "PinoSys product families", catalogLead: "Maturity reflects implemented capabilities and the evidence available for testing and operation.",
    all: "All", researchFilter: "Research", technologyFilter: "Technology", productFilter: "Product", managementFilter: "R&D Management",
    search: "Search products...", maturity: { concept: "Concept", research: "Research", design: "Design", development: "Development", implemented: "Implemented", tested: "Tested", verified: "Verified", operational: "Operational" } satisfies Record<Maturity, string>, noResults: "No products match this search.",
    managerEyebrow: "Central R&D management", managerTitle: "Integrated management without taking product ownership",
    managerText: "PinoSys R&D Manager manages portfolios, programs, projects, decision gates, resources, cost, risk and performance indicators. It consumes governed management projections from products; it does not replace specialist applications.",
    sharedTitle: "PinoSys Shared Platform", sharedText: "Identity and access, organization and teams, shared workflow primitives, documents and knowledge, notifications, audit and integration contracts—while preserving product domain autonomy.",
    statusNote: "A maturity label does not imply public availability or owner acceptance; each transition requires evidence for that stage.",
    footer: "PinoSys — R&D Ecosystem", workspace: "Open workspace", workspaceStatus: "The Research Workspace has an initial operational slice; the complete research lifecycle and R&D management capabilities remain under development.",
  },
} as const;

const filters: Filter[] = ["all", "research", "technology", "product", "management"];

function Portal() {
  const [locale, setLocale] = useState<Locale>("fa");
  const [filter, setFilter] = useState<Filter>("all");
  const [query, setQuery] = useState("");
  const t = copy[locale];
  const visibleProducts = useMemo(() => filterProducts(products, query, filter), [query, filter]);
  const labels: Record<Filter, string> = {
    all: t.all, research: t.researchFilter, technology: t.technologyFilter,
    product: t.productFilter, management: t.managementFilter,
  };

  return (
    <div className="app" lang={locale} dir={locale === "fa" ? "rtl" : "ltr"}>
      <header className="header">
        <a className="wordmark" href="#top" aria-label="PinoSys home"><span className="mark">P</span><span>PinoSys</span></a>
        <nav className="nav" aria-label="Primary navigation">
          <a href="#ecosystem">{t.navEcosystem}</a><a href="#products">{t.navProducts}</a><a href="#manager">{t.navManager}</a>
        </nav>
        <div className="headerActions">
          <button className="localeButton" onClick={() => setLocale(locale === "fa" ? "en" : "fa")} aria-label="Switch language">{locale === "fa" ? "EN" : "فا"}</button>
          <a className="button buttonDark compact" href="#products">{t.explore}</a>
        </div>
      </header>

      <main id="top">
        <section className="hero">
          <div className="heroCopy">
            <p className="eyebrow"><span className="dot" />{t.eyebrow}</p>
            <h1>{t.title}</h1>
            <p className="lead">{t.lead}</p>
            <a className="button buttonDark" href="#products">{t.explore}<span aria-hidden="true">↗</span></a>
            <p className="heroFoot">Independent products <span>·</span> Governed integration <span>·</span> One R&D view</p>
          </div>
          <div className="architecture" aria-label="PinoSys ecosystem domains">
            <div className="archRing ringOne" /><div className="archRing ringTwo" />
            <div className="archCore"><b>P</b><strong>PinoSys</strong><small>R&amp;D Ecosystem</small></div>
            <div className="archNode nodeR"><b>R</b><span>{t.research}</span></div>
            <div className="archNode nodeT"><b>T</b><span>{t.technology}</span></div>
            <div className="archNode nodeP"><b>P</b><span>{t.product}</span></div>
          </div>
        </section>

        <section className="principles" aria-label="Platform principles">
          {[t.principle1, t.principle2, t.principle3, t.principle4].map((item, index) => <div key={item}><span>0{index + 1}</span>{item}</div>)}
        </section>

        <section className="section" id="ecosystem">
          <div className="sectionHead"><div><p className="eyebrow">{t.ecosystemEyebrow}</p><h2>{t.ecosystemTitle}</h2></div><p>{t.ecosystemLead}</p></div>
          <div className="domainGrid">
            <article className="domain"><span className="domainCode">01 / RESEARCH</span><div className="domainGlyph">R</div><h3>{t.research}</h3><p>{t.researchText}</p></article>
            <article className="domain"><span className="domainCode">02 / TECHNOLOGY</span><div className="domainGlyph">T</div><h3>{t.technology}</h3><p>{t.technologyText}</p></article>
            <article className="domain"><span className="domainCode">03 / PRODUCT</span><div className="domainGlyph">P</div><h3>{t.product}</h3><p>{t.productText}</p></article>
          </div>
        </section>

        <section className="section catalogSection" id="products">
          <div className="sectionHead"><div><p className="eyebrow">{t.catalogEyebrow}</p><h2>{t.catalogTitle}</h2></div><p>{t.catalogLead}</p></div>
          <div className="catalogTools">
            <div className="filters" role="group" aria-label="Product domain filters">
              {filters.map((item) => <button key={item} className={filter === item ? "filter active" : "filter"} onClick={() => setFilter(item)} aria-pressed={filter === item}>{labels[item]}</button>)}
            </div>
            <input className="search" type="search" value={query} onChange={(event) => setQuery(event.target.value)} placeholder={t.search} aria-label={t.search} />
          </div>
          <div className="productGrid" aria-live="polite">
            {visibleProducts.map((item) => <article className="product" key={item.id}>
              <div className="productTop"><span>{item.id}</span><span className={`status maturity-${item.maturity}`}>{t.maturity[item.maturity]}</span></div>
              <h3>{item.name}</h3><p>{item.description[locale]}</p><span className="productDomain">{labels[item.domain]}</span>
            </article>)}
          </div>
          {visibleProducts.length === 0 && <p className="empty">{t.noResults}</p>}
          <p className="statusNote">{t.statusNote}</p>
        </section>

        <section className="managerSection" id="manager">
          <div className="managerCopy"><p className="eyebrow">{t.managerEyebrow}</p><h2>{t.managerTitle}</h2><p>{t.managerText}</p></div>
          <div className="sharedPanel"><p className="panelIndex">PLATFORM FOUNDATION</p><h3>{t.sharedTitle}</h3><p>{t.sharedText}</p><div className="panelRule" /><span>Product-owned data <i>·</i> Versioned contracts <i>·</i> Traceable decisions</span></div>
        </section>

        <section className="workspaceSection">
          <div><p className="eyebrow">PINOSYS WORKSPACE</p><h2>{t.workspace}</h2><p>{t.workspaceStatus}</p></div>
          <a className="button buttonOutline" href="#workspace">{t.workspace}<span aria-hidden="true">↗</span></a>
        </section>
      </main>
      <footer className="footer"><a className="wordmark" href="#top"><span className="mark">P</span><span>PinoSys</span></a><span>{t.footer}</span><span>© PinoSys</span></footer>
    </div>
  );
}

export default function App() {
  const [workspace, setWorkspace] = useState(window.location.hash === "#workspace");
  useEffect(() => {
    const update = () => setWorkspace(window.location.hash === "#workspace");
    window.addEventListener("hashchange", update);
    return () => window.removeEventListener("hashchange", update);
  }, []);
  return workspace ? <Workspace /> : <Portal />;
}
