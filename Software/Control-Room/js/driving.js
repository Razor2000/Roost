// How a robot is driven, in words (proposal 0109, section B): each dialect says it in Software/Links/links.json
// ("drives", "stop"; a streamed one "rate_hz" and "quiet"), and Control shows it beside the link (js/link.js).
// No DOM here, so Node's tests can load it.

/** What each way of driving is, and what it can be told. */
export const DRIVE_WORDS = /** @type {Record<string, string>} */ ({
  stored: "Stored moves: it's told a move's name and runs the move kept in its program, answering when it's done; it can be told only the moves in its program",
  targets: "Targets: it's sent a step at a time (a joint's target, a line) and answers each; the PC keeps the move",
  streamed: "Streamed: it's sent every joint's target many times a second, with no answer; the PC keeps the move and the time",
});

/** The words for a dialect's way, from its line in links.json ("" where it says none). @param {any} d @returns {string} */
export function driveText(d) {
  if (!d || !DRIVE_WORDS[d.drives]) return "";
  return `${DRIVE_WORDS[d.drives]}. ALL OFF is heard ${d.stop}`
    + (d.drives === "streamed" && d.rate_hz ? ` (${d.rate_hz} a second; if the stream goes quiet it ${d.quiet})` : "") + ".";
}
