import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface BenchRow { key: string; name: string; how: string; rate: string; claim: string; evidence: string }

const PREFS_KEY = "integer-forcing-bench";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const SVG = "http://www.w3.org/2000/svg";

let data: StudyData;
let rows: BenchRow[] = [];
let pick = { a: "if_exact", b: "if_lll" };
let walkAt = -1;
let playback: Playback | undefined;

function el<K extends keyof HTMLElementTagNameMap>(tag: K, text?: string, cls?: string): HTMLElementTagNameMap[K] {
  const node = document.createElement(tag);
  if (text !== undefined) node.textContent = text;
  if (cls) node.className = cls;
  return node;
}

function svg(tag: string, attrs: Record<string, string | number>, text?: string): SVGElement {
  const node = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) node.setAttribute(k, String(v));
  if (text !== undefined) node.textContent = text;
  return node;
}

function fillClaims(): void {
  const byId = new Map(data.claims.map((c) => [c.id, c]));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((node) => {
    const c = byId.get(node.dataset.claim!);
    node.textContent = c ? c.text : "";
  });
  const list = document.querySelector("#evidence")!;
  list.replaceChildren(...data.claims.map((c) => {
    const li = el("li");
    li.append(el("span", c.id, "cid"), document.createTextNode(" " + c.text));
    return li;
  }));
}

function buildPicker(side: "a" | "b"): void {
  const box = document.querySelector(`#pick-${side}`)!;
  box.replaceChildren(...rows.map((r) => {
    const label = el("label", undefined, "choice");
    const input = el("input");
    input.type = "radio";
    input.name = `pick-${side}`;
    input.value = r.key;
    input.dataset.receiver = `${side}-${r.key}`;
    input.checked = pick[side] === r.key;
    input.addEventListener("change", () => { pick = { ...pick, [side]: r.key }; writePrefs(PREFS_KEY, pick); drawAll(); });
    label.append(input, el("span", r.name));
    return label;
  }));
}

function drawRuler(): void {
  const ruler = document.querySelector<SVGSVGElement>("#ruler")!;
  ruler.querySelectorAll(".plot").forEach((n) => n.remove());
  const g = svg("g", { class: "plot" });
  // Draw in CSS pixels of the box the ruler sits in, so labels keep their size on a phone.
  const w = Math.round(Math.min(720, Math.max(320, ruler.parentElement!.clientWidth || 720)));
  ruler.setAttribute("viewBox", `0 0 ${w} 210`);
  const x0 = 40, x1 = w - 30, axisY = 150, maxBits = 7;
  const x = (v: number) => x0 + (v / maxBits) * (x1 - x0);
  for (let b = 0; b <= maxBits; b++) {
    g.append(svg("line", { x1: x(b), x2: x(b), y1: 10, y2: axisY, class: "grid" }));
    g.append(svg("text", { x: x(b), y: axisY + 22, class: "tick", "text-anchor": "middle" }, String(b)));
  }
  g.append(svg("line", { x1: x0, x2: x1, y1: axisY, y2: axisY, class: "axis" }));
  g.append(svg("text", { x: x1, y: axisY + 46, class: "tick", "text-anchor": "end" }, "bits per complex channel use"));
  // One lane per receiver, so the three receivers near 6 bits never print over each other.
  rows.forEach((r, i) => {
    const chosen = r.key === pick.a || r.key === pick.b;
    const lit = chosen || walkAt === i;
    const cx = x(Number(r.rate));
    const lane = 22 + i * 26;
    g.append(svg("circle", { cx, cy: lane, r: chosen ? 7 : 6, class: lit ? "dot on" : "dot" }));
    const side = r.key === pick.a ? "A: " : r.key === pick.b ? "B: " : "";
    const left = cx > w * 0.42;
    g.append(svg("text", { x: left ? cx - 14 : cx + 14, y: lane + 4, class: lit ? "dot-label on" : "dot-label", "text-anchor": left ? "end" : "start" }, `${side}${r.name} ${r.rate}`));
  });
  ruler.append(g);
}

function drawCompare(): void {
  const box = document.querySelector("#compare")!;
  const panels = (["a", "b"] as const).map((side) => {
    const r = rows.find((row) => row.key === pick[side])!;
    const panel = el("div", undefined, "panel");
    panel.dataset.side = side;
    panel.append(el("h3", `Receiver ${side.toUpperCase()}: ${r.name}`), el("p", r.how));
    const dl = el("dl", undefined, "pair-list");
    dl.append(el("dt", "1 percent outage rate"), el("dd", `${r.rate} bits per complex channel use`, "fig"));
    dl.append(el("dt", "Evidence"), el("dd", r.evidence, "path"));
    dl.append(el("dt", "Claim"), el("dd", r.claim));
    panel.append(dl);
    return panel;
  });
  const a = rows.find((r) => r.key === pick.a)!, b = rows.find((r) => r.key === pick.b)!;
  const verdict = el("p", a.key === b.key ? "Both sides hold the same receiver." :
    Number(a.rate) > Number(b.rate) ? `${a.name} sits above ${b.name} on this setting.` :
    Number(a.rate) < Number(b.rate) ? `${b.name} sits above ${a.name} on this setting.` : `${a.name} and ${b.name} show the same rounded rate.`, "verdict");
  verdict.id = "verdict";
  box.replaceChildren(...panels, verdict);
}

function drawAll(): void { drawRuler(); drawCompare(); }

function setupPlayback(): void {
  const play = document.querySelector<HTMLButtonElement>("#play")!;
  const pause = document.querySelector<HTMLButtonElement>("#pause")!;
  const state = document.querySelector<HTMLElement>("#playstate")!;
  const order = rows.map((_, i) => i).sort((i, j) => Number(rows[i].rate) - Number(rows[j].rate));
  playback = new Playback(order.length, 700, (i) => { walkAt = order[i]; drawRuler(); },
    (s) => { state.textContent = s; if (s === "done") { walkAt = -1; drawRuler(); } });
  const sync = () => { play.hidden = reducedMotion.matches; pause.hidden = reducedMotion.matches; state.hidden = reducedMotion.matches; };
  sync();
  reducedMotion.addEventListener("change", sync);
  play.onclick = () => { playback!.reset(); playback!.play(); };
  pause.onclick = () => playback!.pause();
}

function exportComparison(): void {
  const a = rows.find((r) => r.key === pick.a)!, b = rows.find((r) => r.key === pick.b)!;
  downloadJson("integer-forcing-comparison.json", {
    setting: { antennas: "2 by 2", channel: "i.i.d. complex Rayleigh", snr_db: "20", draws: "10,000", measure: "1 percent outage rate, bits per complex channel use" },
    receivers: [a, b].map((r) => ({ key: r.key, name: r.name, rate: r.rate, evidence: r.evidence })),
  }, data, ["C5"]);
}

function render(d: StudyData): void {
  data = d;
  rows = d.bench as BenchRow[];
  const saved = readPrefs(PREFS_KEY, pick);
  const keys = new Set(rows.map((r) => r.key));
  pick = { a: keys.has(saved.a) ? saved.a : "if_exact", b: keys.has(saved.b) ? saved.b : "if_lll" };
  fillClaims();
  buildPicker("a");
  buildPicker("b");
  drawAll();
  let lastWidth = 0;
  new ResizeObserver((entries) => {
    const now = Math.round(entries[0].contentRect.width);
    if (now !== lastWidth) { lastWidth = now; drawRuler(); }
  }).observe(document.querySelector(".ruler-fig .scroll-region")!);
  setupPlayback();
  document.querySelector<HTMLButtonElement>("#export")!.onclick = exportComparison;
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const d = await loadData();
    if (!Array.isArray(d.bench) || d.bench.length !== 5) throw new Error("bench rows missing");
    render(d);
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
