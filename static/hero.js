// The background of the start page: drifting points joined by thin lines.
// The canvas element's opacity (style.css) caps everything drawn here, also
// where lines cross, so the text above keeps its contrast.
(() => {
  const hero = document.querySelector(".hero");
  const canvas = hero.querySelector("canvas");
  const ctx = canvas.getContext("2d");
  const still = matchMedia("(prefers-reduced-motion: reduce)");
  // primary and secondary of the web UIs, and a few in a faint terminal green
  const color = (i) => (i % 13 === 0 ? "#5cff9a" : i % 3 === 0 ? "#b1cbcf" : "#9ccfd6");
  let width, height, reach, points = [];
  let frame = 0, last = 0, time = 0, visible = false; // until observed

  function resize() {
    // Without style.css the canvas box follows the bitmap: wait for the style.
    if (getComputedStyle(canvas).position !== "absolute") return;
    width = canvas.clientWidth;
    height = canvas.clientHeight;
    const ratio = Math.min(devicePixelRatio || 1, 2);
    canvas.width = width * ratio;
    canvas.height = height * ratio;
    ctx.setTransform(ratio, 0, 0, ratio, 0, 0);
    const count = Math.min(width < 600 ? 40 : 80, Math.round((width * height) / 8000));
    // The distance at which each point has a handful of neighbours.
    reach = Math.sqrt((width * height) / count) * 1.5;
    points = Array.from({ length: count }, (_, i) => points[i] || {
      x: Math.random(), y: Math.random(),
      vx: (Math.random() - 0.5) * 12, vy: (Math.random() - 0.5) * 6, // px a second
    });
    run();
  }

  // Position in [-reach, size + reach], so that a point wraps around unseen.
  const wrap = (v, size) => ((((v + reach) % (size + 2 * reach)) + size + 2 * reach) % (size + 2 * reach)) - reach;

  function draw() {
    ctx.clearRect(0, 0, width, height);
    const now = points.map((p) => {
      const x = wrap(p.x * width + p.vx * time, width);
      return [x, wrap(p.y * height + p.vy * time, height) + 18 * Math.sin(time * 0.5 + x / 180)];
    });
    ctx.strokeStyle = "#ffffff";
    ctx.lineWidth = 0.75;
    now.forEach(([x, y], i) => {
      for (let j = i + 1; j < now.length; j++) {
        const d = Math.hypot(x - now[j][0], y - now[j][1]);
        if (d >= reach) continue;
        ctx.globalAlpha = 1 - d / reach;
        ctx.beginPath();
        ctx.moveTo(x, y);
        ctx.lineTo(now[j][0], now[j][1]);
        ctx.stroke();
      }
    });
    ctx.globalAlpha = 1;
    now.forEach(([x, y], i) => {
      ctx.fillStyle = color(i);
      ctx.beginPath();
      ctx.arc(x, y, 2, 0, 2 * Math.PI);
      ctx.fill();
    });
  }

  function tick(stamp) {
    frame = requestAnimationFrame(tick);
    if (stamp - last < 1000 / 30 - 1) return; // at most 30 frames a second
    time += Math.min(stamp - last, 100) / 1000;
    last = stamp;
    draw();
  }

  function run() {
    cancelAnimationFrame(frame);
    if (!visible || document.hidden) return; // nothing is drawn unseen
    draw();
    if (!still.matches) frame = requestAnimationFrame(tick);
  }

  addEventListener("resize", resize);
  document.addEventListener("visibilitychange", run);
  still.addEventListener("change", run);
  // The margin makes "scrolled to just below the first screen" count as out of view.
  new IntersectionObserver((entries) => {
    visible = entries[entries.length - 1].isIntersecting;
    run();
  }, { rootMargin: "-1px 0px 0px 0px" }).observe(hero);
  // The box can change without a window resize, such as when the style arrives
  // late. This also reports the first size.
  new ResizeObserver(resize).observe(canvas);
})();
