export type Domain = "research" | "technology" | "product" | "management";
export type Maturity = "concept" | "research" | "design" | "development" | "implemented" | "tested" | "verified" | "operational";

export interface Product {
  id: string;
  name: string;
  domain: Domain;
  maturity: Maturity;
  description: { fa: string; en: string };
}

export const products: Product[] = [
  { id: "PS-R-01", name: "Research Workspace", domain: "research", maturity: "development", description: { fa: "محیط مدیریت مسئله، پرسش، فرضیه، فعالیت و خروجی پژوهشی.", en: "A workspace for research questions, hypotheses, activities and outputs." } },
  { id: "PS-R-02", name: "Literature Review", domain: "research", maturity: "concept", description: { fa: "گردآوری، غربالگری، ارزیابی و ترکیب منابع علمی.", en: "Collect, screen, assess and synthesize scholarly literature." } },
  { id: "PS-R-03", name: "Research Data Manager", domain: "research", maturity: "concept", description: { fa: "مدیریت داده‌های پژوهشی، منشأ، نسخه‌ها و دسترسی.", en: "Manage research datasets, provenance, versions and access." } },
  { id: "PS-T-01", name: "Technology Scouting", domain: "technology", maturity: "concept", description: { fa: "پایش و ارزیابی فناوری‌ها و روندهای نوظهور.", en: "Monitor and assess technologies and emerging trends." } },
  { id: "PS-T-02", name: "Technology Readiness", domain: "technology", maturity: "concept", description: { fa: "ارزیابی بلوغ فناوری و شواهد آمادگی.", en: "Assess technology maturity and readiness evidence." } },
  { id: "PS-T-03", name: "Experiment & Lab", domain: "technology", maturity: "concept", description: { fa: "پروتکل، نمونه، تجهیزات، نتایج و تکرارپذیری آزمایش.", en: "Manage protocols, samples, equipment, results and reproducibility." } },
  { id: "PS-P-01", name: "Product Requirements", domain: "product", maturity: "concept", description: { fa: "نیازمندی‌ها، ردیابی، تغییرات و ارتباط با طراحی و آزمون.", en: "Manage requirements, traceability, change and design/test links." } },
  { id: "PS-P-02", name: "Prototype & Test", domain: "product", maturity: "concept", description: { fa: "برنامه‌ریزی نمونه‌سازی، آزمون، نتایج و انحرافات.", en: "Plan prototypes and tests; record results and deviations." } },
  { id: "PS-M-01", name: "PinoSys R&D Manager", domain: "management", maturity: "development", description: { fa: "مدیریت سبد، پروژه‌ها، منابع، هزینه، ریسک و عملکرد R&D.", en: "Manage R&D portfolios, projects, resources, cost, risk and performance." } },
];

export function filterProducts(items: Product[], query: string, domain: Domain | "all"): Product[] {
  const normalized = query.trim().toLocaleLowerCase();
  return items.filter((item) => {
    const matchesDomain = domain === "all" || item.domain === domain;
    const matchesQuery = !normalized || [item.id, item.name, item.description.fa, item.description.en]
      .some((value) => value.toLocaleLowerCase().includes(normalized));
    return matchesDomain && matchesQuery;
  });
}