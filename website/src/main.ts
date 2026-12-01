import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface Line { code: string; sbfl_slot: number; rerank_slot: number; buggy: boolean; sus: number; entropy: number }
interface Case { bug: string; project: string; k4: [number, number]; outcome: Outcome; source_sha256: string; window: Line[] }
type Outcome = "rerank_only" | "sbfl_only" | "both" | "neither";
interface Site extends StudyData {
  claims: { id: string; text: string; label: string; display_values: string[] }[];
  chart: { n: number; rerank: number; sbfl: number; shuffle: number; can_score: number };
  example: string;
  cases: Case[];
}

const PREFS_KEY = "study-074-bench";
const OUTCOMES: Outcome[] = ["rerank_only", "sbfl_only", "both", "neither"];
const SVG = "http://www.w3.org/2000/svg";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;

const el = <K extends keyof HTMLElementTagNameMap>(tag: K, cls?: string, text?: string): HTMLElementTagNameMap[K] => {
  const node = document.createElement(tag);
  if (cls) node.className = cls;
  if (text !== undefined) node.textContent = text;
  return node;
};

// A number reaches the page only if it is one of the named claim's display values.
function backed(data: Site, claimId: string, value: string): string {
  const claim = data.claims.find((c) => c.id === claimId);
  if (!claim || !claim.display_values.includes(value)) throw new Error(`${value} is not a display value of ${claimId}`);
  return value;
}

function ordinal(slot: number): string {
  return ["first", "second", "third", "fourth"][slot - 1] ?? "outside the window";
}

function verdictFor(c: Case): string {
  const [sbfl, rerank] = c.k4;
  if (!c.window.some((l) => l.buggy)) return "No line in this window is flagged buggy, so neither order can put a buggy line first.";
  const where = (rank: number) => (rank <= c.window.length ? `${ordinal(rank)}` : "below the window");
  return `SBFL order: first buggy line ${where(sbfl)}. Re-rank: first buggy line ${where(rerank)}.`;
}

function renderWindow(host: HTMLElement, c: Case): void {
  host.replaceChildren();
  if (c.window.length === 0) { host.append(el("p", "meta", "The released entropy file for this bug is empty.")); return; }
  const cols = el("div", "cols");
  const maxSus = Math.max(...c.window.map((l) => l.sus)) || 1;
  const maxEnt = Math.max(...c.window.map((l) => l.entropy)) || 1;
  const column = (side: "sbfl" | "rerank") => {
    const col = el("div", `col ${side}`);
    col.append(el("p", "col-h", side === "sbfl" ? "SBFL order" : "Re-rank"));
    const list = el("ol", "rows");
    const ordered = [...c.window].sort((a, b) => (side === "sbfl" ? a.sbfl_slot - b.sbfl_slot : a.rerank_slot - b.rerank_slot));
    for (const line of ordered) {
      const slot = side === "sbfl" ? line.sbfl_slot : line.rerank_slot;
      const other = side === "sbfl" ? line.rerank_slot : line.sbfl_slot;
      const li = el("li", `row${line.buggy ? " buggy" : ""}`);
      li.dataset.line = String(line.sbfl_slot);
      li.dataset.slot = String(slot);
      li.append(el("span", "slot", String(slot)));
      const body = el("div", "row-body");
      body.append(el("code", "src", line.code));
      const meta = el("p", "row-meta");
      if (line.buggy) meta.append(el("span", "tag", "buggy line"));
      meta.append(el("span", "moved", side === "sbfl" ? `re-rank slot ${other}` : `SBFL slot ${other}`));
      body.append(meta);
      const bar = el("div", `bar ${side}`);
      bar.setAttribute("aria-hidden", "true");
      const fill = el("span", "fill");
      fill.style.inlineSize = `${Math.max(4, ((side === "sbfl" ? line.sus / maxSus : line.entropy / maxEnt) * 100))}%`;
      bar.append(fill);
      body.append(bar);
      li.append(body);
      list.append(li);
    }
    col.append(list);
    col.append(el("p", "bar-key", side === "sbfl" ? "Bar: SBFL score against the window's highest" : "Bar: entropy against the window's highest"));
    return col;
  };
  const wires = document.createElementNS(SVG, "svg");
  wires.setAttribute("class", "wires");
  wires.setAttribute("aria-hidden", "true");
  cols.append(column("sbfl"), wires, column("rerank"));
  host.append(cols);
  const draw = () => drawWires(cols, wires as SVGSVGElement, c);
  new ResizeObserver(draw).observe(cols);
  requestAnimationFrame(draw);
}

function drawWires(cols: HTMLElement, svg: SVGSVGElement, c: Case): void {
  svg.replaceChildren();
  const box = svg.getBoundingClientRect();
  if (box.width === 0 || getComputedStyle(svg).display === "none") return;
  svg.setAttribute("viewBox", `0 0 ${box.width} ${box.height}`);
  const centre = (side: string, slot: number) => {
    const row = cols.querySelector<HTMLElement>(`.col.${side} li[data-slot="${slot}"] .src`);
    if (!row) return 0;
    const r = row.getBoundingClientRect();
    return r.top + Math.min(r.height / 2, 14) - box.top;
  };
  for (const line of [...c.window].sort((a, b) => Number(a.buggy) - Number(b.buggy))) {
    const y1 = centre("sbfl", line.sbfl_slot), y2 = centre("rerank", line.rerank_slot), w = box.width;
    const path = document.createElementNS(SVG, "path");
    path.setAttribute("d", `M 0 ${y1} C ${w / 2} ${y1}, ${w / 2} ${y2}, ${w} ${y2}`);
    path.setAttribute("class", line.buggy ? "wire buggy" : "wire");
    path.dataset.line = String(line.sbfl_slot);
    svg.append(path);
  }
}

function render(data: Site): void {
  for (const node of document.querySelectorAll<HTMLElement>("[data-claim]")) {
    const claim = data.claims.find((c) => c.id === node.dataset.claim);
    if (!claim) throw new Error(`missing claim ${node.dataset.claim}`);
    node.textContent = claim.text + " ";
    const ref = el("a", "ref", claim.id);
    ref.href = "#evidence-h";
    ref.setAttribute("aria-label", `Evidence for claim ${claim.id}`);
    node.append(ref);
  }
  for (const node of document.querySelectorAll<HTMLElement>("[data-dv]")) {
    const [id, value] = node.dataset.dv!.split(":");
    node.textContent = backed(data, id, value);
  }

  const example = data.cases.find((c) => c.bug === data.example)!;
  document.querySelector("#ex-bug")!.textContent = example.bug;
  renderWindow(document.querySelector<HTMLElement>("#ex-window")!, example);

  const chart = document.querySelector<HTMLElement>("#chart")!;
  const n = Number(backed(data, "C1", String(data.chart.n)));
  const band = `${(Number(backed(data, "C6", String(data.chart.can_score))) / n) * 100}%`;
  const rows: [string, number, string, string][] = [
    ["Re-rank of the SBFL top lines", data.chart.rerank, backed(data, "C1", String(data.chart.rerank)), "accent"],
    ["SBFL order", data.chart.sbfl, backed(data, "C1", String(data.chart.sbfl)), "neutral"],
    ["Random order inside the window, expected", data.chart.shuffle, backed(data, "C5", String(data.chart.shuffle)), "floor"],
  ];
  chart.replaceChildren(...rows.map(([label, value, shown, kind]) => {
    const row = el("div", "chart-row");
    row.append(el("p", "chart-label", label));
    const track = el("div", "track");
    track.setAttribute("aria-hidden", "true");
    track.style.setProperty("--can-score", band);
    const bar = el("span", `bar-fill ${kind}`);
    bar.style.inlineSize = `${(value / n) * 100}%`;
    track.append(el("span", "band"), bar);
    row.append(track, el("p", "chart-value", `${shown} of ${n}`));
    return row;
  }));

  const evidence = document.querySelector<HTMLElement>("#evidence")!;
  evidence.replaceChildren(...data.claims.flatMap((c) => [el("dt", "", c.id), el("dd", "", c.label)]));
  document.querySelector("#data-sha")!.textContent = data.data_sha256;
  setupBench(data);
}

function setupBench(data: Site): void {
  const select = document.querySelector<HTMLSelectElement>("#case")!;
  const radios = [...document.querySelectorAll<HTMLInputElement>('input[name="outcome"]')];
  const title = document.querySelector<HTMLElement>("#case-title")!;
  const verdict = document.querySelector<HTMLElement>("#verdict")!;
  const host = document.querySelector<HTMLElement>("#bench-window")!;
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const playState = document.querySelector<HTMLElement>("#playstate")!;
  const exportStatus = document.querySelector<HTMLElement>("#export-status")!;
  const saved = readPrefs<{ outcome: string; bug: string }>(PREFS_KEY, { outcome: "rerank_only", bug: "" });
  let outcome: Outcome = OUTCOMES.includes(saved.outcome as Outcome) ? (saved.outcome as Outcome) : "rerank_only";
  let current: Case | undefined;

  const highlight = (step: number | null) => {
    for (const node of host.querySelectorAll<HTMLElement>("[data-line]")) node.classList.remove("lit");
    if (step === null || !current) return;
    const line = current.window.find((l) => l.rerank_slot === step + 1);
    if (!line) return;
    for (const node of host.querySelectorAll<HTMLElement>(`[data-line="${line.sbfl_slot}"]`)) node.classList.add("lit");
  };
  const playback = new Playback(4, 700, (i) => highlight(i), (s) => {
    playState.textContent = s;
    play.textContent = s === "playing" ? "Pause" : s === "done" ? "Replay" : "Play the re-rank";
  });
  play.hidden = reducedMotion.matches;
  reducedMotion.addEventListener("change", () => { play.hidden = reducedMotion.matches; });
  play.addEventListener("click", () => {
    if (play.textContent === "Pause") { playback.pause(); return; }
    if (play.textContent === "Replay") playback.reset();
    playback.play();
  });

  const showCase = (bug: string) => {
    current = data.cases.find((c) => c.bug === bug);
    if (!current) return;
    select.value = bug;
    title.textContent = `${current.bug}, ${current.project}`;
    verdict.textContent = verdictFor(current);
    renderWindow(host, current);
    playback.pause();
    playState.textContent = "ready";
    play.textContent = "Play the re-rank";
    writePrefs(PREFS_KEY, { outcome, bug });
  };
  const fillSelect = (keep?: string) => {
    const list = data.cases.filter((c) => c.outcome === outcome);
    select.replaceChildren(...list.map((c) => { const o = el("option", "", c.bug); o.value = c.bug; return o; }));
    showCase(list.some((c) => c.bug === keep) ? keep! : list[0].bug);
  };
  for (const r of radios) {
    r.checked = r.value === outcome;
    r.addEventListener("change", () => { if (r.checked) { outcome = r.value as Outcome; fillSelect(); } });
  }
  select.addEventListener("change", () => showCase(select.value));
  const segs = [...document.querySelectorAll<HTMLButtonElement>(".show .seg")];
  for (const seg of segs) seg.addEventListener("click", () => {
    for (const other of segs) other.setAttribute("aria-pressed", String(other === seg));
    host.dataset.show = seg.dataset.show;
  });
  host.dataset.show = "sbfl";
  document.querySelector("#export")!.addEventListener("click", () => {
    if (!current) return;
    downloadJson(`case-${current.bug}.json`, {
      kind: "study-074 bench case",
      rule: "first buggy line rank; window = SBFL top 4 by sus_score; re-rank by 0.6 x sus_score + 0.4 x entropy (released rq1_fl.py weights)",
      case: { bug: current.bug, project: current.project, outcome: current.outcome, source_sha256: current.source_sha256,
        first_hit: { sbfl: current.k4[0], rerank: current.k4[1] }, window: current.window },
    }, data, ["C1", "C2"]);
    exportStatus.textContent = `Exported case-${current.bug}.json with the data file's sha256 and claim ids`;
  });
  fillSelect(saved.bug);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Site;
    if (!Array.isArray(data.cases) || !data.chart) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
for (const d of document.querySelectorAll("details")) d.addEventListener("toggle", () => window.dispatchEvent(new Event("resize")));
void start();
