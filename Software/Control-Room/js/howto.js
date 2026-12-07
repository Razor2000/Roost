// @ts-check
// "How does this work?": a button on every Control Room page that lists the clever things the
// page does, each with a short explanation and links to read more (the project's own docs and
// the web's: MDN for browser features, the Python docs, the libraries' own sites).
//
// This project is meant to teach (Development/Coding-Standards.md, "Comments that teach"), so
// every page should be able to answer "how?" for anyone curious, not only the code's comments.
//
// Used two ways:
//   - by the Control Room (index.html, through tabs.js): one button in the top bar, which
//     explains the tab that's open;
//   - by a page on its own (experiments.html, the camera, the probe, ...):
//       <script type="module" src="js/howto.js?page=experiments"></script>
//     The `?page=` is read from this module's own address (import.meta.url), so the page needs no
//     other code. When that page is shown inside the Control Room (in an <iframe>), it hides its
//     own button: the top bar's one already explains it.
//
// To add or change an explanation: edit HOW below. Links starting "http" go to the web;
// any other link is a path from the top of the repository (e.g. "Software/jsonc.py").

/** One clever thing: what it is, how it works in a sentence or three, and where to read more.
 *  @typedef {{title: string, how: string, links: [string, string][]}} Clever */
/** A page's explanation: what it's for, then its clever things.
 *  @typedef {{name: string, about: string, clever: Clever[]}} Page */

// Links used by several pages, written once.
const MDN = "https://developer.mozilla.org/en-US/docs/Web/API/";
/** @type {Record<string, [string, string]>} [the link's text, where it goes] */
const L = {
  serial: ["Web Serial API (MDN)", MDN + "Web_Serial_API"],
  pyodide: ["Pyodide: Python in the browser", "https://pyodide.org/en/stable/"],
  worker: ["Service workers (MDN)", MDN + "Service_Worker_API/Using_Service_Workers"],
  modules: ["JavaScript modules (MDN)", "https://developer.mozilla.org/en-US/docs/Web/JavaScript/Guide/Modules"],
  fetch: ["fetch() (MDN)", MDN + "Fetch_API/Using_Fetch"],
  canvas: ["Canvas tutorial (MDN)", MDN + "Canvas_API/Tutorial"],
  camera: ["getUserMedia: the camera (MDN)", MDN + "MediaDevices/getUserMedia"],
  recorder: ["MediaRecorder: recording video (MDN)", MDN + "MediaRecorder"],
  iframe: ["<iframe> and postMessage (MDN)", MDN + "Window/postMessage"],
  storage: ["localStorage (MDN)", MDN + "Window/localStorage"],
  mujoco: ["MuJoCo physics", "https://mujoco.readthedocs.io/"],
  urdf: ["URDF: describing a robot (ROS)", "https://wiki.ros.org/urdf"],
  http: ["http.server (Python docs)", "https://docs.python.org/3/library/http.server.html"],
  pool: ["Process pools (Python docs)", "https://docs.python.org/3/library/concurrent.futures.html#processpoolexecutor"],
  grid: ["Occupancy grid mapping (Wikipedia)", "https://en.wikipedia.org/wiki/Occupancy_grid_mapping"],
  dijkstra: ["Dijkstra's algorithm (Wikipedia)", "https://en.wikipedia.org/wiki/Dijkstra%27s_algorithm"],
  jsonc: ["JSON with comments: Software/jsonc.py", "Software/jsonc.py"],
  controlRoom: ["The Control Room's README", "Software/Control-Room/README.md"],
  standards: ["How every page behaves (Coding Standards)", "Development/Coding-Standards.md"],
};

// What each clever thing is, once, so a page or tab can list it by name.
/** @type {Record<string, Clever>} */
const C = {
  serial: { title: "Talking to the robot from a web page (Web Serial)",
    how: "Chrome and Edge can open a serial port (a USB adapter, or a paired Bluetooth module) straight from JavaScript, " +
         "once you pick it. The page sends the robot one letter per move at 4800 baud and reads back its reply line by line.",
    links: [L.serial, ["The link code: js/link.js", "Software/Control-Room/js/link.js"], ["The robot's side: Mapping-Robot.bas", "Humanoid/RoboNova1/Software/roboBasic/README.md"]] },
  pyodide: { title: "The same Python as the PC, running in the page (Pyodide)",
    how: "Pyodide is Python compiled to WebAssembly. The page fetches the mapping code's .py files, writes them into Pyodide's " +
         "in-memory file system and imports them, so the browser and the PC run exactly the same code: nothing is translated.",
    links: [L.pyodide, ["Loading it: js/python.js", "Software/Control-Room/js/python.js"], ["The Python side: app.py", "Software/Control-Room/app.py"]] },
  demo: { title: "A demo robot to try everything without one",
    how: "The demo robot is the simulator's robot, answering in the real robot program's exact protocol (letters in, raw " +
         "readings out). The page can't tell the difference, so everything can be tested on a PC.",
    links: [["The demo robot's transport: Links/transports/sim.py", "Software/Links/transports/sim.py"], ["The simulator: rnmap/sim.py", "Software/Mapping/rnmap/sim.py"]] },
  offline: { title: "Working offline (a service worker)",
    how: "A service worker sits between the page and the network. It keeps a copy of every file fetched, so once you've " +
         "visited, the Control Room (Pyodide included) opens with no connection.",
    links: [L.worker, ["sw.js", "Software/Control-Room/sw.js"]] },
  nobuild: { title: "No build step: modules run as written",
    how: "The pages are plain HTML and JavaScript modules (import/export), checked by TypeScript from JSDoc comments but never " +
         "compiled. What you read in the file is what runs.",
    links: [L.modules, ["Served pages, no build (Decision 0022)", "Development/Decisions/0022-web-pages-served-not-one-file.md"]] },
  busy: { title: "Spinners, disabled buttons and their reasons",
    how: "Anything slow goes through one helper (waitFor) that shows a spinner after 200 ms; a button that starts something " +
         "is busy until it's done, so a second click can't send a second command; and a button that can't work says why.",
    links: [["js/util.js (waitFor, onPress)", "Software/Control-Room/js/util.js"], L.standards] },
  mapping: { title: "Building a map from rough readings (an occupancy grid)",
    how: "The floor is split into 5 cm squares. Each reading nudges a square's 'log-odds' up (something's there) or down " +
         "(it's clear), so many uncertain readings add up to a confident map. The robot's position comes only from what its " +
         "moves should do, plus the heading sensor when it has one.",
    links: [L.grid, ["rnmap/mapper.py", "Software/Mapping/rnmap/mapper.py"]] },
  explore: { title: "Choosing where to go next (frontiers and Dijkstra)",
    how: "A 'frontier' is a known-free square next to unknown ones. The explorer plans the cheapest path to the nearest " +
         "frontier with Dijkstra's algorithm, avoiding walls grown by the robot's size, then tries each of the robot's moves in " +
         "its head and picks the one that follows the path best.",
    links: [L.dijkstra, ["rnmap/explorer.py", "Software/Mapping/rnmap/explorer.py"]] },
  png: { title: "Drawing the map as a PNG with no libraries",
    how: "Python's zlib and struct modules are enough to write a PNG image byte by byte, so the map draws the same way in " +
         "the browser and on the PC.",
    links: [["rnmap/png.py", "Software/Mapping/rnmap/png.py"], ["The PNG format (W3C)", "https://www.w3.org/TR/png/"]] },
  profiles: { title: "One program for many robots (profiles in JSON)",
    how: "A robot is described by data, not code: its moves, how far each goes, its commands. The same explorer drives a " +
         "humanoid, a car, a spider or a quadcopter by reading its profile. The JSON files may carry // comments explaining " +
         "each setting.",
    links: [["Robot profiles (the Mapping README)", "Software/Mapping/README.md"], L.jsonc] },
  editors: { title: "Editing JSON in the page, checked by the real code",
    how: "The ✎ dialogs check your edit with the same Python that loads the file (through Pyodide), then keep it in the " +
         "browser or ask serve.py to save it into the project.",
    links: [["js/editors.js", "Software/Control-Room/js/editors.js"], ["POST /api/save (openapi.json)", "Software/Control-Room/openapi.json"]] },
  arena3d: { title: "A 3D view drawn by hand on a canvas",
    how: "The arena's 3D view and fly-through project each point with a little trigonometry and draw the result on a 2D " +
         "canvas: no 3D library.",
    links: [L.canvas, ["js/arena3d.js", "Software/Control-Room/js/arena3d.js"]] },
  frames: { title: "Pages inside the app (iframes and messages)",
    how: "Some tabs are whole pages of their own, loaded into an <iframe> only when first opened. They ask the app for " +
         "things (like 'show this run in the viewer') by sending it a message.",
    links: [L.iframe, ["js/tabs.js", "Software/Control-Room/js/tabs.js"]] },
  roboBasic: { title: "Generated robot programs, checked before compiling",
    how: "The robot's roboBASIC programs are generated from templates and the move library. The server reads each one's " +
         "opening comment and CONST settings, checks for reserved words used as names, and records when it compiled.",
    links: [["The programming engine", "Software/Programming/README.md"], ["roboBASIC rules (Coding Standards, section 3)", "Development/Coding-Standards.md"]] },
  firmware: { title: "Firmware: a record, never a flash",
    how: "Each controller's firmware is recorded in the robot's firmware.json; the page only reads it. The RoboNova's " +
         "controller is never reflashed (a failed flash could brick it).",
    links: [["Decision 0004", "Development/Decisions/0004-no-firmware-reflash.md"]] },
  library: { title: "Every move from one balance-checked library",
    how: "Each move is a list of frames (a servo position for each joint). Before a move is used, the balance check works " +
         "out the robot's centre of mass in each frame and how close it comes to tipping.",
    links: [["The move library", "Humanoid/RoboNova1/Simulation/moves/README.md"], ["Decision 0002", "Development/Decisions/0002-move-library.md"]] },
  physics: { title: "Physics simulation (MuJoCo)",
    how: "The robot model (URDF, generated from OpenSCAD) is loaded into MuJoCo with gravity, friction and the servos' " +
         "strength and speed. serve.py runs it on the PC and sends the page each frame to play back.",
    links: [L.mujoco, L.urdf, ["Software/Simulation/physics", "Software/Simulation/physics/README.md"]] },
  record: { title: "Recording video in the browser",
    how: "The canvas (or camera) is turned into a video stream and a MediaRecorder encodes it to MP4 or WebM while it plays; " +
         "serve.py saves the file into the project.",
    links: [L.recorder, [ "Capturing a canvas as a stream (MDN)", MDN + "HTMLCanvasElement/captureStream"]] },
  camera: { title: "The camera, and tracking two coloured stickers",
    how: "The page asks for the camera (getUserMedia), copies each video frame onto a small canvas and finds the pixels " +
         "nearest the front and back sticker colours. Their middle is where the robot is; the line between them is its heading.",
    links: [L.camera, L.canvas, ["The camera page's README", "Software/Control-Room/Robot-Camera/README.md"]] },
  breakdown: { title: "Finding each step in a recording",
    how: "breakdown.js lines a recording up with the filming session's planned timeline (its beeps and moves), so each " +
         "step can be found and cut automatically. It's tested by simulating recordings with known answers.",
    links: [["breakdown.js", "Software/Control-Room/Robot-Camera/breakdown.js"]] },
  server: { title: "A tiny web server with an /api/",
    how: "serve.py is Python's own http.server plus a few /api/ routes that the pages call with fetch(): saving files, the " +
         "programs, the experiments queue, replays. Without it the pages still work, but say what they can't do.",
    links: [L.http, L.fetch, ["serve.py", "Software/Control-Room/serve.py"]] },
  queue: { title: "Experiments in a queue, run in the background",
    how: "Experiments are scheduled, never run straight away. Start launches a separate runner process that works through " +
         "the queue using every processor core (a process pool) and writes its progress to a file the page reads.",
    links: [L.pool, ["batch.py", "Software/Mapping/batch.py"], ["Scheduled, never run directly (Decision 0019)", "Development/Decisions/0019-experiments-scheduler.md"]] },
  fresh: { title: "Knowing when results are out of date (fingerprints)",
    how: "Each result is saved with a fingerprint (a hash) of the code and data it came from. If any of those files changes, " +
         "the fingerprint no longer matches and the page marks the result out of date.",
    links: [["Hash functions (Wikipedia)", "https://en.wikipedia.org/wiki/Hash_function"], ["freshness.py", "Software/Mapping/freshness.py"]] },
  replay: { title: "Replaying any run exactly (seeds)",
    how: "Every simulated run starts from a seed for its random numbers, so the server can run it again and get exactly the " +
         "same moves to watch.",
    links: [["Random seeds (Python docs)", "https://docs.python.org/3/library/random.html#random.seed"], ["replay.py", "Software/Mapping/replay.py"]] },
  timeline: { title: "A timeline generated from one hand-written file",
    how: "timeline.json lists what happened and why; make_timeline.py adds the software's size over time and the robot " +
         "variants, and writes timeline-built.json, which this page draws.",
    links: [["The timeline", "Development/Timeline/README.md"]] },
  addrobot: { title: "A dry run before anything is written",
    how: "Each change sends the answers so far to serve.py, which asks Software/addrobot.py what it would write and what's " +
         "wrong, writing nothing (?check=1). Create sends the same answers, and the script writes every file new or none at " +
         "all. Until then the answers are kept in this browser only (localStorage), so a reload doesn't lose them.",
    links: [L.fetch, L.storage, ["addrobot.py", "Software/addrobot.py"], ["The page's design: proposal 0049", "Development/Proposals/0049-a-new-robot-drawn-from-its-kind.md"]] },
  addaddon: { title: "A form and the file, each changing the other",
    how: "The common fields have a form and the whole addon.json is beside it as text: a change to either rewrites the other. " +
         "Each change sends the add-on to serve.py, which asks Software/addaddon.py (and addons.py's own checks) what's wrong and " +
         "what fitting it would change, writing nothing (?check=1); Create writes its folder, every file new.",
    links: [L.fetch, ["addaddon.py", "Software/addaddon.py"], ["The add-on format: addons.py", "Software/addons.py"], ["Proposal 0112", "Development/Proposals/0112-the-hosted-copy-does-everything.md"]] },
  machine: { title: "Reading the PC's load with no extra libraries",
    how: "machine.py asks each operating system in its own way (Windows through its system functions via ctypes, Linux from " +
         "/proc, macOS from sysctl) and leaves out anything it can't measure, rather than guessing.",
    links: [["ctypes (Python docs)", "https://docs.python.org/3/library/ctypes.html"], ["machine.py", "Software/Control-Room/machine.py"]] },
  openapi: { title: "An API described once, in OpenAPI",
    how: "Every route serve.py answers is described in openapi.json: its parameters, what it takes and what it replies. " +
         "A test checks the description and the server's route tables match both ways, and this page is drawn from it, so " +
         "it can't drift out of date. Any OpenAPI tool can read the same file.",
    links: [["OpenAPI: getting started", "https://learn.openapis.org/"], ["openapi.json", "Software/Control-Room/openapi.json"], ["The route tables: serve.py", "Software/Control-Room/serve.py"]] },
  sitemap: { title: "A page drawn from a doc, and from the app itself",
    how: "The site map is written once, in Product/Site-Map.md: this page reads that Markdown and turns it into HTML. Its " +
         "map of the tabs is read from the app's own tab bar (index.html, with the browser's HTML parser), so a new tab " +
         "appears here at once. Clicking a tab asks the app around this page to open it, by sending it a message.",
    links: [["The site map", "Product/Site-Map.md"], ["DOMParser (MDN)", "https://developer.mozilla.org/docs/Web/API/DOMParser"],
            ["Markdown", "https://commonmark.org/help/"], ["markdown.js", "Software/Control-Room/js/markdown.js"]] },
  glossary: { title: "Finding a word in a doc drawn as a page",
    how: "The glossary is written once, in Development/Glossary.md: this page reads that Markdown and turns it into HTML. " +
         "The box hides every word (a table row) that doesn't contain what you type, and marks the matches by wrapping " +
         "only the text in <mark>, found with a TreeWalker, so the doc's links and code stay as they were.",
    links: [["The glossary", "Development/Glossary.md"], ["TreeWalker (MDN)", "https://developer.mozilla.org/docs/Web/API/TreeWalker"],
            ["markdown.js", "Software/Control-Room/js/markdown.js"]] },
  start: { title: "Waiting for the server to come up",
    how: "This page checks every few seconds whether serve.py is answering, and shows the link as soon as it is.",
    links: [L.fetch, ["Platforms: running on Windows, macOS and Linux", "Development/Platforms.md"]] },
  probe: { title: "Finding servos and sensors by trying them",
    how: "The probe sends small jogs to each channel and reads each sensor port, so you can see what's connected where, then " +
         "drag each onto a drawing of the robot. That becomes the robot's wiring file.",
    links: [L.serial, ["The probe's README", "Software/Control-Room/Robot-Probe/README.md"]] },
  urdf: { title: "The robot model in 3D (URDF)",
    how: "The URDF file lists the robot's parts, their shapes (STL meshes) and joints. The viewer reads it with the browser's " +
         "XML parser and draws it, with a slider per joint.",
    links: [L.urdf, ["The URDF and viewer", "Software/Simulation/urdf/README.md"]] },
  storage: { title: "Remembering your choices",
    how: "Your tab, robot, arena and filters are kept in the browser's localStorage, so a reload comes back as you left it. " +
         "Nothing that moves the robot restarts by itself.",
    links: [L.storage] },
  state: { title: "One place for the choices",
    how: "The robot, its variant, Sim or Real, the arena and the open tab live in one small module, js/state.js. Every tab " +
         "reads them with state.get(), changes them with state.set() and hears a change with state.on(), so no tab can see a " +
         "new robot with the old variant, and a menu is just a view of its choice. About a hundred lines, no framework.",
    links: [["js/state.js (proposal 0075)", "Software/Control-Room/js/state.js"], ["Decision 0048", "Development/Decisions/0048-a-state-module-of-our-own.md"]] },
};

/** Each page or tab, and the clever things on it (keys into C). @type {Record<string, {name: string, about: string, clever: string[]}>} */
const PAGES = {
  home: { name: "The Roost", about: "Every robot, a box each: open one for its project page. The demo robots are at the bottom.", clever: ["frames", "storage"] },
  robot: { name: "A robot's project page", about: "One robot, one variant: where it is, its next steps, and what to do for each, with Sim and Real.", clever: ["demo", "server", "busy"] },
  control: { name: "Control", about: "Connect, probe and drive the robot on one page (proposal 0055): the link and its readings on the left, Probe, Drive and Terminal on the right, opening on what the robot runs.", clever: ["serial", "demo", "probe", "pyodide", "profiles", "mapping", "frames", "busy", "state"] },
  program: { name: "Program", about: "The robot's own programs and its firmware record.", clever: ["roboBasic", "server", "firmware"] },
  map: { name: "Map", about: "The robot explores on its own and builds a map.", clever: ["mapping", "explore", "png", "pyodide", "demo", "editors", "arena3d"] },
  film: { name: "Film", about: "Opened from a step (Film this step): film the robot with tracking, or record the simulation videos.", clever: ["camera", "record", "breakdown", "frames"] },
  modeltab: { name: "Model", about: "The robot's model and its Sim readiness (coming: proposal 0054); a move, a set of moves or a simulated run plays here.", clever: ["physics", "replay", "record", "frames"] },
  library: { name: "Move library", about: "Every move the robot can make, with its balance check and frames.", clever: ["library", "physics", "profiles", "fresh"] },
  experiments: { name: "Experiments", about: "Pick what to simulate (no name: the queue says what it is), start the queue, and read the results a page at a time.", clever: ["queue", "fresh", "replay", "server"] },
  timeline: { name: "Timeline", about: "Robot variants, the software's size, and what happened and why.", clever: ["timeline"] },
  api: { name: "API", about: "What the pages ask serve.py for, and how.", clever: ["openapi", "server"] },
  gamepad: { name: "Gamepad", about: "Checks a USB gamepad's stick and buttons before it drives a robot; it sends nothing.", clever: ["frames"] },
  sitemap: { name: "Site map", about: "Every tab, page and dialog, and where the docs are.", clever: ["sitemap", "frames"] },
  glossary: { name: "Glossary", about: "What the project calls things, one meaning per word.", clever: ["glossary", "frames"] },
  mission: { name: "Mission", about: "What the project is for, drawn from Mission/README.md.", clever: ["frames"] },
  addrobot: { name: "Add a robot", about: "A new robot, step by step, from one of its kind's examples (or from a robot here, by a body change).", clever: ["addrobot", "server"] },
  addaddon: { name: "Add an add-on", about: "A real part a robot can take, started from an add-on already in the Roost and changed to suit.", clever: ["addaddon", "server"] },
  machine: { name: "Machine", about: "This PC: its cores, memory, graphics card and how fast the simulations run.", clever: ["machine", "server"] },
  app: { name: "The Control Room", about: "The whole app: one page, nothing to install.", clever: ["pyodide", "serial", "offline", "nobuild", "server", "openapi", "busy", "state"] },
  start: { name: "Start", about: "Starts the Control Room's server on this PC.", clever: ["start", "server"] },
  camera: { name: "Robot Camera", about: "Film the robot with a tracking overlay.", clever: ["camera", "record", "breakdown"] },
  player: { name: "Simulation player", about: "Plays the simulated moves and runs, and records them to video.", clever: ["replay", "record", "physics"] },
  model: { name: "Robot model", about: "The robot's 3D model, a slider per joint, and moves in the physics simulation.", clever: ["urdf", "physics"] },
};
const TAB_LINKS = { general: [L.controlRoom, ["Coding Standards (comments that teach)", "Development/Coding-Standards.md"]] };

// ------------------------------------------------------------------ showing it

/** The top of the repository: this file is Software/Control-Room/js/howto.js, three folders down. */
const ROOT = new URL("../../../", import.meta.url);

/** A link's address: the web's as it is, the project's from the top of the repository. @param {string} href */
const resolve = href => href.startsWith("http") ? href : String(new URL(href, ROOT));

/** Escape text for HTML (the explanations are ours, but it's a good habit). @param {string} s */
const esc = s => s.replace(/[&<>"]/g, c => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;" })[c] || c);

/** The dialog, made once per page and reused. @type {HTMLDialogElement | null} */
let dialog = null;

/** Open the explanation of a page or tab. @param {string} key one of PAGES */
export function showHow(key) {
  const page = PAGES[key] || PAGES.app;
  if (!dialog) {
    dialog = document.createElement("dialog");
    dialog.className = "howto";
    dialog.setAttribute("aria-labelledby", "howtoTitle");
    // a click on the dark backdrop (outside the box) closes it, as the app's other dialogs do
    dialog.addEventListener("click", e => { if (e.target === dialog) dialog?.close(); });
    document.body.appendChild(dialog);
  }
  const item = (/** @type {Clever} */ c) => `<li><b>${esc(c.title)}</b><p>${esc(c.how)}</p><p class="howlinks">` +
    c.links.map(([text, href]) => `<a href="${esc(resolve(href))}" target="_blank" rel="noopener">${esc(text)}</a>`).join(" · ") + "</p></li>";
  dialog.innerHTML = `<h2 id="howtoTitle">How does this work? ${esc(page.name)}</h2>
    <p class="muted">${esc(page.about)} The clever parts, and where to read more:</p>
    <ol>${page.clever.map(k => item(C[k])).join("")}</ol>
    <p class="howlinks">More: ${TAB_LINKS.general.map(([t, h]) => `<a href="${esc(resolve(h))}" target="_blank" rel="noopener">${esc(t)}</a>`).join(" · ")}</p>
    <form method="dialog"><button class="primary">Close</button></form>`;
  dialog.showModal();                              // a modal dialog: Esc closes it, and focus stays inside
}

/** A "How does this work?" button. @param {() => string} which the page or tab to explain, asked at each press */
export function howButton(which) {
  const b = document.createElement("button");
  b.type = "button";
  b.className = "howbtn";
  b.textContent = "? How does this work";
  b.title = "What's clever about this page, and where to read more";
  b.onclick = () => showHow(which());
  return b;
}

// A page on its own (<script type="module" src="js/howto.js?page=...">): add its button.
const own = new URL(import.meta.url).searchParams.get("page");
if (own) {
  let inApp = false;
  try { inApp = window.top !== window && !!window.top?.document.getElementById("tabs"); } catch (e) {}   // another site's frame: not ours
  if (!inApp) {
    const b = howButton(() => own);
    const header = document.querySelector("header"), h1 = document.querySelector("h1");
    if (header) header.appendChild(b);                           // pages with a top bar: in it
    else if (h1) h1.after(b);                                    // pages with a title: under it
    else { b.classList.add("floating"); document.body.appendChild(b); }   // the others: in the top corner
  }
}
