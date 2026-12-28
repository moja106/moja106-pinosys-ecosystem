import { useEffect, useMemo, useState, type FormEvent } from "react";

type ArtifactType = "question" | "hypothesis" | "method" | "activity" | "observation" | "evidence" | "finding" | "argument" | "conclusion";
type Artifact = {
  id: string;
  logical_id: string;
  artifact_type: ArtifactType;
  title: string;
  content: string;
  status: string;
  version: number;
  supersedes_id: string | null;
  provenance: Record<string, unknown>;
};
type ArtifactLink = {
  id: string;
  source_artifact_id: string;
  source_type: string;
  source_title: string;
  target_artifact_id: string;
  target_type: string;
  target_title: string;
  relation_type: string;
  direction: "incoming" | "outgoing";
};

const artifactTypes: ArtifactType[] = [
  "question", "hypothesis", "method", "activity", "observation",
  "evidence", "finding", "argument", "conclusion",
];

const relationMap: Record<string, Record<string, string[]>> = {
  question: { hypothesis: ["motivates"], method: ["investigates"] },
  hypothesis: { method: ["tests"] },
  method: { activity: ["guides"] },
  activity: { observation: ["produces"] },
  evidence: { finding: ["supports", "challenges"], argument: ["supports", "challenges"] },
  finding: { argument: ["premise_of"], question: ["answers"] },
  argument: { conclusion: ["supports", "qualifies"] },
};

const api = (path: string, init: RequestInit = {}) => fetch(path, {
  ...init,
  credentials: "include",
  headers: { "Content-Type": "application/json", ...(init.headers || {}) },
});

type Props = { organizationId: string; projectId: string; csrf: string; locale: "fa" | "en" };

export default function ResearchArtifactsPanel({ organizationId, projectId, csrf, locale }: Props) {
  const [artifacts, setArtifacts] = useState<Artifact[]>([]);
  const [artifactType, setArtifactType] = useState<ArtifactType>("question");
  const [title, setTitle] = useState("");
  const [content, setContent] = useState("");
  const [sourceUri, setSourceUri] = useState("");
  const [structuredJson, setStructuredJson] = useState("{}");
  const [sourceId, setSourceId] = useState("");
  const [targetId, setTargetId] = useState("");
  const [relationType, setRelationType] = useState("");
  const [focusedId, setFocusedId] = useState("");
  const [links, setLinks] = useState<ArtifactLink[]>([]);
  const [versionId, setVersionId] = useState("");
  const [versionContent, setVersionContent] = useState("");
  const [busy, setBusy] = useState(false);
  const [message, setMessage] = useState("");

  const t = locale === "fa" ? {
    title: "مدل ساختاریافته پژوهش",
    lead: "پرسش، فرضیه، روش، فعالیت، مشاهده، شواهد، یافته، استدلال و نتیجه را با منشأ و روابط قابل‌ردیابی ثبت کنید.",
    type: "نوع موجودیت", artifactTitle: "عنوان", content: "شرح / محتوای پژوهشی",
    source: "نشانی منبع شواهد", structured: "داده ساختاریافته (JSON)",
    create: "ثبت موجودیت", artifacts: "موجودیت‌های پژوهشی", empty: "هنوز موجودیت پژوهشی ثبت نشده است.",
    link: "ایجاد رابطه", from: "از موجودیت", to: "به موجودیت", relation: "نوع رابطه",
    trace: "مشاهده روابط", versions: "نسخه جدید", versionContent: "محتوای نسخه جدید",
    saveVersion: "ثبت نسخه جدید", cancel: "لغو", noLinks: "رابطه‌ای ثبت نشده است.", sourceRequired: "برای شواهد، نشانی منبع الزامی است.",
    invalidJson: "داده ساختاریافته باید JSON معتبر باشد.", status: "وضعیت", version: "نسخه",
    question: "پرسش پژوهش", hypothesis: "فرضیه", method: "روش", activity: "فعالیت پژوهشی",
    observation: "مشاهده", evidence: "شواهد", finding: "یافته", argument: "استدلال", conclusion: "نتیجه",
    motivates: "انگیزه‌بخش", investigates: "بررسی می‌کند", tests: "آزمون می‌کند", guides: "هدایت می‌کند",
    produces: "تولید می‌کند", supports: "پشتیبانی می‌کند", challenges: "به چالش می‌کشد",
    premise_of: "مقدمهٔ استدلال", answers: "پاسخ می‌دهد", qualifies: "مقید می‌کند",
    outgoing: "خروجی", incoming: "ورودی", draft: "پیش‌نویس", "in-progress": "در حال انجام",
    review: "بازبینی", final: "نهایی", archived: "بایگانی‌شده", superseded: "جایگزین‌شده",
  } : {
    title: "Structured research model",
    lead: "Record questions, hypotheses, methods, activities, observations, evidence, findings, arguments and conclusions with provenance and traceable relations.",
    type: "Artifact type", artifactTitle: "Title", content: "Research description / content",
    source: "Evidence source URI", structured: "Structured data (JSON)",
    create: "Create artifact", artifacts: "Research artifacts", empty: "No research artifacts yet.",
    link: "Create relation", from: "From artifact", to: "To artifact", relation: "Relation type",
    trace: "View relations", versions: "New version", versionContent: "New version content",
    saveVersion: "Save new version", cancel: "Cancel", noLinks: "No relations recorded.", sourceRequired: "Evidence requires a source URI.",
    invalidJson: "Structured data must be valid JSON.", status: "Status", version: "Version",
    question: "Research question", hypothesis: "Hypothesis", method: "Method", activity: "Research activity",
    observation: "Observation", evidence: "Evidence", finding: "Finding", argument: "Argument", conclusion: "Conclusion",
    motivates: "Motivates", investigates: "Investigates", tests: "Tests", guides: "Guides",
    produces: "Produces", supports: "Supports", challenges: "Challenges",
    premise_of: "Premise of", answers: "Answers", qualifies: "Qualifies",
    outgoing: "Outgoing", incoming: "Incoming", draft: "Draft", "in-progress": "In progress",
    review: "Review", final: "Final", archived: "Archived", superseded: "Superseded",
  };

  const headers = useMemo(() => ({
    "X-Organization-Id": organizationId,
    "X-CSRF-Token": csrf,
  }), [organizationId, csrf]);

  async function refresh() {
    if (!organizationId || !projectId) { setArtifacts([]); return; }
    const response = await api("/api/v1/research/artifacts?project_id=" + encodeURIComponent(projectId), { headers });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to load research artifacts");
    setArtifacts(data);
    setSourceId(current => data.some((item: Artifact) => item.id === current) ? current : data[0]?.id || "");
    setTargetId(current => data.some((item: Artifact) => item.id === current) ? current : data[1]?.id || "");
  }

  // The panel is scoped to one organization and one project.
  // eslint-disable-next-line react-hooks/exhaustive-deps
  useEffect(() => {
    refresh().catch(error => setMessage(error instanceof Error ? error.message : "Request failed"));
    setLinks([]);
    setFocusedId("");
  }, [organizationId, projectId]);

  const sourceArtifact = artifacts.find(item => item.id === sourceId);
  const targetArtifact = artifacts.find(item => item.id === targetId);
  const availableRelations = sourceArtifact && targetArtifact
    ? relationMap[sourceArtifact.artifact_type]?.[targetArtifact.artifact_type] || []
    : [];
  const availableRelationKey = availableRelations.join("|");

  useEffect(() => {
    const options = availableRelationKey ? availableRelationKey.split("|") : [];
    if (options.length && !options.includes(relationType)) setRelationType(options[0]);
  }, [availableRelationKey, relationType]);

  async function createArtifact(event: FormEvent) {
    event.preventDefault(); setBusy(true); setMessage("");
    try {
      if (artifactType === "evidence" && !sourceUri.trim()) throw new Error(t.sourceRequired);
      let structuredData: Record<string, unknown>;
      try { structuredData = JSON.parse(structuredJson || "{}"); }
      catch { throw new Error(t.invalidJson); }
      const response = await api("/api/v1/research/artifacts", {
        method: "POST",
        headers,
        body: JSON.stringify({
          project_id: projectId,
          artifact_type: artifactType,
          title,
          content,
          structured_data: structuredData,
          provenance: sourceUri.trim() ? { source_uri: sourceUri.trim() } : {},
        }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to create artifact");
      setTitle(""); setContent(""); setSourceUri(""); setStructuredJson("{}");
      await refresh();
    } catch (error) { setMessage(error instanceof Error ? error.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function createLink(event: FormEvent) {
    event.preventDefault(); setBusy(true); setMessage("");
    try {
      if (!availableRelations.includes(relationType)) throw new Error("Invalid relation for selected artifact types");
      const response = await api("/api/v1/research/artifacts/" + encodeURIComponent(sourceId) + "/links", {
        method: "POST", headers,
        body: JSON.stringify({ target_artifact_id: targetId, relation_type: relationType }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to create relation");
      await loadLinks(sourceId);
    } catch (error) { setMessage(error instanceof Error ? error.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function loadLinks(id: string) {
    const response = await api("/api/v1/research/artifacts/" + encodeURIComponent(id) + "/links", { headers });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Unable to load relations");
    setFocusedId(id); setLinks(data);
  }

  async function createVersion(event: FormEvent) {
    event.preventDefault(); setBusy(true); setMessage("");
    try {
      const response = await api("/api/v1/research/artifacts/" + encodeURIComponent(versionId) + "/versions", {
        method: "POST", headers, body: JSON.stringify({ content: versionContent }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Unable to create version");
      setVersionId(""); setVersionContent("");
      await refresh();
    } catch (error) { setMessage(error instanceof Error ? error.message : "Request failed"); }
    finally { setBusy(false); }
  }

  const labelType = (value: string) => t[value as keyof typeof t] || value;
  const labelRelation = (value: string) => t[value as keyof typeof t] || value;

  return <section className="workspacePanel researchArtifactsPanel">
    <h2>{t.title}</h2>
    <p>{t.lead}</p>
    {message && <p className="workspaceMessage" role="alert">{message}</p>}
    <form className="workspaceForm" onSubmit={createArtifact}>
      <label>{t.type}<select value={artifactType} onChange={event => setArtifactType(event.target.value as ArtifactType)}>
        {artifactTypes.map(value => <option key={value} value={value}>{labelType(value)}</option>)}
      </select></label>
      <label>{t.artifactTitle}<input required minLength={2} value={title} onChange={event => setTitle(event.target.value)} /></label>
      <label>{t.content}<textarea value={content} onChange={event => setContent(event.target.value)} /></label>
      {artifactType === "evidence" && <label>{t.source}<input required type="url" value={sourceUri} onChange={event => setSourceUri(event.target.value)} /></label>}
      <label>{t.structured}<textarea value={structuredJson} onChange={event => setStructuredJson(event.target.value)} /></label>
      <button className="button buttonDark" disabled={busy}>{busy ? "…" : t.create}</button>
    </form>

    <h3>{t.artifacts}</h3>
    <div className="workspaceList">
      {artifacts.map(item => <article className="workspaceListItem" key={item.id}>
        <strong>{labelType(item.artifact_type)} · {item.title}</strong>
        <span>{t.status}: {labelType(item.status)} · {t.version}: {item.version}</span>
        {item.content && <p>{item.content}</p>}
        <div className="workspaceInlineActions">
          <button type="button" className="textButton" onClick={() => loadLinks(item.id).catch(error => setMessage(error.message))}>{t.trace}</button>
          <button type="button" className="textButton" onClick={() => { setVersionId(item.id); setVersionContent(item.content); }}>{t.versions}</button>
        </div>
      </article>)}
      {!artifacts.length && <p>{t.empty}</p>}
    </div>

    {artifacts.length > 1 && <form className="workspaceForm" onSubmit={createLink}>
      <h3>{t.link}</h3>
      <label>{t.from}<select value={sourceId} onChange={event => {
        const nextSource = artifacts.find(item => item.id === event.target.value);
        const nextTarget = artifacts.find(item => item.id === targetId);
        setSourceId(event.target.value);
        const options = nextSource && nextTarget ? relationMap[nextSource.artifact_type]?.[nextTarget.artifact_type] || [] : [];
        setRelationType(options[0] || "");
      }}>{artifacts.map(item => <option key={item.id} value={item.id}>{labelType(item.artifact_type)} · {item.title}</option>)}</select></label>
      <label>{t.to}<select value={targetId} onChange={event => {
        const nextSource = artifacts.find(item => item.id === sourceId);
        const nextTarget = artifacts.find(item => item.id === event.target.value);
        setTargetId(event.target.value);
        const options = nextSource && nextTarget ? relationMap[nextSource.artifact_type]?.[nextTarget.artifact_type] || [] : [];
        setRelationType(options[0] || "");
      }}>{artifacts.filter(item => item.id !== sourceId).map(item => <option key={item.id} value={item.id}>{labelType(item.artifact_type)} · {item.title}</option>)}</select></label>
      <label>{t.relation}<select value={relationType} onChange={event => setRelationType(event.target.value)} disabled={!availableRelations.length}>
        {availableRelations.map(value => <option key={value} value={value}>{labelRelation(value)}</option>)}
      </select></label>
      <button className="button buttonDark" disabled={busy || !availableRelations.length}>{t.link}</button>
    </form>}

    {focusedId && <section className="workspaceSubpanel">
      <h3>{t.trace}</h3>
      {links.map(item => <p key={item.id}>
        {labelType(item.source_type)}: {item.source_title} — {labelRelation(item.relation_type)} → {labelType(item.target_type)}: {item.target_title}
        <small> · {item.direction === "outgoing" ? t.outgoing : t.incoming}</small>
      </p>)}
      {!links.length && <p>{t.noLinks}</p>}
    </section>}

    {versionId && <form className="workspaceForm" onSubmit={createVersion}>
      <h3>{t.versions}</h3>
      <label>{t.versionContent}<textarea value={versionContent} onChange={event => setVersionContent(event.target.value)} /></label>
      <button className="button buttonDark" disabled={busy}>{t.saveVersion}</button>
      <button type="button" className="textButton" onClick={() => setVersionId("")}>{t.cancel}</button>
    </form>}
  </section>;
}
