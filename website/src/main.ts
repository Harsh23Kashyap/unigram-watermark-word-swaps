import "./base.css";
import "./site.css";
import { loadData, type StudyData } from "./data";
import { downloadJson } from "./export";
import { Playback, reducedMotion } from "./playback";
import { readPrefs, writePrefs } from "./prefs";

interface Cell { z_unigram: number; z_k2: number; n_unigram: number; n_k2: number; green_unigram: number; green_k2: number }
interface Case { idx: number; prompt: string; text_unigram: string; text_k2: string; conditions: Record<string, Cell>; chart: { d_unigram: number; d_k2: number } }
interface Site extends StudyData { conditions: { key: string; name: string }[]; margin_z: number; cases: Case[] }

const PREFS_KEY = "green-tally-prefs";
const PLAY_STEPS = ["retok@0.0", "swap@0.1", "swap@0.3", "swap@0.5"];
const SVG = "http://www.w3.org/2000/svg";

const status = document.querySelector<HTMLElement>("#status")!;
const errorBox = document.querySelector<HTMLElement>("#error")!;
const app = document.querySelector<HTMLElement>("#app")!;
const $ = <T extends HTMLElement>(sel: string) => document.querySelector<T>(sel)!;

const fmt = (z: number) => z.toFixed(2).replace(/^-(0\.00)$/, "$1");
const signed = (d: number) => (d > 0 ? "+" : "") + fmt(d);

function svg(tag: string, attrs: Record<string, string | number>): SVGElement {
  const el = document.createElementNS(SVG, tag);
  for (const [k, v] of Object.entries(attrs)) el.setAttribute(k, String(v));
  return el;
}

// One tally: n scored tokens as squares in rows of 20, the first `green` filled. It shows a count, not positions.
function tally(green: number, n: number, method: "unigram" | "k2", label: string): HTMLElement {
  const fig = document.createElement("div");
  fig.className = `tally tally-${method}`;
  const cols = 20, size = 8, gap = 2, rows = Math.ceil(n / cols);
  const s = svg("svg", { viewBox: `0 0 ${cols * (size + gap)} ${rows * (size + gap)}`, role: "img", "aria-label": `${label}: ${green} green of ${n} scored tokens` });
  for (let i = 0; i < n; i++) {
    const x = (i % cols) * (size + gap), y = Math.floor(i / cols) * (size + gap);
    s.appendChild(svg("rect", { x: x + 0.5, y: y + 0.5, width: size - 1, height: size - 1, rx: 1, class: i < green ? "tick on" : "tick off" }));
  }
  const cap = document.createElement("p");
  cap.className = "tally-label";
  cap.innerHTML = `<span class="method">${label}</span> <span class="num">${green}</span> green of <span class="num">${n}</span>`;
  fig.append(s, cap);
  return fig;
}

function tallies(target: HTMLElement, c: Case, a: string, b: string, names: Map<string, string>): void {
  const ca = c.conditions[a], cb = c.conditions[b];
  const short = (k: string) => names.get(k)!.split(" (")[0].toLowerCase();
  target.replaceChildren(
    tally(ca.green_unigram, ca.n_unigram, "unigram", `Unigram, ${short(a)}`),
    tally(cb.green_unigram, cb.n_unigram, "unigram", `Unigram, ${short(b)}`),
    tally(ca.green_k2, ca.n_k2, "k2", `K = 2, ${short(a)}`),
    tally(cb.green_k2, cb.n_k2, "k2", `K = 2, ${short(b)}`),
  );
}

// Dot strip: change in z per text, Unigram above and K = 2 below; equal values stack upward.
function chart(target: HTMLElement, data: Site, selected: number): void {
  const W = 720, left = 96, right = 24, lo = -9.5, hi = 1, r = 3.6, step = 7.6;
  const x = (v: number) => left + ((v - lo) / (hi - lo)) * (W - left - right);
  const stackFor = (vals: number[]) => { const seen = new Map<number, number>(); return vals.map((v) => { const b = Math.round(v / 0.25); const k = seen.get(b) ?? 0; seen.set(b, k + 1); return k; }); };
  const uVals = data.cases.map((c) => c.chart.d_unigram), kVals = data.cases.map((c) => c.chart.d_k2);
  const uStack = stackFor(uVals), kStack = stackFor(kVals);
  const uTop = Math.max(...uStack) + 1, kTop = Math.max(...kStack) + 1;
  const uBase = 24 + uTop * step, kBase = uBase + 48 + kTop * step, H = kBase + 44;
  const s = svg("svg", { viewBox: `0 0 ${W} ${H}`, role: "img", "aria-label": "Dot strip: Unigram changes stack at zero inside the margin band; K = 2 changes spread far below zero" });
  s.appendChild(svg("rect", { x: x(-data.margin_z), y: 8, width: x(data.margin_z) - x(-data.margin_z), height: kBase - 2, class: "band" }));
  for (const t of [-9, -6, -3, 0]) {
    s.appendChild(svg("line", { x1: x(t), x2: x(t), y1: 8, y2: kBase + 6, class: t === 0 ? "zero" : "grid" }));
    const lab = svg("text", { x: x(t), y: kBase + 24, "text-anchor": "middle", class: "axis" });
    lab.textContent = String(t);
    s.appendChild(lab);
  }
  const axisTitle = svg("text", { x: (left + W - right) / 2, y: kBase + 40, "text-anchor": "middle", class: "axis" });
  axisTitle.textContent = "change in z";
  s.appendChild(axisTitle);
  for (const [name, base, cls] of [["Unigram", uBase, "u"], ["K = 2", kBase, "k"]] as const) {
    const t = svg("text", { x: 8, y: base - 2, class: `row-label ${cls}` });
    t.textContent = name;
    s.appendChild(t);
    s.appendChild(svg("line", { x1: left - 8, x2: W - right, y1: base + r + 1, y2: base + r + 1, class: "baseline" }));
  }
  data.cases.forEach((c, i) => {
    const sel = c.idx === selected;
    const cu = svg("circle", { cx: x(uVals[i]), cy: uBase - uStack[i] * step, r, class: sel ? "dot u sel" : "dot u" });
    const ck = svg("rect", { x: x(kVals[i]) - r, y: kBase - kStack[i] * step - r, width: 2 * r, height: 2 * r, class: sel ? "dot k sel" : "dot k" });
    s.append(cu, ck);
  });
  target.replaceChildren(s);
}

function render(raw: StudyData): void {
  const data = raw as Site;
  if (!Array.isArray(data.cases) || !data.cases.length || !Array.isArray(data.conditions)) throw new Error("unexpected data shape");
  const claims = new Map(data.claims.map((c) => [c.id, c] as const));
  document.querySelectorAll<HTMLElement>("[data-claim]").forEach((el) => {
    const c = claims.get(el.dataset.claim!) as { id: string; text: string; label?: string } | undefined;
    if (!c) throw new Error(`claim ${el.dataset.claim} missing`);
    el.innerHTML = "";
    const text = document.createElement("span");
    text.textContent = c.text + " ";
    const tag = document.createElement("span");
    tag.className = "evidence-label";
    tag.textContent = `${c.id}, ${c.label ?? ""}`;
    el.append(text, tag);
  });

  const names = new Map(data.conditions.map((c) => [c.key, c.name] as const));
  const byIdx = new Map(data.cases.map((c) => [c.idx, c] as const));
  const caseSel = $<HTMLSelectElement>("#case"), aSel = $<HTMLSelectElement>("#cond-a"), bSel = $<HTMLSelectElement>("#cond-b");
  caseSel.replaceChildren(...data.cases.map((c) => new Option(`Prompt ${c.idx}: ${c.prompt.split(" ").slice(0, 6).join(" ")}`, String(c.idx))));
  for (const sel of [aSel, bSel]) sel.replaceChildren(...data.conditions.map((c) => new Option(c.name, c.key)));

  const defaults = { idx: data.cases[0].idx, a: "retok@0.0", b: "swap@0.5" };
  const saved = readPrefs(PREFS_KEY, defaults);
  let exampleB = "swap@0.5";
  const state = {
    idx: byIdx.has(Number(saved.idx)) ? Number(saved.idx) : defaults.idx,
    a: names.has(String(saved.a)) ? String(saved.a) : defaults.a,
    b: names.has(String(saved.b)) ? String(saved.b) : defaults.b,
  };

  const updateExample = () => {
    const c = byIdx.get(state.idx)!;
    $("#example-case").textContent = `Prompt ${c.idx}: the round trip against ${names.get(exampleB)!.split(" (")[0].toLowerCase()}`;
    tallies($("#example-tallies"), c, "retok@0.0", exampleB, names);
  };
  const update = () => {
    const c = byIdx.get(state.idx)!;
    caseSel.value = String(state.idx); aSel.value = state.a; bSel.value = state.b;
    const ca = c.conditions[state.a], cb = c.conditions[state.b];
    updateExample();
    tallies($("#compare-tallies"), c, state.a, state.b, names);
    const line = (m: "unigram" | "k2", label: string) =>
      `<p><span class="method ${m}">${label}</span> z <span class="num">${fmt(ca[`z_${m}`])}</span> to <span class="num">${fmt(cb[`z_${m}`])}</span>, change <span class="num">${signed(cb[`z_${m}`] - ca[`z_${m}`])}</span>; green tokens <span class="num">${ca[`green_${m}`]}</span> to <span class="num">${cb[`green_${m}`]}</span></p>`;
    $("#compare").innerHTML = `<p class="compare-head">Prompt ${c.idx}: ${names.get(state.a)} (A) against ${names.get(state.b)} (B)</p>${line("unigram", "Unigram")}${line("k2", "K = 2")}`;
    $("#prompt-text").textContent = c.prompt;
    $("#unigram-text").textContent = c.text_unigram;
    $("#score-rows").replaceChildren(...data.conditions.map((k) => {
      const v = c.conditions[k.key];
      const tr = document.createElement("tr");
      if (k.key === state.a || k.key === state.b) tr.className = "picked";
      tr.innerHTML = `<th scope="row">${k.name}${k.key === state.a ? " (A)" : ""}${k.key === state.b ? " (B)" : ""}</th><td>${fmt(v.z_unigram)}</td><td>${v.green_unigram} of ${v.n_unigram}</td><td>${fmt(v.z_k2)}</td><td>${v.green_k2} of ${v.n_k2}</td>`;
      return tr;
    }));
    chart($("#chart"), data, state.idx);
    writePrefs(PREFS_KEY, state);
  };

  caseSel.onchange = () => { state.idx = Number(caseSel.value); update(); };
  aSel.onchange = () => { state.a = aSel.value; update(); };
  bSel.onchange = () => { state.b = bSel.value; update(); };
  $("#inspect").onclick = () => { $<HTMLDetailsElement>("#application").open = true; };

  const play = $<HTMLButtonElement>("#play"), pause = $<HTMLButtonElement>("#pause"), playstate = $("#playstate");
  play.hidden = reducedMotion.matches;
  pause.hidden = reducedMotion.matches;
  if (reducedMotion.matches) playstate.textContent = "Reduced motion: the application lists every condition in one table";
  const playback = new Playback(PLAY_STEPS.length, 900, (i) => { exampleB = PLAY_STEPS[i]; updateExample(); }, (s) => {
    playstate.textContent = s === "playing" ? "Playing: the round trip against each swap rate" : s === "paused" ? "Playback paused" : "Playback finished at swaps at rate 0.5";
    pause.disabled = s !== "playing";
    play.disabled = s === "playing";
  });
  play.onclick = () => { playback.reset(); playback.play(); };
  pause.onclick = () => playback.pause();

  $("#export").onclick = () => {
    const c = byIdx.get(state.idx)!;
    const a = c.conditions[state.a], b = c.conditions[state.b];
    downloadJson(`comparison-prompt-${c.idx}-${state.a}-vs-${state.b}.json`.replace(/[^a-z0-9.-]+/gi, "-"), {
      prompt_idx: c.idx, condition_a: state.a, condition_b: state.b,
      values: { a, b },
      change: { z_unigram: b.z_unigram - a.z_unigram, z_k2: b.z_k2 - a.z_k2, green_unigram: b.green_unigram - a.green_unigram, green_k2: b.green_k2 - a.green_k2 },
      source: "results/extension/cohort-scores.json, validated by results/extension-validation.json",
    }, data, ["C1", "C3", "C9", "C10"]);
  };
  update();
}

async function start(): Promise<void> {
  status.setAttribute("aria-busy", "true");
  status.textContent = "Loading saved results";
  errorBox.hidden = true;
  try {
    const data = await loadData();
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
void start();
