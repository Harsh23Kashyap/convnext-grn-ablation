import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Case {
  file: string; target: number; pred_on: number; pred_off: number;
  cos_on_blocks: number[]; cos_off_blocks: number[]; grn_in_out: [number, number][];
}
interface Data extends StudyData { cases: Case[]; classes: Record<string, string>; run_sha256: string }
type View = "ablation" | "mechanism";

const PREFS_KEY = "convnextv2-grn-viewer";
const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;
const f3 = (x: number) => x.toFixed(3);
const mean = (xs: number[]) => xs.reduce((a, b) => a + b, 0) / xs.length;

let state = { file: "", view: "ablation" as View, pinned: "" };
let current = -1;
let playback: Playback | undefined;

function caseLabel(d: Data, c: Case): string {
  return `${d.classes[c.file.split("/")[0]]}, ${c.file.split("/")[1].replace(".JPEG", "")}`;
}
function series(c: Case, view: View): [number[], number[]] {
  return view === "ablation" ? [c.cos_on_blocks, c.cos_off_blocks] : [c.grn_in_out.map((p) => p[1]), c.grn_in_out.map((p) => p[0])];
}

const compactLadder = matchMedia("(max-width: 760px)");

function ladder(d: Data, c: Case, pin: Case | undefined, view: View): string {
  const compact = compactLadder.matches;
  const W = compact ? 260 : 640;
  const top = 28, row = compact ? 33 : 30;
  const left = 84, right = 24, max = 0.5;
  const H = top + row * 12 + 28;
  const x = (v: number) => left + (Math.min(v, max) / max) * (W - left - right);
  const [hi, lo] = series(c, view);
  const pins = pin ? series(pin, view) : undefined;
  let s = `<svg class="${compact ? "compact-ladder" : ""}" viewBox="0 0 ${W} ${H}" role="img" aria-labelledby="ladder-title"><title id="ladder-title">Channel cosine distance per block for ${caseLabel(d, c)}</title>`;
  for (const t of [0, 0.1, 0.2, 0.3, 0.4, 0.5]) {
    s += `<line class="grid-line" x1="${x(t)}" x2="${x(t)}" y1="${top - 8}" y2="${H - 24}"/><text class="axis-label" x="${x(t)}" y="${H - 8}" text-anchor="middle">${t.toFixed(1)}</text>`;
  }
  for (let b = 0; b < 12; b++) {
    const y = top + row * b + row / 2;
    const cls = current < 0 ? "rung" : b === current ? "rung current" : b < current ? "rung" : "rung dim";
    s += `<g class="${cls}"><text class="rung-label" x="${left - 12}" y="${y + 4}" text-anchor="end">block ${b + 1}</text>`;
    s += `<line class="gap-line" x1="${x(lo[b])}" x2="${x(hi[b])}" y1="${y}" y2="${y}"/>`;
    if (pins) s += `<circle class="mark-pin" cx="${x(pins[0][b])}" cy="${y}" r="7"/><rect class="mark-pin" x="${x(pins[1][b]) - 6}" y="${y - 6}" width="12" height="12"/>`;
    s += `<circle class="mark-off" cx="${x(lo[b])}" cy="${y}" r="5.5"/><circle class="mark-on" cx="${x(hi[b])}" cy="${y}" r="6"/></g>`;
  }
  return s + "</svg>";
}

function names(view: View): [string, string] {
  return view === "ablation" ? ["GRN on", "GRN off"] : ["GRN output", "GRN input"];
}

function renderCase(d: Data): void {
  const c = d.cases.find((k) => k.file === state.file) ?? d.cases[0];
  const pin = d.cases.find((k) => k.file === state.pinned && k.file !== c.file);
  const [hi, lo] = series(c, state.view);
  const [hiName, loName] = names(state.view);
  const ok = (p: number) => (p === c.target ? "correct" : `wrong (ImageNet index ${p})`);
  $("#case-facts").innerHTML =
    `<p><strong>${caseLabel(d, c)}</strong>, target ImageNet index ${c.target}</p>` +
    `<p>Prediction with GRN on: ${ok(c.pred_on)}. With GRN off: ${ok(c.pred_off)}.</p>` +
    `<p>Mean over 12 blocks: ${hiName} <span class="num on-ink">${f3(mean(hi))}</span>, ${loName} <span class="num">${f3(mean(lo))}</span>.</p>`;
  $("#ladder").innerHTML = ladder(d, c, pin, state.view);
  $("#ladder-caption").innerHTML =
    `<span class="key"><svg viewBox="0 0 14 14" aria-hidden="true"><circle class="mark-on" cx="7" cy="7" r="6"/></svg>${hiName}</span>` +
    `<span class="key"><svg viewBox="0 0 14 14" aria-hidden="true"><circle class="mark-off" cx="7" cy="7" r="5"/></svg>${loName}</span>` +
    (state.view === "ablation" ? "Channel cosine distance at the fc2 input of each block, measured for this image." : "Channel cosine distance just before and just after GRN in the same pass, GRN on.") +
    (current >= 0 ? ` Block ${current + 1}: ${hiName} ${f3(hi[current])}, ${loName} ${f3(lo[current])}.` : "");
  const pinBtn = $<HTMLButtonElement>("#pin");
  pinBtn.textContent = state.pinned ? "Clear comparison" : "Pin for comparison";
  if (pin) {
    const [phi, plo] = series(pin, state.view);
    $("#compare").innerHTML = `<p>Compared with <strong>${caseLabel(d, pin)}</strong> (outline marks): ${hiName} mean ${f3(mean(phi))} against ${f3(mean(hi))}, ${loName} mean ${f3(mean(plo))} against ${f3(mean(lo))}.</p>`;
  } else {
    $("#compare").innerHTML = `<p class="muted">${state.pinned ? "The pinned image is the one shown; pick another image to compare." : "No comparison pinned. Pin this image, then pick another."}</p>`;
  }
}

function render(d: Data): void {
  const saved = readPrefs(PREFS_KEY, state);
  state = {
    file: d.cases.some((c) => c.file === saved.file) ? saved.file : d.cases[0].file,
    view: saved.view === "mechanism" ? "mechanism" : "ablation",
    pinned: d.cases.some((c) => c.file === saved.pinned) ? saved.pinned : "",
  };
  const first = d.cases[0];
  $("#saved-case").innerHTML =
    `<p class="muted">Saved example</p><p><strong>${caseLabel(d, first)}</strong>: mean distance ${f3(mean(first.cos_on_blocks))} with GRN on, ${f3(mean(first.cos_off_blocks))} off; ` +
    `prediction ${first.pred_on === first.target ? "correct" : "wrong"} with GRN on, ${first.pred_off === first.target ? "correct" : "wrong"} off.</p>`;
  const sel = $<HTMLSelectElement>("#case");
  sel.innerHTML = d.cases.map((c) => `<option value="${c.file}">${caseLabel(d, c)}</option>`).join("");
  sel.value = state.file;
  document.querySelectorAll<HTMLInputElement>("input[name=view]").forEach((r) => (r.checked = r.value === state.view));
  const save = () => writePrefs(PREFS_KEY, state);
  compactLadder.onchange = () => renderCase(d);
  sel.onchange = () => { state.file = sel.value; save(); renderCase(d); };
  document.querySelectorAll<HTMLInputElement>("input[name=view]").forEach((r) => (r.onchange = () => { state.view = r.value as View; save(); renderCase(d); }));
  $("#pin").onclick = () => { state.pinned = state.pinned ? "" : state.file; save(); renderCase(d); };
  const playBtn = $<HTMLButtonElement>("#play"), pauseBtn = $<HTMLButtonElement>("#pause");
  const syncMotion = () => { playBtn.hidden = reducedMotion.matches; pauseBtn.hidden = reducedMotion.matches; };
  syncMotion();
  reducedMotion.addEventListener("change", () => { playback?.pause(); current = -1; syncMotion(); renderCase(d); });
  playback = new Playback(12, 450, (i) => { current = i; renderCase(d); }, (s) => {
    $("#playstate").textContent = s;
    if (s === "done") { current = -1; renderCase(d); }
  });
  playBtn.onclick = () => { if (current < 0) playback!.jump(0); playback!.play(); };
  pauseBtn.onclick = () => playback!.pause();
  $("#export").onclick = () => {
    const c = d.cases.find((k) => k.file === state.file)!;
    downloadJson(`convnextv2-grn-case-${c.file.split("/")[1].replace(".JPEG", "")}.json`,
      { kind: "grn-case", run_sha256: d.run_sha256, view: state.view, case: c, class_name: d.classes[c.file.split("/")[0]],
        mean_on: mean(c.cos_on_blocks), mean_off: mean(c.cos_off_blocks) }, d, ["C1", "C3", "C4"]);
  };
  $("#provenance").textContent = `Data version ${d.package_version}, data sha256 ${d.data_sha256}, run file sha256 ${d.run_sha256}.`;
  renderCase(d);
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = (await loadData()) as Data;
    if (!Array.isArray(data.cases) || data.cases.length === 0 || !data.classes) throw new Error("no cases");
    render(data);
    app.hidden = false;
    app.setAttribute("data-ready", "");
    status.setAttribute("aria-busy", "false");
    status.textContent = "Saved results loaded";
  } catch {
    status.setAttribute("aria-busy", "false");
    status.textContent = "";
    app.hidden = true;
    errorBox.hidden = false;
  }
}

document.querySelector("#retry")!.addEventListener("click", () => void start());
void start();
