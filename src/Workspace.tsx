import { type FormEvent, useCallback, useEffect, useRef, useState } from "react";
import ResearchArtifactsPanel from "./ResearchArtifactsPanel";

type User = { id: string; email: string; display_name: string };
type Org = { id: string; name: string; role: string };
type Project = { id: string; title: string; description: string; objective: string; status: string };
type RecordItem = { id: string; project_id: string; title: string; record_type: string; content: string; status: string };
type Projection = { id: string; source_product: string; source_record_id: string; project_id: string; title: string; status: string; source_updated_at: string };

const api = (path: string, init: RequestInit = {}) => fetch(path, {
  ...init, credentials: "include",
  headers: { "Content-Type": "application/json", ...(init.headers || {}) },
});

export default function Workspace() {
  const [user, setUser] = useState<User | null>(null);
  const [csrf, setCsrf] = useState("");
  const [orgs, setOrgs] = useState<Org[]>([]);
  const [orgId, setOrgId] = useState("");
  const [projects, setProjects] = useState<Project[]>([]);
  const [projectId, setProjectId] = useState("");
  const [records, setRecords] = useState<RecordItem[]>([]);
  const [projections, setProjections] = useState<Projection[]>([]);
  const [email, setEmail] = useState("");
  const [password, setPassword] = useState("");
  const [displayName, setDisplayName] = useState("");
  const [orgName, setOrgName] = useState("");
  const [projectTitle, setProjectTitle] = useState("");
  const [projectObjective, setProjectObjective] = useState("");
  const [recordTitle, setRecordTitle] = useState("");
  const [recordContent, setRecordContent] = useState("");
  const [editingRecordId, setEditingRecordId] = useState("");
  const [editTitle, setEditTitle] = useState("");
  const [editContent, setEditContent] = useState("");
  const [editStatus, setEditStatus] = useState("draft");
  const [message, setMessage] = useState("");
  const [busy, setBusy] = useState(false);
  const [registerMode, setRegisterMode] = useState(false);
  const [bootstrapToken, setBootstrapToken] = useState("");
  const [locale, setLocale] = useState<"fa" | "en">("fa");
  const t = locale === "fa" ? {
    title:"فضای کار PinoSys", subtitle:"محیط عملیاتی پژوهش و مدیریت تحقیق و توسعه",
    login:"ورود", register:"راه‌اندازی مالک اولیه", bootstrapToken:"کلید راه‌اندازی اولیه", name:"نام نمایشی", email:"ایمیل", password:"گذرواژه (حداقل ۱۲ نویسه)",
    submit:"ادامه", logout:"خروج", org:"سازمان", orgNew:"نام سازمان جدید", createOrg:"ایجاد سازمان",
    projects:"پروژه‌های پژوهشی", projectNew:"عنوان پروژه", objective:"هدف پژوهش", createProject:"ایجاد پروژه",
    records:"سوابق پژوهش", recordNew:"عنوان رکورد", content:"یادداشت یا یافته", createRecord:"ثبت رکورد", edit:"ویرایش", save:"ذخیره تغییرات", cancel:"لغو",
    manager:"نمای مدیریتی R&D", source:"محصول مبدأ", status:"وضعیت", empty:"هنوز داده‌ای ثبت نشده است.",
    back:"بازگشت به وب‌سایت", loading:"در حال دریافت اطلاعات...", noOrg:"برای شروع، یک سازمان ایجاد کنید.",
  } : {
    title:"PinoSys Workspace", subtitle:"Operational research and R&D environment",
    login:"Sign in", register:"Initial owner setup", bootstrapToken:"One-time setup key", name:"Display name", email:"Email", password:"Password (12+ characters)",
    submit:"Continue", logout:"Sign out", org:"Organization", orgNew:"New organization name", createOrg:"Create organization",
    projects:"Research projects", projectNew:"Project title", objective:"Research objective", createProject:"Create project",
    records:"Research records", recordNew:"Record title", content:"Note or finding", createRecord:"Save record", edit:"Edit", save:"Save changes", cancel:"Cancel",
    manager:"R&D Manager view", source:"Source product", status:"Status", empty:"No records yet.",
    back:"Back to website", loading:"Loading...", noOrg:"Create an organization to get started.",
  };

  const refreshGenerationRef = useRef(0);
  const refreshWorkspace = useCallback(async (organizationId: string, csrfToken: string) => {
    const generation = ++refreshGenerationRef.current;
    const headers = { "X-Organization-Id": organizationId, "X-CSRF-Token": csrfToken };
    const [p, m] = await Promise.all([
      api("/api/v1/research/projects", { headers }),
      api("/api/v1/rdm/research-projections", { headers }),
    ]);
    if (!p.ok || !m.ok) throw new Error("Unable to load organization data");
    const projectRows: Project[] = await p.json();
    const projectionRows: Projection[] = await m.json();
    // Ignore stale responses when the user changes organizations while requests are in flight.
    if (generation !== refreshGenerationRef.current) return;
    setProjects(projectRows);
    setProjections(projectionRows);
    const selected = projectRows.some(x => x.id === projectId) ? projectId : projectRows[0]?.id || "";
    setProjectId(selected);
    if (selected) {
      const r = await api("/api/v1/research/records?project_id=" + encodeURIComponent(selected), { headers });
      if (!r.ok) throw new Error("Unable to load research records");
      const recordRows: RecordItem[] = await r.json();
      if (generation !== refreshGenerationRef.current) return;
      setRecords(recordRows);
    } else if (generation === refreshGenerationRef.current) setRecords([]);
  }, [projectId]);

  const loadSession = useCallback(async () => {
    const response = await api("/api/v1/auth/me");
    if (!response.ok) return;
    const data = await response.json();
    setUser(data.user); setCsrf(data.csrf_token); setOrgs(data.organizations);
    const selected = data.organizations[0]?.id || "";
    setOrgId(selected);
    if (selected) await refreshWorkspace(selected, data.csrf_token);
  }, [refreshWorkspace]);

  // Keep the initial session bootstrap separate from later organization/project state changes.
  // Re-running it when refreshWorkspace changes would reset the selected organization to the first membership.
  const loadSessionRef = useRef(loadSession);
  loadSessionRef.current = loadSession;
  useEffect(() => { loadSessionRef.current().catch(e => setMessage(e instanceof Error ? e.message : "Request failed")); }, []);

  async function submitAuth(event: FormEvent) {
    event.preventDefault(); setBusy(true); setMessage("");
    try {
      const response = await api(registerMode ? "/api/v1/auth/bootstrap" : "/api/v1/auth/login", {
        method:"POST",
        headers: registerMode ? {"X-Bootstrap-Token":bootstrapToken} : {},
        body:JSON.stringify(registerMode
          ? { email, password, display_name:displayName }
          : { email, password }),
      });
      const data = await response.json();
      if (!response.ok) throw new Error(data.detail || "Authentication failed");
      setUser(data.user); setCsrf(data.csrf_token);
      const session = await api("/api/v1/auth/me");
      const me = await session.json();
      setOrgs(me.organizations || []);
      const firstOrg = me.organizations?.[0]?.id || "";
      setOrgId(firstOrg);
      if (firstOrg) await refreshWorkspace(firstOrg, data.csrf_token);
    } catch (e) { setMessage(e instanceof Error ? e.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function createOrg(event: FormEvent) {
    event.preventDefault(); setBusy(true);
    try {
      const r = await api("/api/v1/organizations", { method:"POST", headers:{"X-CSRF-Token":csrf}, body:JSON.stringify({name:orgName}) });
      const data = await r.json(); if (!r.ok) throw new Error(data.detail || "Unable to create organization");
      const next = [...orgs, data]; setOrgs(next); setOrgId(data.id); setOrgName("");
      await refreshWorkspace(data.id, csrf);
    } catch(e) { setMessage(e instanceof Error ? e.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function createProject(event: FormEvent) {
    event.preventDefault(); setBusy(true);
    try {
      const r = await api("/api/v1/research/projects", { method:"POST",
        headers:{"X-CSRF-Token":csrf,"X-Organization-Id":orgId},
        body:JSON.stringify({title:projectTitle, objective:projectObjective}) });
      const data = await r.json(); if (!r.ok) throw new Error(data.detail || "Unable to create project");
      setProjectTitle(""); setProjectObjective(""); await refreshWorkspace(orgId, csrf); setProjectId(data.id);
      const refreshed = await api("/api/v1/research/records?project_id=" + encodeURIComponent(data.id), {headers:{"X-Organization-Id":orgId}});
      if (refreshed.ok) setRecords(await refreshed.json());
    } catch(e) { setMessage(e instanceof Error ? e.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function createRecord(event: FormEvent) {
    event.preventDefault(); setBusy(true);
    try {
      const r = await api("/api/v1/research/records", { method:"POST",
        headers:{"X-CSRF-Token":csrf,"X-Organization-Id":orgId},
        body:JSON.stringify({project_id:projectId,title:recordTitle,content:recordContent,record_type:"note"}) });
      const data = await r.json(); if (!r.ok) throw new Error(data.detail || "Unable to save record");
      setRecordTitle(""); setRecordContent(""); await refreshWorkspace(orgId, csrf);
    } catch(e) { setMessage(e instanceof Error ? e.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function updateRecord(event: FormEvent, recordId: string) {
    event.preventDefault(); setBusy(true); setMessage("");
    try {
      const r = await api("/api/v1/research/records/" + encodeURIComponent(recordId), {
        method:"PATCH",
        headers:{"X-CSRF-Token":csrf,"X-Organization-Id":orgId},
        body:JSON.stringify({title:editTitle,content:editContent,status:editStatus}),
      });
      const data = await r.json();
      if (!r.ok) throw new Error(data.detail || "Unable to update record");
      setEditingRecordId("");
      await refreshWorkspace(orgId, csrf);
    } catch(e) { setMessage(e instanceof Error ? e.message : "Request failed"); }
    finally { setBusy(false); }
  }

  async function switchOrg(id: string) {
    setOrgId(id); setMessage("");
    try { await refreshWorkspace(id, csrf); }
    catch(e) { setMessage(e instanceof Error ? e.message : "Request failed"); }
  }

  async function logout() {
    await api("/api/v1/auth/logout", { method:"POST", headers:{"X-CSRF-Token":csrf} });
    setUser(null); setOrgs([]); setProjects([]); setRecords([]); setProjections([]); setCsrf("");
  }

  return <div className="workspaceApp" dir={locale === "fa" ? "rtl" : "ltr"} lang={locale}>
    <header className="workspaceHeader">
      <a className="wordmark" href="#"><span className="mark">P</span><span>PinoSys</span></a>
      <div className="workspaceActions">
        <button className="localeButton" onClick={() => setLocale(locale === "fa" ? "en" : "fa")}>{locale === "fa" ? "EN" : "فا"}</button>
        {user && <button className="button buttonOutline" onClick={logout}>{t.logout}</button>}
        <a className="workspaceBack" href="#">{t.back} ↗</a>
      </div>
    </header>
    <main className="workspaceMain">
      <p className="eyebrow">PINOSYS / WORKSPACE</p><h1>{t.title}</h1><p className="lead">{t.subtitle}</p>
      {message && <p className="workspaceMessage" role="alert">{message}</p>}
      {!user ? <form className="workspacePanel authPanel" onSubmit={submitAuth}>
        <h2>{registerMode ? t.register : t.login}</h2>
        {registerMode && <><label>{t.name}<input required value={displayName} onChange={e=>setDisplayName(e.target.value)} /></label><label>{t.bootstrapToken}<input required type="password" autoComplete="off" value={bootstrapToken} onChange={e=>setBootstrapToken(e.target.value)} /></label></>}
        <label>{t.email}<input required type="email" value={email} onChange={e=>setEmail(e.target.value)} /></label>
        <label>{t.password}<input required type="password" minLength={12} value={password} onChange={e=>setPassword(e.target.value)} /></label>
        <button className="button buttonDark" disabled={busy}>{busy ? t.loading : t.submit}</button>
        <button type="button" className="textButton" onClick={()=>setRegisterMode(!registerMode)}>{registerMode ? t.login : t.register}</button>
      </form> : <>
        <section className="workspacePanel">
          <div className="workspaceSectionHead"><h2>{t.org}</h2><select value={orgId} onChange={e=>switchOrg(e.target.value)}><option value="">—</option>{orgs.map(o=><option key={o.id} value={o.id}>{o.name}</option>)}</select></div>
          {!orgs.length && <p>{t.noOrg}</p>}
          <form className="inlineForm" onSubmit={createOrg}><input required minLength={2} placeholder={t.orgNew} value={orgName} onChange={e=>setOrgName(e.target.value)} /><button className="button buttonDark" disabled={busy}>{t.createOrg}</button></form>
        </section>
        {orgId && <>
          <section className="workspacePanel">
            <h2>{t.projects}</h2>
            <form className="workspaceForm" onSubmit={createProject}>
              <label>{t.projectNew}<input required minLength={2} value={projectTitle} onChange={e=>setProjectTitle(e.target.value)} /></label>
              <label>{t.objective}<textarea value={projectObjective} onChange={e=>setProjectObjective(e.target.value)} /></label>
              <button className="button buttonDark" disabled={busy}>{t.createProject}</button>
            </form>
            <div className="workspaceList">{projects.map(p=><button key={p.id} className={p.id===projectId?"workspaceListItem selected":"workspaceListItem"} onClick={async()=>{setProjectId(p.id);const r=await api("/api/v1/research/records?project_id="+encodeURIComponent(p.id),{headers:{"X-Organization-Id":orgId}});if(r.ok)setRecords(await r.json());}}><strong>{p.title}</strong><span>{p.status}</span></button>)}</div>
            {!projects.length && <p>{t.empty}</p>}
          </section>
          {projectId && <section className="workspacePanel">
            <h2>{t.records}</h2>
            <form className="workspaceForm" onSubmit={createRecord}>
              <label>{t.recordNew}<input required minLength={2} value={recordTitle} onChange={e=>setRecordTitle(e.target.value)} /></label>
              <label>{t.content}<textarea value={recordContent} onChange={e=>setRecordContent(e.target.value)} /></label>
              <button className="button buttonDark" disabled={busy}>{t.createRecord}</button>
            </form>
            <div className="workspaceList">{records.map(r=><article className="workspaceListItem" key={r.id}>
              <strong>{r.title}</strong><span>{r.status}</span>
              {editingRecordId === r.id ? <form className="workspaceForm" onSubmit={event=>updateRecord(event,r.id)}>
                <label>{t.recordNew}<input required minLength={2} value={editTitle} onChange={e=>setEditTitle(e.target.value)} /></label>
                <label>{t.content}<textarea value={editContent} onChange={e=>setEditContent(e.target.value)} /></label>
                <label>{t.status}<select value={editStatus} onChange={e=>setEditStatus(e.target.value)}>
                  <option value="draft">draft</option><option value="in-progress">in-progress</option><option value="review">review</option><option value="final">final</option><option value="archived">archived</option>
                </select></label>
                <button className="button buttonDark" disabled={busy}>{t.save}</button>
                <button type="button" className="textButton" onClick={()=>setEditingRecordId("")}>{t.cancel}</button>
              </form> : <><p>{r.content}</p><button type="button" className="textButton" onClick={()=>{setEditingRecordId(r.id);setEditTitle(r.title);setEditContent(r.content);setEditStatus(r.status);}}>{t.edit}</button></>}
            </article>)}</div>
          </section>}
          <ResearchArtifactsPanel organizationId={orgId} projectId={projectId} csrf={csrf} locale={locale} />
          <section className="workspacePanel">
            <h2>{t.manager}</h2>
            <div className="workspaceList">{projections.map(p=><article className="workspaceListItem" key={p.id}><strong>{p.title}</strong><span>{t.source}: {p.source_product} · {t.status}: {p.status}</span><small>{p.source_record_id}</small></article>)}</div>
            {!projections.length && <p>{t.empty}</p>}
          </section>
        </>}
      </>}
    </main>
  </div>;
}
