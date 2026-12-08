import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { readPrefs, writePrefs } from "./prefs";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";

interface WordRow { word: string; count: number; p: number }
interface SiteData extends StudyData {
  test_rows: number;
  accuracy_test: { acc_unmasked: number; acc_a: number; acc_b: number; majority_acc_cohort: number };
  giveaway_words: string[];
  control_words: string[];
  figure3_dev: Record<string, WordRow[]>;
  sources: Record<string, string>;
}

const PREFS_KEY = "hyponly-word-inspector";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const pct = (x: number) => (x * 100).toFixed(2);
const thousands = (n: number) => n.toLocaleString("en-US");
let playback: Playback | undefined;

function el(tag: string, cls?: string, text?: string): HTMLElement {
  const e = document.createElement(tag);
  if (cls) e.className = cls;
  if (text !== undefined) e.textContent = text;
  return e;
}

function renderChart(data: SiteData): void {
  const a = data.accuracy_test;
  const bars = [
    { name: "Nothing deleted", v: a.acc_unmasked, hi: false },
    { name: "Control words deleted", v: a.acc_a, hi: false },
    { name: "Give-away words deleted", v: a.acc_b, hi: true },
    { name: "Majority label", v: a.majority_acc_cohort, hi: false },
  ];
  const chart = $("#chart");
  chart.replaceChildren();
  const table = el("table", "bars");
  const cap = el("caption", "visually-hidden", `Accuracy on ${thousands(data.test_rows)} SNLI test hypotheses`);
  table.append(cap);
  const head = el("thead");
  const hr = el("tr");
  hr.append(el("th", undefined, "Condition"), el("th", undefined, "Accuracy, percent"));
  head.append(hr);
  table.append(head);
  const body = el("tbody");
  bars.forEach((b, i) => {
    const tr = el("tr", b.hi ? "bar hi" : "bar");
    tr.dataset.step = String(i);
    const th = el("th", undefined, b.name);
    th.setAttribute("scope", "row");
    const td = el("td");
    const track = el("span", "track");
    const fill = el("span", "fill");
    fill.style.setProperty("--w", String(b.v));
    track.append(fill);
    td.append(track, el("span", "val", pct(b.v)));
    tr.append(th, td);
    body.append(tr);
  });
  table.append(body);
  chart.append(table);

  const rows = [...chart.querySelectorAll<HTMLElement>("tr.bar")];
  const playBtn = $<HTMLButtonElement>("#play");
  const pauseBtn = $<HTMLButtonElement>("#pause");
  const state = $("#playstate");
  const showUpTo = (i: number) => rows.forEach((r, j) => r.classList.toggle("dim", j > i));
  playback = new Playback(rows.length, 900, showUpTo, (s) => { state.textContent = s; });
  const syncMotion = () => {
    const reduce = reducedMotion.matches;
    playBtn.hidden = reduce;
    pauseBtn.hidden = reduce;
    state.hidden = reduce;
    if (reduce) showUpTo(rows.length - 1);
  };
  syncMotion();
  reducedMotion.addEventListener("change", syncMotion);
  playBtn.onclick = () => { showUpTo(0); playback!.reset(); playback!.play(); };
  pauseBtn.onclick = () => playback!.pause();
}

function renderLists(data: SiteData): void {
  const fill = (id: string, words: string[], struck: boolean) => {
    const box = $(id);
    box.replaceChildren();
    words.forEach((w, i) => {
      box.append(el("span", struck ? "w struck" : "w", w));
      if (i < words.length - 1) box.append(document.createTextNode(" "));
    });
  };
  fill("#giveaway-list", data.giveaway_words, true);
  fill("#control-list", data.control_words, false);
}

function wordIndex(data: SiteData): Map<string, WordRow & { label: string }> {
  const m = new Map<string, WordRow & { label: string }>();
  for (const [label, rows] of Object.entries(data.figure3_dev)) for (const r of rows) m.set(r.word, { ...r, label });
  return m;
}

function membership(data: SiteData, w: string): string {
  if (data.giveaway_words.includes(w)) return "give-away";
  if (data.control_words.includes(w)) return "control";
  return "neither";
}

function renderInspector(data: SiteData): void {
  const idx = wordIndex(data);
  const words = [...idx.keys()];
  const prefs = readPrefs(PREFS_KEY, { a: "Nobody", b: "tall" });
  const selA = $<HTMLSelectElement>("#word-a");
  const selB = $<HTMLSelectElement>("#word-b");
  for (const sel of [selA, selB]) {
    sel.replaceChildren();
    for (const [label, rows] of Object.entries(data.figure3_dev)) {
      const g = document.createElement("optgroup");
      g.label = label;
      for (const r of rows) { const o = document.createElement("option"); o.value = r.word; o.textContent = r.word; g.append(o); }
      sel.append(g);
    }
  }
  selA.value = words.includes(prefs.a) ? prefs.a : "Nobody";
  selB.value = words.includes(prefs.b) ? prefs.b : "tall";

  const card = (target: HTMLElement, w: string) => {
    const r = idx.get(w)!;
    const m = membership(data, w);
    target.replaceChildren();
    target.append(el("h3", m === "give-away" ? "card-word w struck" : "card-word w", w));
    const dl = el("dl", "pair-list");
    const add = (k: string, v: string) => dl.append(el("dt", undefined, k), el("dd", undefined, v));
    add("Leans toward", r.label);
    add("Occurrences in SNLI dev hypotheses", thousands(r.count));
    add(`p(${r.label} given ${w})`, r.p.toFixed(2));
    add("In our test extension", m === "give-away" ? "in the give-away list, deleted" : m === "control" ? "in the control list, deleted" : "in neither list, kept");
    target.append(dl);
  };
  const update = () => {
    card($("#card-a"), selA.value);
    card($("#card-b"), selB.value);
    const ra = idx.get(selA.value)!, rb = idx.get(selB.value)!;
    const note = $("#compare-note");
    if (ra.word === rb.word) note.textContent = "Both pickers show the same word.";
    else if (ra.label === rb.label) note.textContent = `Both lean toward ${ra.label}. ${ra.word} appears ${ra.count > rb.count ? "more" : ra.count < rb.count ? "less" : "as"} often${ra.count === rb.count ? " as" : " than"} ${rb.word} on SNLI dev.`;
    else note.textContent = `${ra.word} leans toward ${ra.label} and ${rb.word} toward ${rb.label}, so a model that sees either word gets a different hint.`;
    writePrefs(PREFS_KEY, { a: selA.value, b: selB.value });
  };
  selA.onchange = update;
  selB.onchange = update;
  update();

  $<HTMLButtonElement>("#export").onclick = () => {
    const rec = (w: string) => { const r = idx.get(w)!; return { word: w, label: r.label, dev_count: r.count, p: r.p, list: membership(data, w) }; };
    downloadJson("word-card.json", { kind: "figure3 word card", source: "results/baseline/baseline.json#/figure3", words: [rec(selA.value), rec(selB.value)] }, data, ["C9", "C15"]);
  };
}

function render(data: SiteData): void {
  renderChart(data);
  renderLists(data);
  renderInspector(data);
  $("#provenance").textContent = `Data file sha256 ${data.data_sha256}, package version ${data.package_version}.`;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as SiteData;
    if (!data.accuracy_test || !data.figure3_dev || !Array.isArray(data.giveaway_words)) throw new Error("unexpected data shape");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
