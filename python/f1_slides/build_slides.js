// F1 slide deck (Naidu and Cohen, Phys 39): writes docs/F1_Naidu_Cohen_slides.pptx
//
//   node python/f1_slides/build_slides.js <frozen commit>
//   python/f1_slides/build_slides.sh <frozen commit>     (also exports the PDF with LibreOffice)
//
// Every number on the slides is copied from the analysis outputs:
//   data/module_08/part2_parameters.txt, characteristic_lengths.txt, angstrom_tracking.txt,
//   stage6_300s.txt, a5_naidu_numbers.md and docs/assessments/final_thermal_transport_analysis.md.
// Figures come from docs/figures/module_08/ (made by python/analysis/reproduce_c6.py).
//
// Needs pptxgenjs (npm). The theme colours are written into the deck after writeFile():
// with the pptx skill's apply_theme.js when PPTX_SKILL_DIR points to it (or the sandbox
// default exists), otherwise with the small writer at the end of this file.
const path = require("path");
const fs = require("fs");
const pptxgen = require("pptxgenjs");

const COMMIT = (process.argv[2] || "UNFROZEN").trim();
const ROOT = path.resolve(__dirname, "..", "..");
const FIG = (f) => path.join(ROOT, "docs", "figures", "module_08", f);
const OUT = path.join(ROOT, "docs", "F1_Naidu_Cohen_slides.pptx");
const REPO = "github.com/kapilnaidu1/phys39-naidu-cohen";

// ---------------------------------------------------------------- theme
const THEME = {
  name: "Ember and Ink",
  headFontFace: "Cambria",
  bodyFontFace: "Calibri",
  colors: {
    dk1: "1C1F26", // ink: body text
    lt1: "FFFFFF",
    dk2: "23272F", // dark slide background
    lt2: "F1F3F5", // card tint
    accent1: "E8590C", // ember: hot side, our result
    accent2: "0B7285", // deep teal: cool side
    accent3: "F59F00", // amber
    accent4: "6C757D", // neutral grey
    accent5: "C92A2A", // deep red
    accent6: "2B8A3E", // green: checks passed
    hlink: "0B7285",
    folHlink: "5F3DC4",
  },
};
const X = THEME.colors; // hex, only for options that take hex (chart colours, backgrounds, shadows)

const pres = new pptxgen();
pres.layout = "LAYOUT_WIDE"; // 13.333 x 7.5 in, 16:9
pres.author = "Kapil Naidu and Samuel Cohen";
pres.title = "Angstrom method: k and h of an aluminium rod";
pres.subject = "Phys 39 F1 final presentation";
pres.theme = { headFontFace: THEME.headFontFace, bodyFontFace: THEME.bodyFontFace };
const C = pres.SchemeColor;

const W = 13.333;
const M = 0.6; // side margin
const CW = W - 2 * M; // content width 12.133
const FOOT = `Naidu and Cohen  |  Phys 39 F1  |  frozen commit ${COMMIT}  |  ${REPO}`;

// ---------------------------------------------------------------- layouts
pres.defineSlideMaster({
  title: "DARK_TITLE",
  background: { color: X.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 1.55, w: CW, h: 1.75, fontSize: 44, bold: true, color: C.background1, valign: "bottom", align: "left", margin: 0 }, text: "" } },
    { placeholder: { options: { name: "body", type: "body", x: M, y: 3.45, w: CW, h: 0.6, fontSize: 22, color: C.accent1, align: "left", margin: 0 }, text: "" } },
  ],
});
pres.defineSlideMaster({
  title: "CONTENT",
  background: { color: X.lt1 },
  margin: [0.5, M, 0.6, M],
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: 1.42, y: 0.34, w: W - 1.42 - M, h: 0.8, fontSize: 32, bold: true, color: C.text1, valign: "middle", align: "left", margin: 0 }, text: "" } },
    { text: { text: FOOT, options: { x: M, y: 7.02, w: 10.5, h: 0.3, fontSize: 10, color: C.accent4, margin: 0, valign: "middle" } } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.02, w: 0.6, h: 0.3, fontSize: 10, color: C.accent4, align: "right" },
});
pres.defineSlideMaster({
  title: "DARK_CLOSE",
  background: { color: X.dk2 },
  objects: [
    { placeholder: { options: { name: "title", type: "title", x: M, y: 0.4, w: CW, h: 0.9, fontSize: 34, bold: true, color: C.background1, valign: "middle", align: "left", margin: 0 }, text: "" } },
  ],
  slideNumber: { x: W - M - 0.6, y: 7.02, w: 0.6, h: 0.3, fontSize: 10, color: C.background2, align: "right" },
});

// ---------------------------------------------------------------- helpers
// The motif: a filled circle with a step number, used for the story steps and for lists.
function circle(slide, x, y, d, label, fill, name, fontSize) {
  slide.addShape(pres.shapes.OVAL, { x, y, w: d, h: d, fill: { color: fill }, line: { color: fill }, objectName: name });
  slide.addText(label, { x, y, w: d, h: d, fontSize: fontSize || Math.round(d * 30), bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: name + " label" });
}
// Story step marker in front of every content title (1 to 5, or = for the result slide).
function stepMarker(slide, label) {
  circle(slide, M, 0.43, 0.62, label, C.accent1, "Story step " + label, 20);
}
function contentSlide(section, title, step) {
  const s = pres.addSlide({ masterName: "CONTENT", sectionTitle: section });
  s.addText(title, { placeholder: "title" });
  stepMarker(s, step);
  return s;
}
// Picture that keeps its aspect ratio inside a box (pixels from the file header).
function pngSize(file) {
  const b = fs.readFileSync(file);
  if (b.readUInt32BE(0) === 0x89504e47) return [b.readUInt32BE(16), b.readUInt32BE(20)];
  // JPEG: walk the markers to the first SOFn
  let i = 2;
  while (i < b.length) {
    if (b[i] !== 0xff) { i++; continue; }
    const mk = b[i + 1];
    const len = b.readUInt16BE(i + 2);
    if (mk >= 0xc0 && mk <= 0xcf && mk !== 0xc4 && mk !== 0xc8 && mk !== 0xcc) return [b.readUInt16BE(i + 7), b.readUInt16BE(i + 5)];
    i += 2 + len;
  }
  throw new Error("cannot read size of " + file);
}
function picture(slide, file, x, y, maxW, maxH, alt, align) {
  const [pw, ph] = pngSize(file);
  let w = maxW;
  let h = (w * ph) / pw;
  if (h > maxH) { h = maxH; w = (h * pw) / ph; }
  const dx = align === "center" ? (maxW - w) / 2 : align === "right" ? maxW - w : 0;
  slide.addImage({ path: file, x: x + dx, y, w, h, altText: alt, objectName: alt });
  return { x: x + dx, y, w, h };
}
// Rounded card with a light tint and soft shadow.
function card(slide, x, y, w, h, name, fill) {
  slide.addShape(pres.shapes.ROUNDED_RECTANGLE, {
    x, y, w, h, rectRadius: 0.08, fill: { color: fill || C.background2 }, line: { color: fill || C.background2 },
    shadow: { type: "outer", color: "000000", opacity: 0.12, blur: 6, offset: 2, angle: 90 }, objectName: name,
  });
}
// Text runs with superscripts: sup("× 10", "−5")
const run = (text, o) => ({ text, options: Object.assign({}, o || {}) });
const sup = (text, o) => ({ text, options: Object.assign({ superscript: true }, o || {}) });
function arrow(slide, x1, y1, x2, y2, color, name) {
  slide.addShape(pres.shapes.LINE, {
    x: Math.min(x1, x2), y: Math.min(y1, y2), w: Math.abs(x2 - x1), h: Math.abs(y2 - y1),
    flipH: x2 < x1, flipV: y2 < y1, line: { color: color || C.accent4, width: 2, endArrowType: "triangle" }, objectName: name,
  });
}

// ================================================================= slides
// 1. Title ------------------------------------------------------------------
pres.addSection({ title: "Opening" });
{
  const s = pres.addSlide({ masterName: "DARK_TITLE", sectionTitle: "Opening" });
  s.addText("Measuring heat flow in an aluminium rod with the Angstrom method", { placeholder: "title" });
  s.addText("A sinusoidal boundary, five thermistors, and the thermal conductivity k and side loss h", { placeholder: "body" });
  const steps = ["Boundary", "Rod model", "q and q′", "k and h", "Credibility"];
  const d = 0.55, gap = (CW - d) / (steps.length - 1);
  steps.forEach((t, i) => {
    const cx = M + i * gap;
    if (i < steps.length - 1) {
      s.addShape(pres.shapes.LINE, { x: cx + d, y: 4.8 + d / 2, w: gap - d, h: 0, line: { color: C.accent4, width: 1.5 }, objectName: "Arc line " + (i + 1) });
    }
    circle(s, cx, 4.8, d, String(i + 1), C.accent1, "Arc step " + (i + 1), 18);
    s.addText(t, { x: cx - 0.6, y: 4.8 + d + 0.08, w: d + 1.2, h: 0.4, fontSize: 14, color: C.background2, align: "center", margin: 0, isTextBox: true, objectName: "Arc label " + (i + 1) });
  });
  s.addText([
    run("Kapil Naidu and Samuel Cohen", { bold: true, breakLine: true }),
    run("Phys 39, Fall 2026, final presentation, 2 December 2026", { breakLine: true }),
    run(`Frozen commit ${COMMIT}   |   ${REPO}`),
  ], { x: M, y: 6.0, w: CW, h: 1.0, fontSize: 14, color: C.background2, margin: 0, valign: "top", isTextBox: true, objectName: "Authors and commit" });
  s.addNotes(
    "Speaker: Kapil (about 20 s).\n" +
    "Hi, I'm Kapil and this is Sammy. We drove the bottom of an aluminium rod with a sine-wave temperature and used how the wave shrinks and lags along the rod to measure its thermal conductivity k and its side heat loss h. The five circles are the steps we'll follow."
  );
}

// 2. Result up front ----------------------------------------------------------
{
  const s = contentSlide("Opening", "The result: one κ, ν pair describes every run", "=");
  const stats = [
    { big: "224 ± 4", unit: [run("W/(m K)")], label: "conductivity  k = κρc", fill: C.accent1 },
    { big: "13.6 ± 0.9", unit: [run("W/(m"), sup("2"), run(" K)")], label: "side loss  h = νρcR/2", fill: C.accent1 },
    { big: "9.26 ± 0.15", unit: [run("× 10"), sup("−5"), run(" m"), sup("2"), run("/s")], label: "diffusivity  κ = ω/(2qq′)", fill: C.accent2 },
    { big: "1.76 ± 0.12", unit: [run("× 10"), sup("−3"), run(" s"), sup("−1")], label: "side-loss rate  ν = κ(q² − q′²)", fill: C.accent2 },
  ];
  const gap = 0.3, cw = (CW - 3 * gap) / 4, y = 1.6, h = 3.1;
  stats.forEach((st, i) => {
    const x = M + i * (cw + gap);
    card(s, x, y, cw, h, "Result card " + (i + 1));
    s.addShape(pres.shapes.OVAL, { x: x + 0.25, y: y + 0.3, w: 0.32, h: 0.32, fill: { color: st.fill }, line: { color: st.fill }, objectName: "Result dot " + (i + 1) });
    s.addText(st.big, { x: x + 0.2, y: y + 0.85, w: cw - 0.3, h: 0.9, fontSize: 32, bold: true, fontFace: THEME.headFontFace, color: st.fill, align: "left", valign: "middle", margin: 0, isTextBox: true, objectName: "Result value " + (i + 1) });
    s.addText(st.unit, { x: x + 0.2, y: y + 1.8, w: cw - 0.4, h: 0.45, fontSize: 20, color: C.text1, margin: 0, isTextBox: true, objectName: "Result unit " + (i + 1) });
    s.addText(st.label, { x: x + 0.2, y: y + 2.4, w: cw - 0.4, h: 0.5, fontSize: 15, color: C.accent4, margin: 0, isTextBox: true, objectName: "Result label " + (i + 1) });
  });
  s.addText([
    run("13 settled windows, 7 periods from 100 to 480 s, 6 days: ", { bold: true }),
    run("κ agrees across all of them (χ² 7.5 for 12 degrees of freedom).", { breakLine: true }),
    run("Open question: ", { bold: true, color: C.accent1 }),
    run("k is 34 % above the handbook value for 6061-T6 aluminium (167 W/(m K)). We have not found why."),
  ], { x: M, y: 5.15, w: CW, h: 1.5, fontSize: 20, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 10, isTextBox: true, objectName: "Result summary" });
  s.addNotes(
    "Speaker: Sammy (about 50 s).\n" +
    "Here's the answer first. From the amplitude decay and the phase lag we get a diffusivity kappa of 9.26 plus or minus 0.15 times 10 to the minus 5 square metres per second, and a side-loss rate nu of 1.76 times 10 to the minus 3 per second. With handbook density and specific heat, that gives k = 224 plus or minus 4 watts per metre kelvin and h = 13.6 plus or minus 0.9 watts per square metre kelvin. The same kappa comes out of 13 settled windows at seven periods on six days, chi-squared 7.5 for 12. What we can't explain yet is that k is 34 percent above the 6061-T6 handbook value of 167. We'll come back to that."
  );
}

// 3. Apparatus ---------------------------------------------------------------
pres.addSection({ title: "1 Boundary" });
{
  const s = contentSlide("1 Boundary", "A controlled, measured temperature at the rod base", "1");
  const ph = picture(s, FIG("setup_rod_sensors_20261102.jpg"), M, 1.35, 2.8, 4.85, "Photo of the vertical rod with thermistors taped into the holes", "left");
  s.addText("Vertical 6061-T6 rod, D 12.757 mm; T1 to T5 in holes 25.4 mm apart; TEC under the base", { x: M, y: ph.y + ph.h + 0.08, w: 2.9, h: 0.6, fontSize: 11, color: C.accent4, margin: 0, valign: "top", isTextBox: true, objectName: "Photo caption" });

  // signal chain: two loop rows and a record row
  const x0 = 3.75, bw = 2.65, ag = 0.45; // box width and arrow gap
  const cols = [x0, x0 + bw + ag, x0 + 2 * (bw + ag)];
  const rows = [1.45, 2.95, 4.45];
  const bh = 1.05;
  const boxes = [
    [0, 0, "Thermistors", "TEC and T1 to T5, 100 kΩ NTC", C.background2],
    [1, 0, "Dividers to ADC", "500 readings averaged per channel (1000 for the TEC)", C.background2],
    [2, 0, "Arduino", "beta equation; setpoint 40 + 16 sin(2πt/τ)", C.background2],
    [2, 1, "PI on the TEC sensor", "Kp 12, Ki 0.2; cooling × r = 2.771; clamp ±255; anti-windup", C.background2],
    [1, 1, "H-bridge (BTS7960)", "PWM pin picks heat or cool", C.background2],
    [0, 1, "TEC under the rod", "rod base swings; T1 at x = 0 measured", C.background2],
    [1, 2, "Serial record", "Arduino prints 18 fields every 0.5 s", C.background2],
    [2, 2, "Python GUI", "live plots; saves every valid record, events, notes, metadata", C.background2],
  ];
  boxes.forEach(([c, r, head, detail, fill], i) => {
    const x = cols[c], y = rows[r];
    card(s, x, y, bw, bh, "Chain box " + (i + 1) + " " + head, fill);
    s.addText([run(head, { bold: true, fontSize: 14, color: C.text1, breakLine: true }), run(detail, { fontSize: 11, color: C.accent4 })],
      { x: x + 0.12, y: y + 0.06, w: bw - 0.24, h: bh - 0.12, margin: 0, valign: "middle", isTextBox: true, objectName: "Chain text " + (i + 1) });
  });
  const mid = (r) => rows[r] + bh / 2;
  arrow(s, cols[0] + bw + 0.04, mid(0), cols[1] - 0.04, mid(0), C.accent2, "Arrow sensors to ADC");
  arrow(s, cols[1] + bw + 0.04, mid(0), cols[2] - 0.04, mid(0), C.accent2, "Arrow ADC to Arduino");
  arrow(s, cols[2] + bw / 2, rows[0] + bh + 0.04, cols[2] + bw / 2, rows[1] - 0.04, C.accent1, "Arrow Arduino to PI");
  arrow(s, cols[2] - 0.04, mid(1), cols[1] + bw + 0.04, mid(1), C.accent1, "Arrow PI to H-bridge");
  arrow(s, cols[1] - 0.04, mid(1), cols[0] + bw + 0.04, mid(1), C.accent1, "Arrow H-bridge to TEC");
  arrow(s, cols[0] + bw / 2, rows[1] - 0.04, cols[0] + bw / 2, rows[0] + bh + 0.04, C.accent2, "Arrow feedback to sensors");
  arrow(s, cols[1] + bw + 0.04, mid(2), cols[2] - 0.04, mid(2), C.accent4, "Arrow record to GUI");
  s.addText("feedback", { x: cols[0] + bw / 2 + 0.08, y: rows[0] + bh + 0.05, w: 1.0, h: 0.35, fontSize: 11, italic: true, color: C.accent2, margin: 0, isTextBox: true, objectName: "Feedback label" });

  card(s, x0, 5.9, 3 * bw + 2 * ag, 0.95, "Boundary note", C.background2);
  s.addText([
    run("Boundary condition for the analysis: ", { bold: true, color: C.accent1 }),
    run("the measured T1(t) at x = 0, not the setpoint and not the TEC thermistor."),
  ], { x: x0 + 0.2, y: 5.95, w: 3 * bw + 2 * ag - 0.4, h: 0.85, fontSize: 16, color: C.text1, margin: 0, valign: "middle", isTextBox: true, objectName: "Boundary note text" });
  s.addNotes(
    "Speaker: Kapil (about 65 s).\n" +
    "This is a boundary-value experiment. Six thermistors, one in the TEC plate and five in holes up the rod 25.4 mm apart, each sit in a divider with a 100 kilo-ohm resistor. The sketch averages 500 readings per rod channel, 1000 for the TEC, and converts with the beta equation. It computes the setpoint, 40 plus 16 sine of 2 pi t over tau, and runs PI on the TEC thermistor with Kp 12 and Ki 0.2. The TEC cools more weakly than it heats, so cooling commands are multiplied by 2.771 from our Module 4 calibration, then clamped to plus or minus 255, and the integral stops growing while the output is saturated. The sign picks which H-bridge input gets the PWM. Every half second the Arduino prints an 18-field record, and the Python GUI plots and saves every one. The key point: the analysis uses the measured T1 at x = 0 as the boundary, not the setpoint."
  );
}

// 4. Control ----------------------------------------------------------------
{
  const s = contentSlide("1 Boundary", "PI makes the TEC track; the rod base lags behind it", "1");
  picture(s, FIG("a5_naidu_fig1_control.png"), M, 1.3, CW, 4.75, "Setpoint, TEC and T1 traces with applied PWM for feedforward, P and PI at 100 s and PI at 200 and 300 s", "center");
  const call = [
    [[run("Feedforward 0.24, P 0.76 ", { bold: true }), run("of the 16 °C swing at 100 s; P leaves a −2.6 °C droop")], C.accent4],
    [[run("PI: 0.87, 0.94, 0.97 ", { bold: true }), run("at 100, 200, 300 s; lag 36°, 21°, 14°; meets our criteria from 300 s")], C.accent1],
    [[run("T1 = boundary: ", { bold: true }), run("0.40 of the swing, 38 s behind the setpoint at 300 s")], C.accent2],
  ];
  const gap = 0.3, cw = (CW - 2 * gap) / 3;
  call.forEach(([txt, col], i) => {
    const x = M + i * (cw + gap);
    s.addShape(pres.shapes.OVAL, { x, y: 6.2, w: 0.28, h: 0.28, fill: { color: col }, line: { color: col }, objectName: "Control dot " + (i + 1) });
    s.addText(txt, { x: x + 0.38, y: 6.08, w: cw - 0.4, h: 0.8, fontSize: 13, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "Control callout " + (i + 1) });
  });
  s.addNotes(
    "Speaker: Kapil (about 65 s).\n" +
    "Each panel is three settled cycles: setpoint, TEC thermistor and T1, with the PWM below. Feedforward alone gave only 24 percent of the 16 degree swing, about 81 degrees late, because the plate responds with a time constant of about a minute. P-only at Kp 12 reached 76 percent but sat 2.6 degrees low, because P needs a standing error to hold the roughly 35 counts that 40 degrees takes. The integral term removes that: PI reaches 87, 94 and 97 percent at 100, 200 and 300 s, with lags of 36, 21 and 14 degrees. Our criteria were mean within 1 degree, ratio 0.9 to 1.1 and lag under 15 degrees, so PI meets them from 300 s. Kp 20 tracked better but hit the clamp, and Ki 0.5 overshot, so we kept Kp 12, Ki 0.2. Now the blue T1 line: at 300 s it swings only 0.40 of the request, 38 s behind the setpoint. That is the real boundary."
  );
}

// 5. Rod model ----------------------------------------------------------------
pres.addSection({ title: "2 Rod model" });
{
  const s = contentSlide("2 Rod model", "Energy balance and Fourier's law give the rod equation", "2");
  // drawn slice of a vertical rod
  const rx = 1.35, ry = 1.45, rw = 1.0, rh = 5.1;
  s.addShape(pres.shapes.RECTANGLE, { x: rx, y: ry, w: rw, h: rh, fill: { color: C.background2 }, line: { color: C.accent4, width: 1 }, objectName: "Rod" });
  s.addShape(pres.shapes.RECTANGLE, { x: rx, y: 3.55, w: rw, h: 0.75, fill: { color: C.accent1, transparency: 25 }, line: { color: C.accent1, width: 1 }, objectName: "Rod slice dx" });
  s.addText("dx", { x: rx, y: 3.55, w: rw, h: 0.75, fontSize: 14, bold: true, color: C.background1, align: "center", valign: "middle", margin: 0, isTextBox: true, objectName: "Slice label" });
  arrow(s, rx + rw / 2, 5.35, rx + rw / 2, 4.38, C.accent1, "Conduction in");
  arrow(s, rx + rw / 2, 3.47, rx + rw / 2, 2.5, C.accent1, "Conduction out");
  arrow(s, rx + rw + 0.05, 3.92, rx + rw + 0.75, 3.92, C.accent2, "Side loss right");
  arrow(s, rx - 0.05, 3.92, rx - 0.48, 3.92, C.accent2, "Side loss left");
  s.addText("−kA ∂T/∂x in", { x: rx + rw + 0.1, y: 4.55, w: 1.9, h: 0.35, fontSize: 12, color: C.accent1, margin: 0, isTextBox: true, objectName: "Label in" });
  s.addText("out at x + dx", { x: rx + rw + 0.1, y: 2.75, w: 1.9, h: 0.35, fontSize: 12, color: C.accent1, margin: 0, isTextBox: true, objectName: "Label out" });
  s.addText("hP dx θ to air", { x: rx + rw + 0.8, y: 3.75, w: 1.6, h: 0.35, fontSize: 12, color: C.accent2, margin: 0, isTextBox: true, objectName: "Label side loss" });
  s.addText("x up from T1", { x: 0.35, y: 1.45, w: 0.9, h: 0.6, fontSize: 11, color: C.accent4, margin: 0, isTextBox: true, objectName: "Axis label" });
  arrow(s, 0.75, 6.4, 0.75, 2.1, C.accent4, "x axis");
  s.addText("TEC", { x: rx, y: 6.58, w: rw, h: 0.3, fontSize: 12, bold: true, color: C.accent1, align: "center", margin: 0, isTextBox: true, objectName: "TEC label" });

  // equations
  const ex = 5.0, ew = W - M - ex;
  card(s, ex, 1.45, ew, 2.45, "Equation card");
  s.addText([
    run("Slice of length dx, θ = T − T∞:", { color: C.accent4, fontSize: 15, breakLine: true }),
    run("ρcA ∂θ/∂t = kA ∂²θ/∂x² − hPθ", { bold: true, fontSize: 24, breakLine: true }),
    run("∂θ/∂t = κ ∂²θ/∂x² − νθ", { bold: true, fontSize: 28, color: C.accent1, breakLine: true }),
    run("κ = k/(ρc)        ν = hP/(ρcA) = 2h/(ρcR)", { fontSize: 18 }),
  ], { x: ex + 0.3, y: 1.55, w: ew - 0.6, h: 2.25, color: C.text1, margin: 0, valign: "middle", paraSpaceAfter: 6, isTextBox: true, objectName: "Rod equation" });

  const items = [
    [[run("One temperature per cross-section: ", { bold: true }), run("transverse Biot (ν/κ)R²/4 = 1.9 × 10"), sup("−4")]],
    [[run("Linear side loss ", { bold: true }), run("(Newton cooling) and constant k, ρ, c")]],
    [[run("Insulated top; ", { bold: true }), run("constant room temperature T∞")]],
    [[run("Units: ", { bold: true }), run("every term is K/s; κ in m"), sup("2"), run("/s, ν in s"), sup("−1")]],
  ];
  items.forEach((t, i) => {
    const y = 4.2 + i * 0.62;
    circle(s, ex, y + 0.04, 0.36, String(i + 1), C.accent2, "Assumption " + (i + 1), 13);
    s.addText(t[0], { x: ex + 0.5, y, w: ew - 0.5, h: 0.45, fontSize: 16, color: C.text1, margin: 0, valign: "middle", isTextBox: true, objectName: "Assumption text " + (i + 1) });
  });
  s.addNotes(
    "Speaker: Sammy (about 45 s).\n" +
    "Take a thin slice of the rod. Its stored energy changes because Fourier's law conducts heat in from below and out above, and Newton cooling loses h P dx theta through the side, with theta the temperature above room. Dividing by rho c A gives the rod equation: d theta dt = kappa d2 theta dx2 minus nu theta, with kappa = k over rho c and nu = 2h over rho c R for a round rod. Every term is kelvin per second. The assumptions: one temperature per cross-section, fine because the transverse Biot number is 1.9 times 10 to the minus 4; linear side loss with constant properties; an insulated top and a steady room."
  );
}

// 6. Solution -----------------------------------------------------------------
{
  const s = contentSlide("2 Rod model", "Decay and lag: two slopes for two unknowns", "2");
  const lx = M, lw = 5.55;
  s.addText([
    run("Base θ(0, t) = B₀ cos ωt; try θ = Re[B₀ e", { breakLine: false }), sup("−sx"), run(" e"), sup("iωt"), run("]", { breakLine: true }),
    run("s² = (ν + iω)/κ,  s = q + iq′", { breakLine: true }),
    run("θ = B₀ e"), sup("−qx"), run(" cos(ωt − q′x)", { bold: true, color: C.accent1, breakLine: true }),
    run("q² − q′² = ν/κ        2qq′ = ω/κ"),
  ], { x: lx, y: 1.4, w: lw, h: 2.2, fontSize: 18, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 10, isTextBox: true, objectName: "Solution steps" });
  card(s, lx, 3.75, lw, 1.15, "Inverse relations card", C.background2);
  s.addText("κ = ω/(2qq′)      ν = κ(q² − q′²)", { x: lx + 0.2, y: 3.8, w: lw - 0.4, h: 1.05, fontSize: 26, bold: true, fontFace: THEME.headFontFace, color: C.accent1, margin: 0, valign: "middle", align: "center", isTextBox: true, objectName: "Inverse relations" });
  s.addText([
    run("Why both slopes: ", { bold: true }),
    run("amplitude decay q alone mixes diffusion with side loss. The phase slope q′ gives the second equation, so κ and ν separate. With no side loss q = q′; side loss makes q > q′.", { breakLine: true }),
  ], { x: lx, y: 5.1, w: lw, h: 1.7, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "Why both" });
  const fx = 6.45;
  const p = picture(s, FIG("a5_naidu_fig2_lengths.png"), fx, 1.4, W - M - fx, 4.6, "Characteristic lengths 1/q, 1/q prime and 1/m against forcing period from our kappa and nu", "center");
  s.addText("1/q and 1/q′ grow as the period grows; 1/m = √(κ/ν) = 229 mm is fixed. T5 at 101.6 mm is 0.9 to 1.9 amplitude lengths from T1.", { x: fx, y: p.y + p.h + 0.12, w: W - M - fx, h: 0.7, fontSize: 12, color: C.accent4, margin: 0, isTextBox: true, objectName: "Lengths caption" });
  s.addNotes(
    "Speaker: Sammy (about 60 s).\n" +
    "Drive the base with B-nought cos omega t and try a complex exponential. Substituting gives s squared = (nu + i omega) over kappa. Writing s = q + i q-prime, the amplitude decays as e to the minus q x and the phase lags by q-prime x. Matching real and imaginary parts gives q squared minus q-prime squared = nu over kappa and 2 q q-prime = omega over kappa, so kappa = omega over 2 q q-prime and nu = kappa times q squared minus q-prime squared. That's why we need both slopes: amplitude decay alone mixes diffusion with side loss, and the phase gives the second equation. With no loss, q equals q-prime. The plot shows these lengths from our kappa and nu: 1/q is 54 mm at 100 s and 113 mm at 500 s, and 1/m is 229 mm at every period."
  );
}

// 7. Data to q and q' -----------------------------------------------------------
pres.addSection({ title: "3 q and q′" });
{
  const s = contentSlide("3 q and q′", "From the temperatures to the two slopes", "3");
  picture(s, FIG("a5_naidu_fig3_spatial.png"), M, 1.3, CW, 4.1, "Log amplitude and unwrapped phase against position for five periods, and kappa per window", "center");
  const call = [
    [[run("1  Per sensor: ", { bold: true }), run("T = a + B cos(ωt + φ), plus drift and 2nd, 3rd harmonics; calibration offsets applied")]],
    [[run("2  Along the rod: ", { bold: true }), run("ln B and unwrapped φ vs x give q and q′ (finite rod, insulated top)")]],
    [[run("Settled: ", { bold: true }), run("every amplitude within 3 % and phase within 0.05 rad of the cycle before; at least 5 cycles")]],
  ];
  const gap = 0.3, cw = (CW - 2 * gap) / 3;
  call.forEach(([txt], i) => {
    const x = M + i * (cw + gap);
    card(s, x, 5.6, cw, 1.25, "Method card " + (i + 1));
    s.addText(txt, { x: x + 0.18, y: 5.65, w: cw - 0.36, h: 1.15, fontSize: 14, color: C.text1, margin: 0, valign: "middle", isTextBox: true, objectName: "Method text " + (i + 1) });
  });
  s.addNotes(
    "Speaker: Kapil (about 50 s).\n" +
    "Two stages. First, each sensor's settled cycles are fitted to a + B cos(omega t + phi), plus drift and two harmonics, with the bath calibration offsets applied in the analysis, never in the raw files. A window counts only once every amplitude is within 3 percent and every phase within 0.05 radians of the cycle before, for at least five cycles. Second, along the rod: log amplitude on the left and unwrapped phase in the middle, for the five production periods. Steeper at short periods, as expected. The lines are one kappa and nu for everything, using the finite rod with an insulated top, not separate fits. On the right, kappa from all 13 windows is flat with period."
  );
}

// 8. q, q' to k and h -------------------------------------------------------------
pres.addSection({ title: "4 k and h" });
{
  const s = contentSlide("4 k and h", "From q and q′ to κ, ν, then k and h", "4");
  const hdr = { bold: true, color: C.background1, fill: { color: C.accent2 }, fontSize: 13, align: "center", valign: "middle" };
  const cell = (t, o) => ({ text: t, options: Object.assign({ fontSize: 13, color: C.text1, align: "center", valign: "middle" }, o || {}) });
  const rows = [
    [
      { text: "Period", options: Object.assign({}, hdr) }, { text: "Run", options: Object.assign({}, hdr) },
      { text: "q (1/m)", options: Object.assign({}, hdr) }, { text: "q′ (1/m)", options: Object.assign({}, hdr) },
      { text: [run("κ (10"), sup("−5"), run(" m"), sup("2"), run("/s)")], options: Object.assign({}, hdr) },
      { text: [run("ν (10"), sup("−3"), run(" s"), sup("−1"), run(")")], options: Object.assign({}, hdr) },
    ],
    [cell("100 s"), cell("16 Nov"), cell("18.76 ± 0.24"), cell("18.21 ± 0.23"), cell("9.20 ± 0.16"), cell("1.84 ± 1.11")],
    [cell("200 s"), cell("16 Nov"), cell("13.34 ± 0.16"), cell("12.87 ± 0.15"), cell("9.15 ± 0.15"), cell("1.12 ± 0.52")],
    [cell("300 s"), cell("4 Nov"), cell("10.94 ± 0.12"), cell("10.27 ± 0.12"), cell("9.33 ± 0.15"), cell("1.32 ± 0.35")],
    [cell("400 s"), cell("18 Nov"), cell("9.70 ± 0.19"), cell("8.72 ± 0.16"), cell("9.29 ± 0.25"), cell("1.68 ± 0.43")],
    [cell("480 s"), cell("16 Nov"), cell("9.02 ± 0.13"), cell("7.90 ± 0.11"), cell("9.19 ± 0.18"), cell("1.74 ± 0.26")],
    [cell("All 13 windows", { bold: true, colspan: 4 }), cell("9.26 ± 0.15", { bold: true, color: C.accent1 }), cell("1.76 ± 0.12", { bold: true, color: C.accent1 })],
  ];
  const tw = 7.6;
  s.addTable(rows, {
    x: M, y: 1.4, w: tw, colW: [1.0, 1.0, 1.45, 1.45, 1.35, 1.35], rowH: 0.48,
    border: { type: "solid", pt: 0.75, color: X.lt2 }, fill: { color: X.lt1 }, margin: 0.04, objectName: "Parameter table",
  });
  s.addText("Finite-rod fits of the five production windows (480 s stands in for 500 s). Per-window errors are statistical; the combined row includes the common position, L and D error.", { x: M, y: 4.85, w: tw, h: 0.6, fontSize: 11, color: C.accent4, margin: 0, isTextBox: true, objectName: "Table caption" });
  card(s, M, 5.55, tw, 1.3, "Formula card");
  s.addText([
    run("k = κρc = 224 ± 4 W/(m K)", { bold: true, fontSize: 20, color: C.accent1 }),
    run("     h = νρcR/2 = 13.6 ± 0.9 W/(m", { bold: true, fontSize: 20, color: C.accent1 }), sup("2", { bold: true, fontSize: 20, color: C.accent1 }), run(" K)", { bold: true, fontSize: 20, color: C.accent1, breakLine: true }),
    run("ρ = 2700 kg/m³, c = 896 J/(kg K) (ASM data sheet, Lienhard Table A.1); R = 6.379 mm", { fontSize: 13, color: C.text1 }),
  ], { x: M + 0.2, y: 5.6, w: tw - 0.4, h: 1.2, margin: 0, valign: "middle", paraSpaceAfter: 4, isTextBox: true, objectName: "k and h formulas" });

  const cx = M + tw + 0.35, cwid = W - M - cx;
  s.addChart(pres.charts.BAR, [{ name: "Uncertainty in k", labels: ["Fit (statistical)", "Positions, L, D", "ρ and c (handbook)"], values: [1.2, 3.3, 2.5] }], {
    x: cx, y: 1.4, w: cwid, h: 3.9, barDir: "bar",
    showTitle: true, title: "Uncertainty in k, W/(m K)", titleFontSize: 14, titleColor: X.dk1, titleFontFace: "+mn-lt",
    chartColors: [X.accent2], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: X.dk1, dataLabelFontFace: "+mn-lt", dataLabelFormatCode: "0.0",
    catAxisLabelColor: X.dk1, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", valAxisLabelColor: X.accent4, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 4, valGridLine: { color: "E3E6EA", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false, objectName: "Uncertainty budget chart",
  });
  s.addText("Added in quadrature: 3.6 from fit and geometry, 2.5 from ρ and c, 4.3 in total. The sensor positions dominate.", { x: cx, y: 5.45, w: cwid, h: 1.0, fontSize: 13, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "Budget note" });
  s.addNotes(
    "Speaker: Sammy (about 60 s).\n" +
    "These are the five production windows, one per period. Kappa = omega over 2 q q-prime comes out between 9.15 and 9.33 in every one. Nu is a small difference of two nearly equal numbers, so it's noisy at short periods and best at long ones. All 13 windows together give kappa 9.26 plus or minus 0.15 and nu 1.76 plus or minus 0.12. Then k = kappa rho c with handbook rho 2700 and c 896, so 224 plus or minus 4, and h = nu rho c R over 2 = 13.6 plus or minus 0.9. Units: square metres per second times kilograms per cubic metre times joules per kilogram kelvin is watts per metre kelvin. The chart is the error budget for k: the fit itself is only 1.2; the shared uncertainty in sensor positions, L and D is 3.3, because kappa goes as the spacing squared; rho and c add 2.5."
  );
}

// 9. Model against data ---------------------------------------------------------
pres.addSection({ title: "5 Credibility" });
{
  const s = contentSlide("5 Credibility", "The model, driven by T1, reproduces the rod", "5");
  const p = picture(s, FIG("stage6_300s_overlay.png"), M, 1.3, 7.75, 4.95, "Measured temperatures T1 to T5 at 300 s with the finite-rod prediction driven by the measured T1, and residuals", "left");
  s.addText("4 Nov, 300 s, cycles 2 to 7 (887 to 2687 s). Dashed: finite-rod theory with κ = 9.26, ν = 1.76 and the cosine fitted to T1 as the boundary; nothing else is fitted.",{ x: M, y: p.y + p.h + 0.1, w: p.w, h: 0.55, fontSize: 11, color: C.accent4, margin: 0, isTextBox: true, objectName: "Overlay caption" });
  const cx = M + 7.75 + 0.35, cw = W - M - cx;
  const pts = [
    [[run("300 s, T3 to T5: ", { bold: true }), run("amplitudes within 0.8 to 1.3 %, lags within 0.02 rad")], C.accent6],
    [[run("All 13 windows: ", { bold: true }), run("within 3 % and 0.07 rad (numerical model driven by the measured T1 over each run)")], C.accent6],
    [[run("Mean profile: ", { bold: true }), run("m = 4.32 ± 0.07 per m against √(ν/κ) = 4.37 ± 0.15")], C.accent6],
    [[run("Finite length at T5: ", { bold: true }), run("0.13 % (100 s) to 4.07 % (480 s); finite-rod fit used")], C.accent6],
    [[run("T2 reads 2 to 6 % high; ", { bold: true }), run("dropping it moves κ by −0.2 %")], C.accent3],
  ];
  pts.forEach(([txt, col], i) => {
    const y = 1.35 + i * 1.08;
    circle(s, cx, y + 0.06, 0.34, String(i + 1), col, "Check " + (i + 1), 13);
    s.addText(txt, { x: cx + 0.48, y, w: cw - 0.48, h: 0.95, fontSize: 15, color: C.text1, margin: 0, valign: "top", isTextBox: true, objectName: "Check text " + (i + 1) });
  });
  s.addNotes(
    "Speaker: Kapil (about 50 s).\n" +
    "Is the model right? We hold kappa and nu fixed, drive the rod equation with T1, and compare with T2 to T5, fitting nothing else. At 300 s the amplitudes at T3 to T5 match within about 1 percent and the lags within 0.02 radians; across all 13 windows it's within 3 percent and 0.07 radians. The residual panel is mostly a steady offset in the mean, 0.3 to 0.5 degrees, because that day's room temperature came from an earlier baseline while the rod was still warm. The mean profile gives m = 4.32 per metre against 4.37 from the oscillation, so both see the same heat loss. T2 reads 2 to 6 percent high on every day, but leaving it out moves kappa by only 0.2 percent."
  );
}

// 10. Credibility and limits ------------------------------------------------------
{
  const s = contentSlide("5 Credibility", "What we trust, and the one thing we cannot explain", "5");
  s.addChart(pres.charts.BAR, [{ name: "k", labels: ["6061-T6 handbook", "Top of 6061 tempers", "Our rod", "Pure aluminium"], values: [167, 202, 224, 237] }], {
    x: M, y: 1.35, w: 5.5, h: 3.7, barDir: "bar",
    showTitle: true, title: "Thermal conductivity k, W/(m K)", titleFontSize: 14, titleColor: X.dk1, titleFontFace: "+mn-lt",
    chartColors: [X.accent4, X.accent4, X.accent1, X.accent4], showValue: true, dataLabelPosition: "outEnd", dataLabelFontSize: 13, dataLabelColor: X.dk1, dataLabelFontFace: "+mn-lt",
    catAxisLabelColor: X.dk1, catAxisLabelFontSize: 12, catAxisLabelFontFace: "+mn-lt", valAxisLabelColor: X.accent4, valAxisLabelFontSize: 11, valAxisLabelFontFace: "+mn-lt",
    valAxisMinVal: 0, valAxisMaxVal: 270, valGridLine: { color: "E3E6EA", size: 0.5 }, catGridLine: { style: "none" }, showLegend: false, objectName: "k comparison chart",
  });
  s.addText("Ours: 224 ± 4, 34 % (13σ) above 167, 5.0σ above 202, 3.0σ below 237. Sources: ASM data sheet, Lienhard Table A.1, Wikipedia (6061).", { x: M, y: 5.1, w: 5.5, h: 0.55, fontSize: 12, color: C.accent4, margin: 0, isTextBox: true, objectName: "Chart caption" });
  card(s, M, 5.75, 5.5, 1.1, "h card");
  s.addText([
    run("h = 13.6 ± 0.9 W/(m", { bold: true }), sup("2", { bold: true }), run(" K) ", { bold: true }),
    run("is 1.8 to 2.3 times still-air convection plus radiation for a vertical rod (6.0 to 7.6). Likely cause: the radiator fans next to the TEC."),
  ], { x: M + 0.18, y: 5.8, w: 5.14, h: 1.0, fontSize: 13, color: C.text1, margin: 0, valign: "middle", isTextBox: true, objectName: "h comparison" });

  const rx = M + 5.5 + 0.4, rw = W - M - rx;
  card(s, rx, 1.35, rw, 2.55, "Ruled out card");
  s.addText("Checked and ruled out", { x: rx + 0.2, y: 1.42, w: rw - 0.4, h: 0.4, fontSize: 16, bold: true, color: C.accent6, margin: 0, isTextBox: true, objectName: "Ruled out heading" });
  s.addText([
    run("Sensor spacing: calipers read 25.4 mm; 34 % would need about 22 mm", { bullet: true, breakLine: true }),
    run("Finite length (at most 4 % at T5, fitted) and thick-rod effects (Biot 1.9 × 10⁻⁴)", { bullet: true, breakLine: true }),
    run("Frequency effects: no trend of κ with period (χ² 7.5 for 12)", { bullet: true, breakLine: true }),
    run("T2 alone: −0.2 % on κ", { bullet: true }),
  ], { x: rx + 0.2, y: 1.85, w: rw - 0.4, h: 2.0, fontSize: 14, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true, objectName: "Ruled out list" });
  card(s, rx, 4.1, rw, 2.75, "Still open card");
  s.addText("Still open (direction of bias)", { x: rx + 0.2, y: 4.17, w: rw - 0.4, h: 0.4, fontSize: 16, bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "Still open heading" });
  s.addText([
    run("Sensor contact and bead depth: a bead that reads as if closer to T1 lowers q and q′ and raises κ", { bullet: true, breakLine: true }),
    run("Alloy or temper not 6061-T6: k changes directly; unverified", { bullet: true, breakLine: true }),
    run("ρ and c from handbooks: c rises with temperature, which would make k low, not high", { bullet: true, breakLine: true }),
    run("Side loss not uniform (fans, warm plume from the TEC stage): ν is an average over the sensors", { bullet: true }),
  ], { x: rx + 0.2, y: 4.6, w: rw - 0.4, h: 2.2, fontSize: 14, color: C.text1, margin: 0, valign: "top", paraSpaceAfter: 4, isTextBox: true, objectName: "Still open list" });
  s.addNotes(
    "Speaker: Sammy (about 60 s).\n" +
    "So how far do we trust this? Kappa and nu are internally consistent. But k = 224 is 34 percent above the 6061-T6 handbook value of 167, 13 sigma, and even above the top of the range for all 6061 tempers, though below pure aluminium. We checked the obvious causes: calipers confirm the 25.4 mm spacing, and explaining it would need about 22 mm; finite-length and Biot effects are small and handled; there's no trend with frequency; and T2 doesn't drive it. Still open: thermal contact, since a sensor that reads as if closer to T1 makes kappa too high; the alloy itself, which we haven't verified; and handbook rho and c, though c rising with temperature would push k down. For h, 13.6 is about twice the still-air estimate for a vertical rod, and the radiator fans next to the TEC are the likely reason. So our h describes this bench, not still air."
  );
}

// 11. Conclusion and next step ----------------------------------------------------
pres.addSection({ title: "Close" });
{
  const s = pres.addSlide({ masterName: "DARK_CLOSE", sectionTitle: "Close" });
  s.addText("What we learned, and what we would measure next", { placeholder: "title" });
  const learned = [
    "Amplitude decay and phase lag separate diffusion from side loss: one κ, ν pair fits 13 windows and reproduces T(x, t) with no further fitting.",
    "k = 224 ± 4 W/(m K) is precise but 34 % above 6061-T6; h = 13.6 ± 0.9 W/(m² K) reflects moving air on the bench.",
    "The boundary is the measured T1, so imperfect tracking of the setpoint does not bias κ or ν.",
  ];
  s.addText("What we learned", { x: M, y: 1.55, w: 6.6, h: 0.45, fontSize: 18, bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "Learned heading" });
  learned.forEach((t, i) => {
    const y = 2.25 + i * 1.4;
    circle(s, M, y + 0.27, 0.55, String(i + 1), C.accent1, "Learned " + (i + 1), 18);
    s.addText(t, { x: M + 0.8, y, w: 6.0, h: 1.1, fontSize: 18, color: C.background1, margin: 0, valign: "middle", isTextBox: true, objectName: "Learned text " + (i + 1) });
  });
  const nx = 7.85, nw = W - M - nx;
  s.addShape(pres.shapes.ROUNDED_RECTANGLE, { x: nx, y: 1.45, w: nw, h: 4.85, rectRadius: 0.08, fill: { color: "343A46" }, line: { color: "343A46" }, objectName: "Next card" });
  s.addText("Next measurements", { x: nx + 0.3, y: 1.6, w: nw - 0.6, h: 0.45, fontSize: 18, bold: true, color: C.accent1, margin: 0, isTextBox: true, objectName: "Next heading" });
  const next = [
    "Same-day repeat with T2 to T5 in different holes: tests sensor geometry and contact",
    "If κ stays at 9.26: check the material, by weighing the rod for ρ or by running a rod of certified alloy in the same rig",
    "Shield the radiator fans from the rod to test the airflow explanation of h",
  ];
  next.forEach((t, i) => {
    const y = 2.25 + i * 1.3;
    circle(s, nx + 0.3, y + 0.3, 0.42, String(i + 1), C.accent2, "Next " + (i + 1), 15);
    s.addText(t, { x: nx + 0.9, y, w: nw - 1.2, h: 1.05, fontSize: 16, color: C.background1, margin: 0, valign: "middle", isTextBox: true, objectName: "Next text " + (i + 1) });
  });
  s.addText(`Questions welcome.   Frozen commit ${COMMIT}   |   ${REPO}`, { x: M, y: 6.6, w: CW - 0.8, h: 0.4, fontSize: 14, color: C.background2, margin: 0, isTextBox: true, objectName: "Close footer" });
  s.addNotes(
    "Speakers: Kapil then Sammy (about 35 s in total).\n" +
    "Kapil: To sum up, measuring both the decay and the lag separates diffusion from side loss, and one kappa and nu describes all 13 windows. Because T1 is the boundary, imperfect tracking doesn't bias the result. Sammy: k is precise to 2 percent but 34 percent above the handbook, and h tells us about the airflow on our bench. Next we'd repeat on one day with the sensors in different holes; if kappa doesn't move, we'd check the material, and we'd shield the fans to test h. Thanks, we're happy to take questions."
  );
}

// ---------------------------------------------------------------- write + theme
(async () => {
  await pres.writeFile({ fileName: OUT });
  const skillDir = process.env.PPTX_SKILL_DIR || "/sessions/tender-brave-noether/mnt/.claude/skills/pptx";
  const skillTheme = path.join(skillDir, "scripts", "apply_theme.js");
  if (fs.existsSync(skillTheme)) {
    const { applyTheme } = require(skillTheme);
    await applyTheme(OUT, THEME);
  } else {
    await writeThemeColours(OUT, THEME);
  }
  console.log(`wrote ${OUT} (commit ${COMMIT})`);
})().catch((e) => { console.error(e); process.exit(1); });

// Minimal fallback: put the theme's twelve colours and its name into ppt/theme/theme1.xml.
async function writeThemeColours(file, theme) {
  const JSZip = require(require.resolve("jszip", { paths: [require.resolve("pptxgenjs")] }));
  const zip = await JSZip.loadAsync(fs.readFileSync(file));
  const part = "ppt/theme/theme1.xml";
  const slots = ["dk1", "lt1", "dk2", "lt2", "accent1", "accent2", "accent3", "accent4", "accent5", "accent6", "hlink", "folHlink"];
  const scheme = `<a:clrScheme name="${theme.name}">` + slots.map((k) => `<a:${k}><a:srgbClr val="${theme.colors[k]}"/></a:${k}>`).join("") + "</a:clrScheme>";
  const xml = (await zip.file(part).async("string")).replace(/<a:clrScheme\b[\s\S]*?<\/a:clrScheme>/, () => scheme);
  zip.file(part, xml);
  fs.writeFileSync(file, await zip.generateAsync({ type: "nodebuffer" }));
}
