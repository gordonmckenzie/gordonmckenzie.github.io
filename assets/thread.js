// The rope: four strands and a red thread, twisted together. It enters from the right,
// runs down beside the career, and loses a strand at each stop, until only the thread
// and the first strand are left. Decoration only: the page reads the same without it.
{
  const NS = "http://www.w3.org/2000/svg";
  const TAU = Math.PI * 2;
  const journey = document.getElementById("journey");
  const svg = document.getElementById("rope");
  const loom = document.getElementById("loom");
  const axis = document.getElementById("axis");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  const css = getComputedStyle(document.documentElement);
  const colour = (name) => css.getPropertyValue(name).trim();

  const make = (tag, attrs, parent) => {
    const el = document.createElementNS(NS, tag);
    for (const k in attrs) el.setAttribute(k, attrs[k]);
    parent.append(el);
    return el;
  };

  const guide = make("path", { fill: "none", stroke: colour("--rule"), "stroke-width": 2 }, svg);
  const backs = make("g", {}, svg);
  const edges = make("g", {}, svg);  // a gap either side of a strand where it crosses in front
  const fronts = make("g", {}, svg);
  const strands = ["ai", "engineering", "research", "medicine", "red"].map((name, i) => {
    const fill = colour("--" + name);
    return {
      name, phase: (i * TAU) / 5, stop: document.querySelector(`[data-strand=${name}]`),
      back: make("path", { fill }, backs),
      edge: make("path", { fill: "none", stroke: colour("--rag"), "stroke-width": 2.5 }, edges),
      front: make("path", { fill }, fronts),
      peel: make("path", { fill: "none", stroke: fill, "stroke-width": 3.5, "stroke-linecap": "round", pathLength: 1, "stroke-dasharray": "1 1" }, fronts),
    };
  });
  const tail = make("path", { fill: "none", stroke: colour("--red"), "stroke-width": 4, "stroke-linecap": "round" }, fronts);
  const origin = make("circle", { r: 10, fill: colour("--red") }, fronts);

  let rope = [];     // samples along the centre line: x, y, normal, amplitude, width, twist
  let heroEnd = 0;   // index of the sample where the sweep ends and the straight run begins
  let endY = 0;
  let shown = 0;     // how many samples are drawn so far

  const smooth = (t) => t * t * (3 - 2 * t);

  function layout() {
    const box = journey.getBoundingClientRect();
    const W = box.width, H = box.height;
    const area = loom.getBoundingClientRect();
    const top = area.top - box.top, h = area.height;
    const ax = axis.getBoundingClientRect().left - box.left;
    const wide = W >= 760;
    svg.setAttribute("viewBox", `0 0 ${W} ${H}`);

    // The sweep. On a phone it crosses under the name; on a wide screen it drops down
    // the right-hand side and passes below the introduction.
    const p = wide
      ? [[W * .88, -70], [W * .99, h * 1.12], [ax, h * .82], [ax, h * 1.14]]
      : [[W + 70, top + h * .24], [W * .3, top + h * .1], [ax, top + h * .38], [ax, top + h * 1.02]];
    const at = (t, k) => {
      const u = 1 - t;
      return u * u * u * p[0][k] + 3 * u * u * t * p[1][k] + 3 * u * t * t * p[2][k] + t * t * t * p[3][k];
    };
    const big = wide ? Math.min(66, W * .046) : 34, small = wide ? 10 : 8.5;
    const thick = wide ? 22 : 13, thin = wide ? 5.5 : 5;

    const last = strands[3].stop.querySelector(".joined").getBoundingClientRect();
    endY = last.top - box.top + 10;

    const line = [];
    for (let i = 0; i <= 260; i++) line.push([at(i / 260, 0), at(i / 260, 1), i / 260]);
    for (let y = p[3][1] + 4; y < endY; y += 4) line.push([ax, y, 1]);

    let twist = 0;
    rope = line.map(([x, y, t], i) => {
      const a = line[Math.max(0, i - 1)], b = line[Math.min(line.length - 1, i + 1)];
      const dx = b[0] - a[0], dy = b[1] - a[1], len = Math.hypot(dx, dy) || 1;
      const s = smooth(Math.min(1, t * 1.02));
      const amp = big + (small - big) * s;
      if (i) twist += (Math.hypot(x - line[i - 1][0], y - line[i - 1][1]) * TAU) / (amp * 9.5);
      return { x, y, nx: -dy / len, ny: dx / len, amp, w: thick + (thin - thick) * s, twist };
    });
    heroEnd = 260;

    guide.setAttribute("d", `M${ax} ${p[3][1]}V${endY}`);
    origin.setAttribute("cx", ax);
    origin.setAttribute("cy", endY + 44);
    for (const s of strands) {
      if (!s.stop) { s.until = endY; continue; }
      const j = s.stop.querySelector(".joined").getBoundingClientRect();
      const x = j.left - box.left - 14, y = j.top - box.top + 10;
      s.until = y - 46;
      s.to = [x, y];
    }
    }

  function draw(time) {
    const from = scrollY - 60;
    const to = scrollY + innerHeight + 60;
    const spin = time * .00055;
    const n = Math.min(rope.length, Math.round(shown));
    const tip = n ? rope[n - 1].y : 0;

    for (const s of strands) {
      let back = "", front = "", edge = "", run = [], side = 0;
      const flush = () => {
        if (run.length > 1) {
          let d = "";
          for (let i = 0; i < run.length; i++) d += (i ? "L" : "M") + run[i][0] + " " + run[i][1];
          let far = "";
          for (let i = run.length - 1; i >= 0; i--) far += "L" + run[i][2] + " " + run[i][3];
          if (side > 0) { front += d + far + "Z"; edge += d + "M" + far.slice(1); }
          else back += d + far + "Z";
        }
      };
      for (let i = 0; i < n; i++) {
        const q = rope[i];
        if (i > heroEnd && (q.y < from || q.y > to)) continue;
        if (q.y > s.until && i > heroEnd) break;
        const a = q.twist + s.phase - spin, depth = Math.cos(a);
        const loose = n < rope.length ? smooth(Math.min(1, (n - i) / 26)) : 1;  // the tip is drawn together
        const off = Math.sin(a) * q.amp * loose, w = ((.45 + .55 * loose) * q.w * (.62 + .38 * Math.abs(depth))) / 2;
        const point = [
          (q.x + q.nx * (off - w)).toFixed(1), (q.y + q.ny * (off - w)).toFixed(1),
          (q.x + q.nx * (off + w)).toFixed(1), (q.y + q.ny * (off + w)).toFixed(1),
        ];
        const now = depth >= 0 ? 1 : -1;
        if (now !== side) { run.push(point); flush(); run = run.slice(-3, -1); side = now; }  // overlap, so no seam shows
        run.push(point);
      }
      flush();
      s.back.setAttribute("d", back);
      s.edge.setAttribute("d", edge);
      s.front.setAttribute("d", front);

      if (s.to) {
        // Where the strand is as it leaves the rope, then a curve out to its stop.
        const i = rope.findIndex((q, k) => k > heroEnd && q.y >= s.until);
        const q = rope[i < 0 ? rope.length - 1 : i];
        const off = Math.sin(q.twist + s.phase - spin) * q.amp;
        const x = q.x + q.nx * off;
        s.peel.setAttribute("d", `M${x.toFixed(1)} ${s.until}C${x.toFixed(1)} ${s.until + 34} ${q.x + 8} ${s.to[1]} ${s.to[0]} ${s.to[1]}`);
        const drawn = Math.max(0, Math.min(1, (tip - s.until) / 40));
        s.peel.setAttribute("stroke-dashoffset", 1 - drawn);
        s.peel.setAttribute("visibility", drawn ? "visible" : "hidden");
      }
    }

    // The thread itself runs on a little further, to where it all started.
    const done = tip >= endY - 8;
    const q = rope[rope.length - 1], x0 = q.x + q.nx * Math.sin(q.twist + strands[4].phase - spin) * q.amp;
    tail.setAttribute("d", done ? `M${x0.toFixed(1)} ${q.y}C${x0.toFixed(1)} ${endY + 20} ${q.x} ${endY + 20} ${q.x} ${endY + 44}` : "");
    origin.setAttribute("visibility", done ? "visible" : "hidden");
  }

  // The rope reaches as far as the reader has: the sweep on load, the rest with the scroll.
  const goal = () => {
    const y = scrollY + innerHeight * .78;
    let i = heroEnd;
    if (y > rope[heroEnd].y) i = heroEnd + Math.floor((y - rope[heroEnd].y) / 4);
    return Math.min(rope.length, i);
  };

  let ticking = false, before = 0, seen = true;
  function frame(time) {
    if (!seen || still.matches) { ticking = false; return; }
    if (time - before >= 30) {
      const dt = Math.min(64, time - before);
      const gap = goal() - shown;
      if (gap > 0) shown += shown < heroEnd ? Math.min(gap, dt * .15) : Math.min(gap, Math.max(1, gap * .14));
      before = time;
      draw(time);
    }
    requestAnimationFrame(frame);
  }
  function start() {
    if (still.matches) { shown = rope.length; draw(0); return; }
    if (!ticking && seen) { ticking = true; requestAnimationFrame(frame); }
  }

  layout();
  start();
  const resized = new ResizeObserver(() => { layout(); start(); });
  resized.observe(journey);
  const inView = new IntersectionObserver(([e]) => { seen = e.isIntersecting; start(); });
  inView.observe(journey);
  still.addEventListener("change", start);
  // With motion off, only the part on screen is drawn, so redraw as the page moves.
  addEventListener("scroll", () => { if (still.matches) draw(0); }, { passive: true });

  // The Upthread's strands draw themselves in when they come into view.
  const fan = document.querySelector(".fan");
  fan.classList.add("wait");
  const fanSeen = new IntersectionObserver(([e]) => {
    if (e.isIntersecting) { fan.classList.remove("wait"); fanSeen.disconnect(); }
  }, { threshold: .2 });
  fanSeen.observe(fan);
  if (still.matches) document.querySelectorAll("svg").forEach((s) => s.pauseAnimations?.());
}
