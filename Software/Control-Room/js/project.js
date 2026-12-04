// @ts-check
// The Robot Control Room: a robot's project page (proposal 0047), the page every robot's pages hang
// under. For one of its variants (proposal 0048): the variants and what each redoes, the track (the
// 18 stages in their phases, this variant's status on each, now ringed, those it can't do greyed), the next steps, and one
// step open at a time: its test, how this robot does it, its actions in order (each opening the page
// it needs, set up for it), Sim and Real buttons, Film this step, and its status behind a ✎. Beside the
// variant picker (proposal 0052): ✎ change this variant, take it out of the Roost (nothing is deleted:
// roost.json lists it, Software/roost.py), and All variants (its Variants page, js/variants.js).
//
// What it shows comes from serve.py's /api/robot (Software/robots.py summary: the variants' add-ons,
// what each redoes, the notes kept from the variant each was made from, the actions filled from the
// notes). Without serve.py (the hosted copy) it reads the files itself: the main variant's own notes
// only (js/stages.js mainNotes), and no saving.
import { $, esc, loadFrame, waitFor, loadingHTML } from "./util.js";
import { openTab, crumb, showFilmTab } from "./tabs.js";
import { chooseProgram } from "./program.js";
import { fetchJsonc } from "./jsonc.js";
import { canSave } from "./store.js";
import { READINESS_STAGES, stepsFrom, STATES, gate, gateOpen } from "./readiness.js";
import { MEASURE_STEPS, openMeasure } from "./measure.js";
import { recordText } from "./stagetodo.js";
import { sensorsInPage } from "./python.js";
import { signoffItems, allTicked, left, tickKey, signoffSource, signoffChange, HOWS as SIGN_HOWS } from "./signoff.js";
import { robotStages, mainNotes, byPhase, statusClass, STATUSES } from "./stages.js";
import { state } from "./state.js";
import { variantDialog as variantDialogNow } from "./variantdialog.js";
import { drawChecksSummary } from "./checks.js";

/** What the page shows. @type {any} */
let S = null;
/** The step open (a stage's key). */
let open = "";
let saving = false;
canSave().then(s => { saving = s; });

/** What a "control" or "control:<part>" page's button says: "Control", "Control's Probe". @param {string} page */
const controlWords = page => { const part = page.split(":")[1]; return "Control" + (part ? "'s " + part[0].toUpperCase() + part.slice(1) : ""); };
/** The kinds of action, in words, and the page each opens (as Software/robots.py ACTIONS). */
const ACTIONS = /** @type {Record<string, {label: string, page: string}>} */ ({
  connect: { label: "Connect", page: "control" },
  probe: { label: "Every motor and sensor answers in the probe", page: "control:probe" },
  // stage 2 over the link (proposal 0107): done in Control's Probe, each recorded there
  stop: { label: "Try ALL OFF", page: "control" },
  servos: { label: "Find servos, in the probe", page: "control:probe" },
  layout: { label: "Its start layout, checked by Find servos", page: "control:probe" },
  nudge: { label: "Nudge each joint, in the probe", page: "control:probe" },
  sensors: { label: "Read the sensors, in the probe", page: "control:probe" },
  ramp: { label: "The power ramp, in the probe", page: "control:probe" },
  zeropose: { label: "The zero pose, in the probe", page: "control:probe" },
  stand: { label: "The standing test, in the probe", page: "control:probe" },
  upload: { label: "Upload a program", page: "program" },
  move: { label: "Its moves", page: "library" },
  run: { label: "Let the Control Room run it", page: "map" },
  readings: { label: "Its readings", page: "control:drive" },
  check: { label: "A check on the PC", page: "library" },
  film: { label: "Film it to confirm", page: "film" },
  measure: { label: "Enter its values", page: "model" },
  // the stage's done button (proposal 0061): shown on the step itself, with its gate (not built yet)
  confirm: { label: "Done", page: "" },
  none: { label: "", page: "" },
});

/** The variant the page opens on next (openOnVariant), then forgotten. */
let want = "";
/** Open the project page on one of the robot's variants (the Variants page's Open). @param {string} id */
export function openOnVariant(id) { want = id; openTab("robot"); }
/** Open the project page with one stage's step open (the Model tab's Sim readiness). @param {string} key */
export function openOnStep(key) { open = key; openTab("robot"); }

/** Read a robot's page for one variant (its main one if none). @param {string} folder @param {string} [variant] */
export async function readRobot(folder, variant) {
  if (saving) {
    const r = await fetch(`/api/robot?name=${encodeURIComponent(folder)}${variant ? "&variant=" + encodeURIComponent(variant) : ""}`, { cache: "no-store" });
    if (r.ok) return r.json();
  }
  // the hosted copy: the files themselves, the main variant's own notes
  const [shared, rbj] = await Promise.all([fetchJsonc("../stages.json"), fetchJsonc("../../" + folder + "/robot.json")]);
  const file = await fetchJsonc("../../" + folder + "/" + rbj.paths.variants);
  const main = file.main || "stock", v = variant && file.variants[variant] ? variant : main;
  const notes = mainNotes(file, v);
  const stages = robotStages(shared, notes, rbj.kind || "");
  const flat = shared.phases.flatMap((/** @type {any} */ p) => p.stages);
  const steps = stages.map(st => {
    const note = notes[st.key] || {}, src = flat.find((/** @type {any} */ x) => x.key === st.key) || {};
    const fill = (/** @type {any[]} */ list) => list.map((/** @type {any} */ a) => {
      const b = /** @type {any} */ ({ ...a, page: a.page || (ACTIONS[a.do] || {}).page || "" });
      for (const [k, val] of Object.entries(a)) if (typeof val === "string" && /^\{.+\}$/.test(val)) {
        const f = val.slice(1, -1); b[k] = note[f] || ""; if (!note[f]) b.missing = f;
      }
      return b;
    });
    return { ...st, actions: fill(src.actions || []), ...(src.actions_without ? { actions_without: fill(src.actions_without) } : {}) };
  });
  /** @type {any} */
  let rst = {};
  try { rst = await fetchJsonc("../../roost.json"); } catch (e) {}           // what's out of the Roost (none without the file)
  const gone = (rst.variants_removed || {})[folder] || {};
  const variants = /** @type {Record<string, any>} */ ({});
  for (const [id, x] of Object.entries(file.variants)) variants[id] = { ...x, addons: (/** @type {any} */ (x).addons || []).map((/** @type {any} */ f) => ({ ...f, name: f.addon })),
    redo: "", why: [], removed: gone[id] || "", cant: "" };
  const now = steps.find(st => st.status !== "robot-tested" && st.status !== "not for this robot" && !(st.needs === "talks_back" && !rbj.talks_back));
  const made = rbj.made_from && rbj.made_from.robot ? { robot: rbj.made_from.robot, name: rbj.made_from.robot.split("/").pop(),
    variant: rbj.made_from.variant || "", variant_name: rbj.made_from.variant || "its main variant" } : null;
  return { robot: folder, name: rbj.name || folder, kind: rbj.kind || "", example: !!rbj.example, main, variant: v, variants,
    made_from: made, made_into: [],
    links: null, links_why: "",                     // its live links need serve.py (Software/robots.py links()); Real is off here anyway
    steps, now: now && now.key, hosted: true, removed: (rst.robots_removed || {})[folder] || "",
    // without serve.py the add-ons' impact isn't read, so only its controller says (proposal 0061)
    talks_back: !!rbj.talks_back, talks_back_why: rbj.talks_back ? `its controller (${(rbj.controller && rbj.controller.name) || (typeof rbj.controller === "string" && rbj.controller) || rbj.name || folder}) talks back`
      : "its controller can't talk back (on the hosted copy only the controller is read, not the add-ons)" };
}

/** The chosen robot's summary for its variant (/api/robot), from the state when it's there (proposal 0075: fetched once,
 *  read by every tab), else read and kept. fresh: read it again (after a change saved on disk).
 *  @param {boolean} [fresh] @returns {Promise<any>} */
export async function robotSummary(fresh = false) {
  const { robot, variant, summary } = state.get();
  if (!fresh && summary && summary.robot === robot.folder && (!variant.id || summary.variant === variant.id)) return summary;
  const s = await readRobot(robot.folder, variant.id || "");
  if (state.get().robot.folder === robot.folder) state.set({ summary: s });
  // the hosted copy: its sensors from the page's Python once it's ready (proposal 0105 step 7), then told to who follows
  if (s && s.hosted && !s.sensors) sensorsInPage(s.robot, s.variant).then(list => {
    const now = state.get().summary;
    if (now && now.robot === s.robot && now.variant === s.variant) state.set({ summary: { ...now, sensors: list } });
  }, () => {});
  return state.get().summary;
}

/** Variants whose Talks back is turned off for now (`robot|variant`): kept while the page is open, never saved. */
const talksOff = new Set();
/** Does the variant shown talk back, as the page uses it now? */
const talks = () => !!S.talks_back && !talksOff.has(S.robot + "|" + S.variant);
/** A step's to-do list: its second one for a robot that doesn't talk back, where it has one. @param {any} st */
const listOf = st => !talks() && st.actions_without ? st.actions_without : st.actions;
/** Why a stage is greyed ("needs a grip"), or "": what serve.py says the variant can't do ("cant", proposal 0093), or
 *  Talks back turned off for now. On the hosted copy only Talks back is known (the add-ons aren't read there).
 *  @param {any} st @returns {string} */
const greyedBy = st => st.cant || (st.needs === "talks_back" && !talks() ? "needs Talks back" : "");
/** The stage's words for it, capitalised: "Needs a grip". @param {any} st */
const Greyed = st => { const w = greyedBy(st); return w.charAt(0).toUpperCase() + w.slice(1); };

/** Talks back, and its mouse-over: what it means for this robot (the maintainer, 2026-11-26). */
function talksHTML() {
  const on = talks(), off = !!S.talks_back && !on;
  const why = String(S.talks_back_why || "");
  const tip = `Talks back: can this robot send to the PC while its program runs? `
    + (on ? `It's on: ${why}. So the probe reads each motor and sensor, the readings show its power, and the PC can steer it.`
      : off ? `Turned off for now (${why}): the page treats it as a robot that runs its program alone, until this page is reloaded.`
      : `It's off: ${why}. Its programs run on the robot alone, so you check what it does by eye and on film, and tick it here. An add-on with a link (a Bluetooth module, say) would turn it on.`)
    + ` Worked out from its controller and add-ons, never typed (proposal 0061); turn it off for a session if the link isn't connected today.`;
  return `<span class="tag ${on ? "ok" : ""}" id="talksTag" title="${esc(tip)}">Talks back: ${on ? "on" : off ? "off for now" : "off"}</span>
    ${S.talks_back ? `<button id="talksSwitch" title="${on ? "Use this page as if it didn't talk back, until it's reloaded; nothing is saved" : "Back to talking back"}">${on ? "Turn off for now" : "Turn back on"}</button>` : ""}`;
}

/** The words for a sign (Software/robots.py SIGN_WORDS), and what the Control Room will use to follow it. */
const SIGNS = /** @type {Record<string, [string, string]>} */ ({ beeps: ["it beeps its steps", "the PC's microphone"], lcd: ["it shows its steps on the LCD", "the camera"] });
/** What it can do (proposal 0080, step E7; it was How it talks, step D5): how it answers (live over a port, signs only,
 *  the sign picked where it has two, or nothing), what it senses, what it can be told by, which of its programs it runs
 *  (serve.py's "can_do", worked out from its add-ons, ports and commands list: none on the hosted copy), then its
 *  controller's ports drawn as a row each, what fills each and how the PC reaches it, with a key listing only the marks
 *  drawn (Coding-Standards principle 7). From the summary's "talks", "ports" and "can_do". */
function canDoHTML() {
  const t = S.talks || {}, rows = /** @type {any[]} */ (S.ports || []);
  if (!t.how && !rows.length) return "";
  const answer = t.how === "live" ? `Live, over ${esc(t.transports.join(", "))}`
    : t.how === "signs" ? (t.sign ? `Signs only: ${esc(SIGNS[t.sign] ? SIGNS[t.sign][0] : t.sign)}` : "Signs only: two signs, pick one below")
    : t.how === "nothing" ? "Nothing while it runs: fit a link, a buzzer or a display to hear from it" : esc(t.why || "not known yet");
  const marks = new Set();
  const rowHTML = rows.map(r => {
    const used = Math.min(r.used, r.count), over = r.used > r.count;
    if (used) marks.add("used"); if (r.count - used > 0) marks.add("free"); if (r.pc) marks.add("pc"); if (r.from) marks.add("from");
    const dots = "●".repeat(used) + "○".repeat(Math.max(0, r.count - used));
    const dotsShown = r.count > 12 ? `${r.used}/${r.count}` : dots;
    return `<tr><td><b>${esc(r.label)}</b> <span class="muted">${esc(r.kind)}</span>${r.from ? ` <span class="muted">◇ ${esc(r.from)}</span>` : ""}</td>
      <td style="letter-spacing:2px${over ? ";color:var(--bad)" : ""}" title="${r.used} of ${r.count} used">${dotsShown}</td>
      <td>${r.by.length ? esc(r.by.join(", ")) : '<span class="muted">empty</span>'}</td>
      <td class="muted">${esc((r.carries || []).join(", "))}</td>
      <td>${r.pc ? `→ ${esc(r.pc)}${r.baud ? `, ${esc(String(r.baud))} baud` : ""}` : ""}</td></tr>`;
  }).join("");
  const KEY = { used: "● a socket in use", free: "○ a free socket", pc: "→ how the PC reaches it", from: "◇ a port an add-on brings" };
  const key = [...Object.keys(KEY)].filter(k => marks.has(k)).map(k => KEY[/** @type {keyof typeof KEY} */ (k)]).join(" · ");
  const pick = t.how === "signs" && t.signs.length > 1 && saving && !S.hosted
    ? `<div class="row">Its sign: ${t.signs.map((/** @type {string} */ s) => `<button data-sign="${esc(s)}" class="${t.sign === s ? "primary" : ""}">${esc(SIGNS[s] ? SIGNS[s][0] : s)}</button>`).join(" ")}</div>` : "";
  const follow = t.how === "signs" && t.sign && SIGNS[t.sign] ? `<p class="muted">Control will follow it with ${SIGNS[t.sign][1]} (proposal 0080, group F: not built yet); until then, tick what it shows.</p>` : "";
  const c = S.can_do, progs = c ? /** @type {any[]} */ (c.programs) : [], runs = progs.filter(p => !(p.missing || []).length);
  const senses = c ? /** @type {any[]} */ (c.senses).map(s => `${esc(s.give)} <span class="muted">(${esc(s.by)}${s.pin ? " on " + esc(s.pin) : ""}${
    s.read === false ? ", <span class=\"tag warn\" title=\"Its programs can't read it yet: see Left out\">not read by its programs</span>" : ""})</span>`) : [];
  const facts = !c ? "" : `<table class="facts">
    <tr><th>Answers</th><td>${answer}</td></tr>
    <tr><th>Senses</th><td>${senses.join("; ") || "<span class=\"muted\">nothing but its servos' positions</span>"}</td></tr>
    <tr><th>Told by</th><td>${c.told_by.length ? esc(c.told_by.join(" and ")) + (c.commands ? ` <span class="muted">(${c.commands} commands, its commands.json)</span>` : "") : '<span class="muted">nothing while it runs</span>'}</td></tr>
    ${progs.length ? `<tr><th>Runs</th><td>${runs.map(p => esc(p.name)).join(", ") || "none"}${progs.length > runs.length ? `<div class="muted">Not this variant's: ${
      progs.filter(p => (p.missing || []).length).map(p => `${esc(p.name)} (needs ${esc(p.missing.join("; "))})`).join(", ")}</div>` : ""}</td></tr>` : ""}
    ${c.left_out.length ? `<tr><th>Left out</th><td class="muted">${esc(c.left_out.join("; "))}</td></tr>` : ""}</table>`;
  const short = !c ? answer : [answer, senses.length ? `senses ${esc([...new Set(c.senses.map((/** @type {any} */ s) => s.give))].join(", "))}` : "",
    progs.length ? `runs ${runs.length} of ${progs.length} programs` : ""].filter(Boolean).join(" · ");
  return `<details class="card" id="canDo" style="margin-top:8px"><summary><b>What it can do:</b> ${short}</summary>
    ${facts}${rows.length && c ? '<h3 style="margin:8px 0 2px">Its ports</h3>' : ""}
    ${rows.length ? `<div class="tablewrap"><table class="facts"><tr><th>Port</th><th>Sockets</th><th>What's in it</th><th>Carries</th><th>To the PC</th></tr>${rowHTML}</table></div>
    <p class="muted">Key: ${key}. Its controller: ${esc(S.controller || "?")}.</p>` : '<p class="muted">Its robot.json lists no ports yet.</p>'}
    ${pick}${follow}</details>`;
}

/** Take a robot, or one of its variants, out of the Roost or put it back (serve.py /api/roost: roost.json
 * lists what's out; nothing is deleted). Throws with the reason if it's refused.
 * @param {{robot: string, variant?: string, removed: boolean}} body */
export async function roostPost(body) {
  const r = await waitFor(body.removed ? "Taking it out of the Roost" : "Putting it back in the Roost",
    fetch("/api/roost", { method: "POST", body: JSON.stringify(body) }));
  const out = await r.json();
  if (!r.ok) throw new Error(out.error || r.statusText);
  document.dispatchEvent(new CustomEvent("roostchange", { detail: body.robot }));
  return out;
}

/** Make a variant its robot's main one (serve.py /api/variant/main). @param {string} robot @param {string} id */
export async function makeMain(robot, id) {
  const r = await waitFor("Making it the main variant", fetch(`/api/variant/main?robot=${encodeURIComponent(robot)}&id=${encodeURIComponent(id)}`, { method: "POST" }));
  const out = await r.json();
  if (!r.ok) throw new Error(out.error || r.statusText);
  document.dispatchEvent(new CustomEvent("roostchange", { detail: robot }));
  return out;
}

/** Draw the page for the robot chosen (state.get().robot.folder), keeping the variant shown if it's the same robot. */
/** @param {string} [variant] */
export async function showProject(variant) {
  variant = variant || want; want = "";
  const box = $("project");
  if (!state.get().robot.folder) {
    box.innerHTML = `<p class="muted"><b>${esc(state.get().robot.name)}</b> is a profile of your own, with no robot folder: it has no project page.
      Its pages are above; give it a folder (copy its kind's demo robot) to give it stages and variants.</p>`;
    return;
  }
  if (!S || S.robot !== state.get().robot.folder) box.innerHTML = loadingHTML("Reading the robot…");
  try {
    S = await readRobot(state.get().robot.folder, variant || (S && S.robot === state.get().robot.folder ? S.variant : ""));
  } catch (e) {
    box.innerHTML = `<p class="msg bad">Couldn't read ${esc(state.get().robot.folder)}: ${esc(String(/** @type {Error} */ (e).message || e))}</p>`;
    return;
  }
  const v = S.variants[S.variant] || {};
  state.set({ variant: { id: S.variant, name: v.name || S.variant, partNotChosen: !!v.part_not_chosen,
    links: S.links === undefined ? null : S.links, linksWhy: S.links_why || "" },   // proposal 0080, step A2e
    summary: S });                                     // the Variants and Model tabs read it rather than fetching it again
  crumb();
  if (!open || !S.steps.some((/** @type {any} */ st) => st.key === open)) open = S.now || S.steps[0].key;
  draw();
}

/** Where a note kept from elsewhere came from: one of this robot's variants, or (stages 1 and 2 of a
 * robot made from another, Decision 0045) that robot's. @param {any} st */
function keptFrom(st) {
  if (st.from_robot) return `${S.made_from && S.made_from.robot === st.from_robot ? S.made_from.name : st.from_robot}'s ${
    S.made_from && S.made_from.variant === st.from ? S.made_from.variant_name : st.from}`;
  return (S.variants[st.from] || {}).name || st.from;
}

/** The robot it was made from by a body change, and the robots made from it (Decision 0045), as links. */
function lineage() {
  const m = S.made_from, into = S.made_into || [];
  if (!m && !into.length) return "";
  const link = (/** @type {string} */ robot, /** @type {string} */ name) => `<a href="#robot/${esc(robot)}">${esc(name)}</a>`;
  return `<div class="muted" style="margin:2px 0">${m ? `Made from ${link(m.robot, m.name)} (${esc(m.variant_name || m.variant)}) by a body change: its add-ons and its first two stages are shared` : ""}${
    m && into.length ? " · " : ""}${into.length ? "Robots made from it: " + into.map((/** @type {any} */ x) => link(x.robot, x.name)).join(", ") : ""}</div>`;
}

function draw() {
  const box = $("project"), v = S.variants[S.variant] || {}, kindDir = S.robot.split("/")[0];
  const nowAt = S.steps.findIndex((/** @type {any} */ st) => st.key === S.now);
  const next = nowAt < 0 ? [] : S.steps.slice(nowAt).filter((/** @type {any} */ st) => !greyedBy(st)).slice(0, 3);
  const opts = Object.entries(S.variants).filter(([id, x]) => !/** @type {any} */ (x).removed || id === S.variant).map(([id, x]) => `<option value="${esc(id)}" ${id === S.variant ? "selected" : ""}>${esc(/** @type {any} */ (x).name || id)}${id === S.main ? " (main)" : ""}</option>`).join("");
  const adds = (v.addons || []).length ? v.addons.map((/** @type {any} */ f) => `<span class="tag ${f.generic && !S.example ? "warn" : ""}" title="${esc(JSON.stringify(f.settings || {}))}">${esc(f.name)}${f.generic && !S.example ? " (part not chosen)" : ""}</span>`).join(" ") : '<span class="muted">nothing added</span>';
  const redo = !v.from ? "" : v.redo === "all" ? `<b>Redoes every stage</b> (${esc((v.why || []).join("; "))})`
    : v.redo === "some" ? `Redoes ${esc((v.redo_stages || []).map((/** @type {string} */ k) => (S.steps.find((/** @type {any} */ s) => s.key === k) || {}).name || k).join(", "))}; keeps the rest from ${esc((S.variants[v.from] || {}).name || v.from)}` : "";
  const track = byPhase(S.steps).map(ph => `<div class="pphase"><div class="g">${esc(ph.name)}</div>` + ph.stages.map((/** @type {any} */ st) =>
    `<button class="ph ${statusClass(st.status)} ${st.key === S.now ? "now" : ""} ${st.key === open ? "open" : ""} ${greyedBy(st) ? "na" : ""}" data-step="${esc(st.key)}"
       title="${esc((greyedBy(st) ? Greyed(st) + " (not counted for this variant): " : "") + (st.test || ""))}"><b>${esc(st.n)}. ${esc(st.name)}</b><span class="st">${greyedBy(st) ? esc(greyedBy(st)) : esc(st.status)}${st.from ? " (from " + esc(keptFrom(st)) + ")" : ""}</span></button>`).join("") + "</div>").join("");
  box.innerHTML = `
    ${S.removed ? `<div class="rmbanner">${esc(S.name)} is out of the Roost (since ${esc(S.removed)}); its folder is kept as it was.
      ${saving && !S.hosted ? '<button id="robotBack">Put it back in the Roost</button>' : ""}</div>` : ""}
    <div class="phead">
      <img src="../../${esc(kindDir)}/logo.svg" alt="" width="44" height="44">
      <div style="flex:1;min-width:220px"><h2>${esc(S.name)}${S.example ? ' <span class="tag">demo robot</span>' : ""}</h2>
        ${lineage()}
        <div class="row" style="margin:4px 0">
          <label class="muted">Variant <select id="variantSel">${opts}</select></label>
          ${saving && !S.hosted ? `<button id="editVariant" title="Change this variant: its name, what it's about, its add-ons">✎</button>
            <button id="newVariant" title="A copy of this variant, with add-ons added, removed or set up differently">＋ New variant from this one</button>
            ${v.removed ? `<button id="outVariant" ${v.cant ? `disabled title="${esc(v.cant)}"` : 'title="Back among its variants in the picker"'}>Put back</button>`
              : `<button id="outVariant" ${v.cant ? `disabled title="Can't be taken out: ${esc(v.cant)}"` : 'title="Out of the picker and the Roost; nothing is deleted (roost.json lists it), and it can be put back from All variants"'}>Take out</button>`}` : ""}
          <a href="#" id="allVariants" title="Every variant as a family tree">All variants ›</a>
        </div>
        ${v.removed ? `<div class="msg bad">This variant is out of the Roost (since ${esc(v.removed)}); its notes are kept.</div>` : ""}
        <div class="muted">${esc(v.about || "")}</div>
        <div style="margin-top:4px">Fitted: ${adds}</div>
        <div class="row" style="margin-top:4px">${talksHTML()}</div>
        ${canDoHTML()}
        ${redo ? `<div class="muted" style="margin-top:4px">${redo}</div>` : ""}
        ${S.hosted ? '<div class="muted">On the hosted copy: the main variant\'s own notes only (each variant\'s full status needs serve.py on the PC).</div>' : ""}
      </div>
      <div class="plinks"><a href="../../${esc(S.robot)}/README.md" target="_blank" rel="noopener">Its README</a>
        <a href="../../${esc(S.robot)}/Proposals/README.md" target="_blank" rel="noopener">Its proposals</a>
        <a href="#" id="editProfile">Its profile and wiring</a>
        ${saving && !S.hosted && !S.example ? `<a href="addrobot.html?from=${encodeURIComponent(S.robot)}&amp;variant=${encodeURIComponent(S.variant)}"
          title="A new robot made from this variant by a body change (Decision 0045): its drawing, size, weight and add-ons start as this one's (the Add a robot page)">＋ New robot from this one</a>` : ""}
        ${saving && !S.hosted && !S.removed ? `<a href="#" id="robotOut" title="Out of the Roost; its folder is kept (roost.json lists it), and the Roost's ＋ box puts it back">Take it out of the Roost</a>` : ""}</div>
    </div>
    <div class="ptrack">${track}</div>
    <div id="checksSum"></div>
    <p><b>Now:</b> ${nowAt < 0 ? "every stage robot-tested" : `stage ${esc(S.steps[nowAt].n)}, ${esc(S.steps[nowAt].title)}`}
      ${next.length > 1 ? `· <b>next:</b> ${next.slice(1).map((/** @type {any} */ st) => `<a href="#" data-step="${esc(st.key)}">${esc(st.n)}. ${esc(st.name)}</a>`).join(", ")}` : ""}</p>
    <div id="stepCard" class="card">${stepHTML()}</div>
    <dialog id="variantDlg"></dialog>`;
  box.querySelectorAll("[data-step]").forEach(b => /** @type {HTMLElement} */ (b).onclick = e => { e.preventDefault(); open = /** @type {HTMLElement} */ (b).dataset.step || ""; draw(); });
  $("variantSel").onchange = () => showProject(/** @type {HTMLSelectElement} */ ($("variantSel")).value);
  $("editProfile").onclick = e => { e.preventDefault(); $("robotEdit").click(); };
  const dlg = /** @type {HTMLDialogElement} */ ($("variantDlg"));
  const nv = document.getElementById("newVariant"), ev = document.getElementById("editVariant");
  if (nv) nv.onclick = () => variantDialogNow(S, S.variant, "", dlg, id => showProject(id));
  if (ev) ev.onclick = () => variantDialogNow(S, S.variant, S.variant, dlg, id => showProject(id));
  $("allVariants").onclick = e => { e.preventDefault(); openTab("variants"); };
  $("project").querySelectorAll("#canDo [data-sign]").forEach((/** @type {HTMLElement} */ b) => b.onclick = async () => {
    try {                                                // the variant's sign, saved in its variants file (serve.py save_variant)
      const r = await waitFor("Saving its sign", fetch(`/api/variant?robot=${encodeURIComponent(S.robot)}&edit=${encodeURIComponent(S.variant)}`,
        { method: "POST", body: JSON.stringify({ sign: b.dataset.sign }) }));
      if (!r.ok) throw new Error((await r.json()).error || r.statusText);
      showProject(S.variant);
    } catch (e) { alert("Couldn't save its sign: " + /** @type {Error} */ (e).message); }
  });
  const ts = document.getElementById("talksSwitch");
  if (ts) ts.onclick = () => { const k = S.robot + "|" + S.variant; talksOff.has(k) ? talksOff.delete(k) : talksOff.add(k); draw(); };
  const ov = document.getElementById("outVariant");
  if (ov) ov.onclick = async () => {
    const out = !v.removed;
    if (out && !confirm(`Take ${v.name || S.variant} out of the Roost? Nothing is deleted: its notes stay in the variants file, and it can be put back from All variants.`)) return;
    try { await roostPost({ robot: S.robot, variant: S.variant, removed: out }); showProject(out ? S.main : S.variant); }
    catch (e) { alert(String(/** @type {Error} */ (e).message || e)); }
  };
  const ro = document.getElementById("robotOut"), rb = document.getElementById("robotBack");
  if (ro) ro.onclick = async e => {
    e.preventDefault();
    if (!confirm(`Take ${S.name} out of the Roost? Its folder is kept as it is; the Roost's ＋ box lists it, to put back.`)) return;
    try { await roostPost({ robot: S.robot, removed: true }); showProject(S.variant); } catch (err) { alert(String(/** @type {Error} */ (err).message || err)); }
  };
  if (rb) rb.onclick = async () => {
    try { await roostPost({ robot: S.robot, removed: false }); showProject(S.variant); } catch (err) { alert(String(/** @type {Error} */ (err).message || err)); }
  };
  wireStep();
  readyLink();
  drawChecksSummary();                                 // its checks: what fails and what it holds back (proposal 0099)
  const cs = document.getElementById("checksSum");
  if (cs) cs.onclick = e => { if (/** @type {HTMLElement} */ (e.target).closest("[data-open-checks]")) { e.preventDefault(); openTab("checks"); } };
}

/** Under the open step's actions: the Sim readiness steps that come from this stage, with their marks, as a
 *  link opening Model with them ringed. Only for the stages Sim readiness uses. The body drawing and move
 *  library come from model.js, imported when needed (it imports this module). */
async function readyLink() {
  const el = document.getElementById("readyLink"), key = open, robot = S;
  if (!el) return;
  try {
    const { readinessSteps, openOnReadiness } = await import("./model.js");
    const mine = stepsFrom(await readinessSteps(robot), key);
    if (key !== open || robot !== S || !el.isConnected || !mine.length) return;
    el.innerHTML = `Sim readiness: <a href="#" title="Opens Model, with these steps ringed">${mine.map(m => `${esc(m.name)} ${STATES[m.state]}`).join(", ")}</a>`;
    /** @type {HTMLElement} */ (el.querySelector("a")).onclick = e => { e.preventDefault(); openOnReadiness(key); };
  } catch (e) { /* no Sim readiness without its files: nothing shown */ }
}

/** The open step: its test, how this robot does it, its actions, Sim and Real, Film this step, its status. */
function stepHTML() {
  const st = S.steps.find((/** @type {any} */ x) => x.key === open);
  if (!st) return "";
  const realOff = S.example ? "a demo robot is never Real" : (S.variants[S.variant] || {}).part_not_chosen ? "a part isn't chosen yet"
    : greyedBy(st) ? "it " + greyedBy(st) : "";
  const list = listOf(st);
  const acts = list.map((/** @type {any} */ a, /** @type {number} */ i) => {
    const kind = ACTIONS[a.do] || { label: a.do, page: "" };
    if (a.do === "confirm") return `<li class="confirm">${confirmHTML(st, a)}</li>`;
    const what = [a.say || kind.label, a.program, a.move, a.mode && `mode ${a.mode}`, a.check && `(${a.check})`, a.on && `on ${a.on === "sim" ? "Sim" : "Real"}`]
      .filter(Boolean).join(": ").replace(/: \(/, " (");
    const missing = a.missing ? ` <span class="tag warn" title="Say which in this variant's note on the stage">which ${esc(a.missing)}? not in its notes</span>` : "";
    const btn = a.do === "measure"
      ? (MEASURE_STEPS.includes(a.step) ? `<button data-act="${i}" title="The Measure dialog, on this step's values (proposal 0059)">Measure…</button>`
        : `<button data-act="${i}" title="Opens Model; the Measure dialog's rows for this aren't built yet (proposal 0061)">Open model</button> <span class="tag">its Measure rows: not built yet</span>`)
      : a.page ? `<button data-act="${i}">Open ${esc(a.page === "film" ? "the camera" : a.page.startsWith("control") ? controlWords(a.page) : a.page)}</button>` : "";
    return `<li>${esc(what)}${missing} ${btn}</li>`;
  }).join("");
  const without = list !== st.actions
    ? `<p class="muted">The to-do list for a robot that doesn't talk back: it shows what it does, you film it and tick what you saw.</p>` : "";
  const greyed = !greyedBy(st) ? "" : st.needs === "talks_back"
    ? `<p class="msg bad">Needs Talks back: this stage runs with the PC while it goes, and this variant ${S.talks_back ? "has it turned off for now" : "can't talk back (" + esc(String(S.talks_back_why || "")) + ")"}. It isn't counted for this variant.</p>`
    : `<p class="msg bad">${esc(Greyed(st))}: none of this variant's add-ons gives it, so the stage isn't counted for it and holds nothing up (proposal 0093). A variant with one does it.</p>`;
  const how = st.title !== st.name ? `<p><b>How this robot does it:</b> ${esc(st.title)}</p>` : "";
  const note = st.note ? `<p class="muted">${esc(st.note)}</p>` : "";
  // what Control measured on the robot at this stage (proposal 0106): the stop tried, the link test
  const recs = [["stop", "The stop"], ["servos", "Find servos"], ["layout", "Its start layout"], ["nudge", "The nudge"], ["sensors", "The sensors"], ["ramp", "The power ramp"], ["zeropose", "The zero pose"], ["stand", "The standing test"], ["link", "The link"]].filter(([k]) => st[k]).map(([k, w]) => `<p><b>${w}:</b> ${esc(recordText(k, st[k]))}</p>`).join("");
  const before = st.redo ? `<p class="muted">To do again on this variant: it was <b>${esc(st.before)}</b> on the one it was made from.</p>` : "";
  return `<h2>Stage ${esc(st.n)}: ${esc(st.name)} <span class="muted">(${esc(st.phase_name)})</span></h2>
    <p>${esc(st.test || "")}</p>${how}${before}
    <div class="row"><span class="tag ${statusClass(st.status) === "tested" ? "ok" : ""}">${esc(st.status)}${st.date ? " " + esc(st.date) : ""}</span>
      ${st.from ? `<span class="muted">kept from ${esc(keptFrom(st))}</span>` : ""}
      ${saving && !S.hosted ? '<button id="statusEdit" title="Change its status, date or note (this variant\'s own note)">✎</button>' : ""}</div>
    ${note}${recs}
    <div id="statusBox"></div>
    ${greyed}
    <h2 style="margin-top:10px">What to do</h2>
    ${without}
    <ol class="acts">${acts}</ol>
    ${st.leaves && st.leaves.body ? '<div id="signoff" class="signoff"></div>' : ""}
    ${READINESS_STAGES.includes(st.key) ? '<p id="readyLink" class="muted"></p>' : ""}
    <div class="row">
      <button id="stepSim" class="primary" title="The actions with the demo robot">▶ Sim</button>
      <button id="stepReal" ${realOff ? `disabled title="Real is off: ${esc(realOff)}"` : 'title="The actions with the robot itself: hold it, or let it lie down; ALL OFF or Esc stops it"'}>▶ Real</button>
      <button id="stepFilm" title="The camera page, with this stage's session (if it has one)">🎥 Film this step</button>
    </div>`;
}

/** The step's done button (proposal 0061, Decision 0042): what the stage leaves in Sim readiness, each
 *  row's mark filled in by drawGate() once the body drawing is read, then the button, held until every
 *  row is met. Once the stage is robot-tested it says so instead. @param {any} st @param {any} a */
function confirmHTML(st, a) {
  const label = a.say || "Done";
  if (st.status === "robot-tested") return `<span class="tag ok">✔ ${esc(label)}: robot-tested${st.date ? " " + esc(st.date) : ""}</span>`;
  const why = S.hosted || !saving ? "the hosted copy can't save: run the Control Room on the PC" : "reading its body drawing…";
  return `<div id="gateRows" class="muted">${st.leaves ? "What it leaves in Sim readiness: reading…" : ""}</div>
    <button id="confirmBtn" class="primary" disabled title="${esc(why)}">✔ ${esc(label)}</button>
    <div id="confirmBox"></div>`;
}

/** Fill in the open step's gate: each row with its mark and why, and the done button enabled only when
 *  every row is met (and the page can save). The body drawing comes from model.js, as readyLink's does. */
async function drawGate() {
  const st = S.steps.find((/** @type {any} */ x) => x.key === open), key = open, robot = S;
  const rowsEl = document.getElementById("gateRows"), btn = /** @type {HTMLButtonElement | null} */ (document.getElementById("confirmBtn"));
  if (!st || !btn || !rowsEl) return;
  let rows = /** @type {any[]} */ ([]), names = /** @type {Record<string, string>} */ ({});
  try {
    const { variantBody, readinessSteps } = await import("./model.js");
    const [body, steps] = await Promise.all([variantBody(), readinessSteps(robot)]);
    for (const s of steps) names[s.key] = s.name;
    rows = gate(body, st.leaves);
  } catch (e) { rows = gate(null, st.leaves); }
  if (key !== open || robot !== S || !btn.isConnected) return;
  rowsEl.innerHTML = !rows.length ? "" : `What it leaves in Sim readiness:<ul class="gate">${rows.map(r =>
    `<li><span class="mk">${STATES[r.now]}</span> ${esc(names[r.step] || r.step)}: ${r.met ? "met" : `wants ${STATES[r.want]} ${esc(r.want)}`} <span class="muted">(${esc(r.why)})</span></li>`).join("")}</ul>`;
  const unmet = rows.filter(r => !r.met);
  const ok = gateOpen(rows) && saving && !S.hosted;
  btn.disabled = !ok;
  btn.title = S.hosted || !saving ? "The hosted copy can't save: run the Control Room on the PC"
    : unmet.length ? `Not yet: ${unmet.map(r => `${names[r.step] || r.step} (${r.why})`).join("; ")}`
    : "Mark this stage robot-tested on this variant, with the date";
  btn.onclick = () => askConfirm(st, btn.textContent || "");
}

/** The done button pressed: robot-tested today (or the date given), with an optional note, saved as the
 *  ✎ editor saves. @param {any} st @param {string} label */
function askConfirm(st, label) {
  const box = $("confirmBox"), today = new Date().toISOString().slice(0, 10);
  box.innerHTML = `<div class="row"><b>Robot-tested?</b> ${esc(label.replace(/^✔ /, ""))} on this robot (${esc((S.variants[S.variant] || {}).name || S.variant)}):
      <label class="muted">on <input type="date" id="cfDate" value="${today}"></label>
      <label class="muted" style="flex:1">Note <input id="cfNote" placeholder="optional: the film, anything seen" style="width:100%"></label>
      <button id="cfSave" class="primary">Yes, save</button> <button id="cfCancel">Cancel</button></div>
    <div class="msg muted" id="cfMsg">Only once you've done it on the robot itself: robot-tested means you ran it there.</div>`;
  $("cfCancel").onclick = () => { box.innerHTML = ""; };
  $("cfSave").onclick = async () => {
    const date = /** @type {HTMLInputElement} */ ($("cfDate")).value, text = /** @type {HTMLInputElement} */ ($("cfNote")).value.trim();
    if (!/^\d{4}-\d{2}-\d{2}$/.test(date)) { $("cfMsg").className = "msg bad"; $("cfMsg").textContent = "Robot-tested needs its date."; return; }
    try { await saveNote(st, n => ({ ...n, status: "robot-tested", date, ...(text ? { note: text } : {}) })); }
    catch (e) { $("cfMsg").className = "msg bad"; $("cfMsg").textContent = "Not saved: " + /** @type {Error} */ (e).message; }
  };
}

/** Change this variant's own note on a stage and save it (serve.py /api/save?kind=stages), then redraw.
 *  A note the variant only kept from the one it was made from starts from what it kept (how, its
 *  program, move or script), so saving a status doesn't lose them. Throws if it's refused.
 *  @param {any} st @param {(n: any) => any} change */
async function saveNote(st, change) {
  const rbj = await fetchJsonc("../../" + S.robot + "/robot.json");
  const file = await fetchJsonc("../../" + S.robot + "/" + rbj.paths.variants, { cache: "no-cache" });
  const own = /** @type {Record<string, any>} */ ({ ...((file.variants[S.variant] || {}).notes || {}) });
  const kept = /** @type {any} */ ({});
  if (st.title && st.title !== st.name) kept.how = st.title;
  for (const f of ["program", "move", "script"]) if (st[f]) kept[f] = st[f];
  own[st.key] = change({ ...(own[st.key] || kept) });
  const r = await waitFor("Saving the stage's status", fetch(`/api/save?kind=stages&file=${encodeURIComponent(S.robot)}`,
    { method: "POST", body: JSON.stringify({ variant: S.variant, notes: own }) }));
  const where = await r.text();
  if (!r.ok) throw new Error(where);
  document.dispatchEvent(new CustomEvent("stageschange", { detail: S.robot }));
  showProject(S.variant);
}

/** Each variant's ticks (`robot|variant` -> tickKey): kept while the page is open, never saved; only the
 *  sign-off they lead to is (proposal 0061). @type {Map<string, Set<string>>} */
const signTicks = new Map();
/** How it was checked, and the film's name, as last chosen for a variant. @type {Map<string, {how: string, film: string}>} */
const signHow = new Map();

/** Stage 2's sign-off of the body drawing (js/signoff.js): every joint and sensor of this variant's
 *  drawing, each ticked against the probe's answers or the show-me film, then the sign-off written
 *  (review first, then Accept: proposal 0042's rule). A drawing already signed off says so, and can be
 *  signed off again (after it's fixed). */
async function drawSignoff() {
  const box = document.getElementById("signoff"), key = open, robot = S;
  if (!box) return;
  const { variantBody, forgetBody } = await import("./model.js");
  const body = await variantBody();
  if (key !== open || robot !== S || !box.isConnected) return;
  const id = S.robot + "|" + S.variant, items = signoffItems(body);
  if (!body || !items.length) { box.innerHTML = `<p class="muted">No body drawing with joints to sign off on this variant yet.</p>`; return; }
  const ticks = signTicks.get(id) || new Set(); signTicks.set(id, ticks);
  const how = signHow.get(id) || { how: talks() ? "probe" : "show-me", film: "" }; signHow.set(id, how);
  const done = body.measured && body.measured.channels;
  const canSave = saving && !S.hosted;
  const draw = () => {
    const ready = allTicked(items, ticks), source = signoffSource(how.how, how.film, new Date().toISOString().slice(0, 10));
    box.innerHTML = `<h3>Sign off the drawing <span class="muted">(${items.length} parts)</span></h3>
      ${done ? `<p><span class="tag ok">✔ Signed off: ${esc(done)}</span> A fix to the drawing (a channel, an axis) means signing it off again.</p>` : ""}
      <p class="muted">Against <select id="soHow">${Object.entries(SIGN_HOWS).map(([k, w]) => `<option value="${k}" ${how.how === k ? "selected" : ""}>${esc(w)}</option>`).join("")}</select>
        ${how.how === "show-me" ? `<input id="soFilm" value="${esc(how.film)}" placeholder="the film's name" aria-label="The film's name">` : ""}
        tick each one as you see it. A part that fails is a fix to the drawing (its channel, or its axis), then run again.</p>
      <table class="sotable"><thead><tr><th>Part</th><th>In the drawing</th>${["", "", ""].map((_, i) => `<th>${i + 1}</th>`).join("")}</tr></thead><tbody>
      ${items.map(it => `<tr><td><b>${esc(it.name)}</b></td><td class="muted">${esc(it.where)}${it.way ? ", " + esc(it.way) : ""}</td>${it.checks.map((c, i) =>
        `<td><label title="${esc(c)}"><input type="checkbox" data-tick="${esc(tickKey(it.name, i))}" ${ticks.has(tickKey(it.name, i)) ? "checked" : ""}> ${esc(c)}</label></td>`).join("")}</tr>`).join("")}
      </tbody></table>
      <div class="row"><button id="soAll" title="Tick everything: only once you've seen every part do it">Tick all</button>
        <button id="soSign" class="primary" ${ready && source && canSave ? "" : "disabled"} title="${esc(!canSave ? "The hosted copy can't save: run the Control Room on the PC"
          : !ready ? `${left(items, ticks)} still to tick` : !source ? "Name the film first" : `Writes \"${source}\" into this variant's drawing, after you check it`)}">Sign off the drawing…</button>
        <span class="muted">${left(items, ticks)} of ${items.reduce((n, it) => n + it.checks.length, 0)} still to tick</span></div>
      <div id="soMsg"></div>`;
    box.querySelectorAll("input[data-tick]").forEach(el => { const i = /** @type {HTMLInputElement} */ (el);
      i.onchange = () => { const k = i.dataset.tick || ""; i.checked ? ticks.add(k) : ticks.delete(k); draw(); }; });
    /** @type {HTMLSelectElement} */ ($("soHow")).onchange = e => { how.how = /** @type {HTMLSelectElement} */ (e.target).value; draw(); };
    const film = /** @type {HTMLInputElement | null} */ (document.getElementById("soFilm"));
    if (film) film.onchange = () => { how.film = film.value; draw(); };
    $("soAll").onclick = () => { if (confirm("Tick every part? Only if you've seen each one move, on its own channel, the way the drawing says.")) {
      items.forEach(it => it.checks.forEach((_, i) => ticks.add(tickKey(it.name, i)))); draw(); } };
    $("soSign").onclick = () => review(source);
  };
  /** Check it with the server first (nothing written), then Accept. @param {string} source */
  const review = async source => {
    const msg = $("soMsg"), send = (/** @type {boolean} */ dry) => fetch(`/api/body?robot=${encodeURIComponent(S.robot)}${dry ? "&dry=1" : ""}`,
      { method: "POST", body: JSON.stringify({ changes: [signoffChange(S.variant, source)] }) }).then(async r => { const o = await r.json(); if (!r.ok) throw new Error(o.error || r.statusText); return o; });
    try {
      const out = await send(true), c = out.changes[0];
      msg.innerHTML = `<div class="row"><b>Sign off ${esc((S.variants[S.variant] || {}).name || S.variant)}'s drawing</b> (<code>${esc(c.file)}</code>):
        "${esc(source)}"${c.old ? ` in place of "${esc(c.old)}"` : ""}. <button id="soBack">Back</button> <button id="soAccept" class="primary">Accept</button></div>`;
      $("soBack").onclick = () => { msg.innerHTML = ""; };
      $("soAccept").onclick = async () => {
        try { await send(false); ticks.clear(); forgetBody(); showProject(S.variant); }
        catch (e) { msg.innerHTML = `<p class="msg bad">Not saved: ${esc(/** @type {Error} */ (e).message)}</p>`; }
      };
    } catch (e) { msg.innerHTML = `<p class="msg bad">Not signed off: ${esc(/** @type {Error} */ (e).message)}</p>`; }
  };
  draw();
}

/** Do one of a step's actions: open its page, set up for it. @param {any} a */
function act(a) {
  if (a.do === "film") { film(); return; }
  if (a.do === "measure") { measure(a.step, a.say || ""); return; }
  if (a.on) setLink(a.on === "sim");
  if (a.do === "upload" && a.program) chooseProgram(a.program);
  if (a.do === "run" && a.mode) {
    const sel = /** @type {HTMLSelectElement} */ ($("modeSel")), want = a.mode === "map" ? "" : a.mode;
    if ([...sel.options].some(o => o.value === want && !o.disabled)) state.set({ run: want });
  }
  openTab(a.page || "robot");
}

/** A measure action: the Measure dialog on that Sim readiness step's values (its lengths, its weight),
 *  or Model for a step whose rows the dialog doesn't have yet. @param {string} step @param {string} say */
async function measure(step, say) {
  if (!MEASURE_STEPS.includes(step)) { openTab("model"); return; }
  const { variantBody, forgetBody } = await import("./model.js");
  openMeasure({ step, stepName: say, variant: S.variant, body: await variantBody(), saving: saving && !S.hosted,
    onSaved: () => { forgetBody(); showProject(S.variant); } });          // the gate's rows read the drawing again
}

/** @param {boolean} sim */
function setLink(sim) {
  if (!sim && /** @type {HTMLButtonElement} */ ($("realBtn")).disabled) return;
  state.set({ link: sim ? "demo" : "serial" });
}

/** Film this step: the camera page, told the robot, variant and stage (its number, key and name,
 *  so it can say which step it's filming), with this robot's session for the stage if it has one.
 *  The Film tab stays in the bar from now until it's closed (its ×). */
function film() {
  const st = S.steps.find((/** @type {any} */ x) => x.key === open);
  const cam = /** @type {HTMLIFrameElement} */ ($("cameraFrame"));
  const q = new URLSearchParams({ robot: S.robot, name: S.name, variant: (S.variants[S.variant] || {}).name || S.variant || "",
    stage: st ? String(st.n) : "", key: st ? st.key : "", step: st ? st.name : "" });
  loadFrame(cam, `Robot-Camera/camera.html?${q}`, "the camera page");
  cam.style.display = ""; $("simVideoFrame").style.display = "none";
  document.querySelectorAll("#filmTabs button").forEach(b => b.classList.toggle("primary", /** @type {HTMLElement} */ (b).dataset.film === "camera"));
  showFilmTab(st ? `${S.name}, stage ${st.n}, ${st.name}` : S.name);
  openTab("film");
}

function wireStep() {
  const st = S.steps.find((/** @type {any} */ x) => x.key === open);
  if (!st) return;
  const list = listOf(st);
  $("stepCard").querySelectorAll("button[data-act]").forEach(b => /** @type {HTMLElement} */ (b).onclick = () => act(list[+(/** @type {HTMLElement} */ (b).dataset.act || 0)]));
  const first = list.find((/** @type {any} */ a) => a.page && a.do !== "film" && a.do !== "measure");
  $("stepSim").onclick = () => { setLink(true); if (first) act({ ...first, on: first.on || "sim" }); };
  $("stepReal").onclick = () => { setLink(false); if (first) act({ ...first, on: first.on || "real" }); };
  $("stepFilm").onclick = film;
  const ed = document.getElementById("statusEdit");
  if (ed) ed.onclick = () => editStatus(st);
  drawGate();
  drawSignoff();
}

/** The step's status, date and note: this variant's own note on it, saved through serve.py. @param {any} st */
async function editStatus(st) {
  const box = $("statusBox");
  const rbj = await fetchJsonc("../../" + S.robot + "/robot.json");
  const file = await fetchJsonc("../../" + S.robot + "/" + rbj.paths.variants, { cache: "no-cache" });
  const own = /** @type {Record<string, any>} */ ({ ...((file.variants[S.variant] || {}).notes || {}) });
  const n = { ...(own[st.key] || {}) };
  box.innerHTML = `<div class="row">
      <label class="muted">Status <select id="stStatus">${STATUSES.map(w => `<option ${w === (n.status || "not started") ? "selected" : ""}>${w}</option>`).join("")}</select></label>
      <label class="muted">Robot-tested on <input type="date" id="stDate" value="${esc(n.date || "")}"></label>
      <label class="muted" style="flex:1">Note <input id="stNote" value="${esc(n.note || "")}" style="width:100%"></label>
      <button id="stSave" class="primary">Save</button> <button id="stCancel">Cancel</button></div>
    <div class="msg muted" id="stMsg">This variant's own note on the stage (${esc(S.variant)}); README.md's robot table is written again with it.</div>`;
  $("stCancel").onclick = () => { box.innerHTML = ""; };
  $("stSave").onclick = async () => {
    const status = /** @type {HTMLSelectElement} */ ($("stStatus")).value, date = /** @type {HTMLInputElement} */ ($("stDate")).value;
    const text = /** @type {HTMLInputElement} */ ($("stNote")).value.trim();
    if (status === "robot-tested" && !/^\d{4}-\d{2}-\d{2}$/.test(date)) { $("stMsg").className = "msg bad"; $("stMsg").textContent = "Robot-tested needs its date."; return; }
    const o = /** @type {any} */ ({ ...n, status });
    if (status === "robot-tested") o.date = date; else delete o.date;
    if (text) o.note = text; else delete o.note;
    own[st.key] = o;
    try {
      const r = await waitFor("Saving the stage's status", fetch(`/api/save?kind=stages&file=${encodeURIComponent(S.robot)}`,
        { method: "POST", body: JSON.stringify({ variant: S.variant, notes: own }) }));
      const where = await r.text();
      if (!r.ok) throw new Error(where);
      document.dispatchEvent(new CustomEvent("stageschange", { detail: S.robot }));
      showProject(S.variant);
    } catch (e) { $("stMsg").className = "msg bad"; $("stMsg").textContent = "Not saved: " + /** @type {Error} */ (e).message; }
  };
}

// ＋ New variant and ✎: the dialog is js/variantdialog.js (proposal 0087, built as 0080's D2 and D3)
export { variantDialog } from "./variantdialog.js";

// drawn when its page opens, and again for another robot or a saved status
state.on("tab", t => { if (t === "robot") showProject(); });
state.on("robot", () => { open = ""; if ($("robot").classList.contains("on")) showProject(); });
