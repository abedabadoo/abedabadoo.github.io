import { land } from "./globe-land.js";

const TAU = 2 * Math.PI;
const radians = (degrees) => degrees * Math.PI / 180;
const clamp = (value, minimum, maximum) => Math.max(minimum, Math.min(maximum, value));

const colors = {
  detection: [197, 237, 130],
  resilience: [140, 221, 209],
  release: [241, 201, 130],
};

function rgba(color, opacity) {
  return `rgba(${color.join(",")},${opacity})`;
}

function spherePoint(latitude, longitude) {
  const phi = radians(latitude);
  const lambda = radians(longitude);
  return [Math.cos(phi) * Math.cos(lambda), Math.sin(phi), Math.cos(phi) * Math.sin(lambda)];
}

const cities = {
  cincinnati: { label: "Cincinnati", point: spherePoint(39.10, -84.51) },
  sanFrancisco: { point: spherePoint(37.77, -122.42) },
  seattle: { point: spherePoint(47.61, -122.33) },
  newYork: { point: spherePoint(40.71, -74.01) },
  london: { label: "London", point: spherePoint(51.51, -0.13) },
  frankfurt: { point: spherePoint(50.11, 8.68) },
  saoPaulo: { label: "São Paulo", point: spherePoint(-23.55, -46.63) },
  johannesburg: { point: spherePoint(-26.20, 28.05) },
  mumbai: { point: spherePoint(19.08, 72.88) },
  singapore: { label: "Singapore", point: spherePoint(1.35, 103.82) },
  tokyo: { label: "Tokyo", point: spherePoint(35.68, 139.65) },
  sydney: { label: "Sydney", point: spherePoint(-33.87, 151.21) },
};

const connections = [
  ["cincinnati", "london", "detection"],
  ["cincinnati", "saoPaulo", "detection"],
  ["sanFrancisco", "cincinnati", "detection"],
  ["london", "johannesburg", "detection"],
  ["singapore", "tokyo", "detection"],
  ["newYork", "frankfurt", "resilience"],
  ["london", "frankfurt", "resilience"],
  ["frankfurt", "singapore", "resilience"],
  ["singapore", "sydney", "resilience"],
  ["seattle", "sanFrancisco", "resilience"],
  ["seattle", "tokyo", "release"],
  ["saoPaulo", "johannesburg", "release"],
  ["newYork", "london", "release"],
  ["mumbai", "singapore", "release"],
  ["tokyo", "sydney", "release"],
];

function makeRoute([source, destination, mode], index) {
  const start = cities[source].point;
  const end = cities[destination].point;
  const angle = Math.acos(clamp(start.reduce((dot, value, i) => dot + value * end[i], 0), -1, 1));
  const steps = Math.max(16, Math.ceil(angle / radians(2.5)));
  const lift = 0.045 + Math.min(0.17, angle * 0.09);
  const points = Array.from({ length: steps + 1 }, (_, i) => {
    const progress = i / steps;
    const a = Math.sin((1 - progress) * angle) / Math.sin(angle);
    const b = Math.sin(progress * angle) / Math.sin(angle);
    const altitude = 1 + Math.sin(progress * Math.PI) * lift;
    return start.map((value, component) => altitude * (a * value + b * end[component]));
  });
  return { source, destination, mode, points, phase: (index * 0.317) % 1 };
}

const routes = connections.map(makeRoute);

const grid = [];
for (let latitude = -60; latitude <= 60; latitude += 20) {
  grid.push(Array.from({ length: 121 }, (_, i) => spherePoint(latitude, i * 3 - 180)));
}
for (let longitude = -180; longitude < 180; longitude += 30) {
  grid.push(Array.from({ length: 61 }, (_, i) => spherePoint(i * 3 - 90, longitude)));
}

const landPoints = new Float32Array(land.length / 2 * 3);
for (let i = 0; i < land.length; i += 2) {
  landPoints.set(spherePoint(land[i] / 10, land[i + 1] / 10), i / 2 * 3);
}

function viewOf(yaw, pitch) {
  return { cy: Math.cos(yaw), sy: Math.sin(yaw), cp: Math.cos(pitch), sp: Math.sin(pitch) };
}

function project(vector, view, frame) {
  const [x, y, z] = vector;
  const east = z * view.cy - x * view.sy;
  const forward = x * view.cy + z * view.sy;
  const up = y * view.cp - forward * view.sp;
  const depth = y * view.sp + forward * view.cp;
  return {
    x: frame.x + east * frame.radius,
    y: frame.y - up * frame.radius,
    depth,
    visible: depth > 0 || east * east + up * up > 1.005,
  };
}

function strokePath(ctx, points, start = 0, end = points.length) {
  ctx.beginPath();
  let moving = false;
  for (let i = start; i < end; i++) {
    const point = points[i];
    if (!point.visible) {
      moving = false;
      continue;
    }
    if (moving) ctx.lineTo(point.x, point.y);
    else ctx.moveTo(point.x, point.y);
    moving = true;
  }
  ctx.stroke();
}

function drawRings(ctx, frame) {
  const { x, y, radius } = frame;
  ctx.save();
  ctx.lineWidth = 0.7;
  ctx.strokeStyle = "rgba(127,171,137,0.19)";
  ctx.beginPath();
  ctx.arc(x, y, radius * 1.10, 0, TAU);
  ctx.stroke();

  ctx.setLineDash([1.5, 5]);
  ctx.strokeStyle = "rgba(167,211,174,0.26)";
  ctx.beginPath();
  ctx.arc(x, y, radius * 1.15, 0, TAU);
  ctx.stroke();
  ctx.setLineDash([]);

  ctx.beginPath();
  for (let angle = 0; angle < 360; angle += 30) {
    const phi = radians(angle);
    ctx.moveTo(x + Math.cos(phi) * radius * 1.10, y + Math.sin(phi) * radius * 1.10);
    ctx.lineTo(x + Math.cos(phi) * radius * 1.125, y + Math.sin(phi) * radius * 1.125);
  }
  ctx.stroke();
  ctx.restore();
}

function drawSphere(ctx, frame, view) {
  const { x, y, radius, atmosphere, surface } = frame;
  ctx.fillStyle = atmosphere;
  ctx.beginPath();
  ctx.arc(x, y, radius * 1.12, 0, TAU);
  ctx.fill();

  ctx.fillStyle = surface;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, TAU);
  ctx.fill();

  ctx.save();
  ctx.clip();
  ctx.strokeStyle = "rgba(132,184,145,0.20)";
  ctx.lineWidth = 0.65;
  for (const path of grid) strokePath(ctx, path.map((point) => project(point, view, frame)));

  const dots = [new Path2D(), new Path2D(), new Path2D()];
  const dotScale = clamp(radius / 170, 0.65, 1.4);
  for (let index = 0; index < landPoints.length; index += 3) {
    const vx = landPoints[index];
    const vy = landPoints[index + 1];
    const vz = landPoints[index + 2];
    const forward = vx * view.cy + vz * view.sy;
    const depth = vy * view.sp + forward * view.cp;
    if (depth <= 0.045) continue;
    const px = x + (vz * view.cy - vx * view.sy) * radius;
    const py = y - (vy * view.cp - forward * view.sp) * radius;
    const size = (0.68 + depth * 0.58) * dotScale;
    const dot = dots[depth > 0.67 ? 2 : depth > 0.32 ? 1 : 0];
    dot.moveTo(px + size, py);
    dot.arc(px, py, size, 0, TAU);
  }
  const shades = ["#547958", "#799c70", "#a5c286"];
  dots.forEach((path, index) => {
    ctx.fillStyle = shades[index];
    ctx.fill(path);
  });
  ctx.restore();

  ctx.strokeStyle = "rgba(157,209,161,0.66)";
  ctx.lineWidth = 1.1;
  ctx.beginPath();
  ctx.arc(x, y, radius, 0, TAU);
  ctx.stroke();
}

function drawRoutes(ctx, frame, view, mode, time) {
  const color = colors[mode];
  const activeCities = new Set();
  ctx.lineCap = "round";
  ctx.lineJoin = "round";

  for (const route of routes) {
    const points = route.points.map((point) => project(point, view, frame));
    const active = route.mode === mode;
    ctx.strokeStyle = active ? rgba(color, 0.56) : "rgba(137,171,145,0.14)";
    ctx.lineWidth = active ? 1.3 : 0.8;
    strokePath(ctx, points);
    if (!active) continue;

    activeCities.add(route.source);
    activeCities.add(route.destination);
    const progress = (time * 0.18 + route.phase) % 1;
    const head = Math.floor(progress * (points.length - 1));
    const tail = Math.max(0, head - Math.max(3, Math.round(points.length * 0.17)));
    ctx.strokeStyle = rgba(color, 0.18);
    ctx.lineWidth = 5;
    strokePath(ctx, points, tail, head + 1);
    ctx.strokeStyle = rgba(color, 0.95);
    ctx.lineWidth = 2;
    strokePath(ctx, points, tail, head + 1);

    const point = points[head];
    if (point.visible) {
      ctx.save();
      ctx.shadowColor = rgba(color, 0.9);
      ctx.shadowBlur = 11;
      ctx.fillStyle = "#efffd9";
      ctx.beginPath();
      ctx.arc(point.x, point.y, 2.1, 0, TAU);
      ctx.fill();
      ctx.restore();
    }
  }

  const labels = [];
  for (const [key, city] of Object.entries(cities)) {
    const point = project(city.point, view, frame);
    if (point.depth < 0.12) continue;
    const active = activeCities.has(key);
    const nodeColor = active ? color : [124, 165, 139];
    ctx.beginPath();
    ctx.arc(point.x, point.y, active ? 6.5 : 3.5, 0, TAU);
    ctx.fillStyle = rgba(nodeColor, active ? 0.15 : 0.12);
    ctx.fill();
    ctx.strokeStyle = rgba(nodeColor, active ? 0.86 : 0.55);
    ctx.lineWidth = active ? 1.1 : 0.8;
    ctx.stroke();
    ctx.beginPath();
    ctx.arc(point.x, point.y, active ? 2.35 : 1.35, 0, TAU);
    ctx.fillStyle = active ? "#ecffd4" : rgba(nodeColor, 0.95);
    ctx.fill();

    if (active && city.label && point.depth > 0.38 && frame.width > 290) {
      labels.push({ name: city.label.toUpperCase(), point });
    }
  }

  const occupied = [];
  ctx.font = `${frame.width < 370 ? 9 : 10}px "IBM Plex Mono", monospace`;
  ctx.textBaseline = "middle";
  for (const label of labels) {
    const textWidth = ctx.measureText(label.name).width;
    const startX = clamp(label.point.x + 11, 5, frame.width - textWidth - 5);
    const y = label.point.y - 9;
    const box = { left: startX - 3, right: startX + textWidth + 3, top: y - 8, bottom: y + 8 };
    if (occupied.some((other) => box.left < other.right && box.right > other.left && box.top < other.bottom && box.bottom > other.top)) continue;
    occupied.push(box);
    ctx.lineWidth = 3;
    ctx.strokeStyle = "rgba(13,24,17,0.92)";
    ctx.strokeText(label.name, startX, y);
    ctx.fillStyle = rgba(color, 0.93);
    ctx.fillText(label.name, startX, y);
  }
}

function canvasFrame(ctx, width, height) {
  const radius = Math.min(width * 0.398, height * 0.435);
  const x = width / 2;
  const y = height / 2;
  const atmosphere = ctx.createRadialGradient(x, y, radius * 0.89, x, y, radius * 1.12);
  atmosphere.addColorStop(0, "rgba(111,189,139,0.05)");
  atmosphere.addColorStop(0.5, "rgba(111,189,139,0.18)");
  atmosphere.addColorStop(1, "rgba(111,189,139,0)");
  const surface = ctx.createRadialGradient(x - radius * 0.35, y - radius * 0.38, radius * 0.08, x, y, radius * 1.02);
  surface.addColorStop(0, "#263f2d");
  surface.addColorStop(0.65, "#182d22");
  surface.addColorStop(1, "#0e1e17");
  return { width, height, x, y, radius, atmosphere, surface };
}

export function mountNetworkAtlas(root) {
  const stage = root.querySelector("[data-atlas-stage]");
  const canvas = root.querySelector("[data-atlas-canvas]");
  const poster = root.querySelector(".atlas-poster");
  const motionButton = root.querySelector("[data-atlas-motion]");
  const motionLabel = root.querySelector("[data-atlas-motion-label]");
  const motionIcon = root.querySelector("[data-atlas-motion-icon]");
  const description = root.querySelector("[data-atlas-description]");
  const projectLink = root.querySelector("[data-atlas-project]");
  const projectName = root.querySelector("[data-atlas-project-name]");
  const options = root.querySelector("[data-atlas-options]");
  const modeButtons = [...options.querySelectorAll("[data-atlas-mode]")];
  const ctx = canvas.getContext("2d");
  if (!ctx) return;

  const motionPreference = window.matchMedia("(prefers-reduced-motion: reduce)");
  let playing = !motionPreference.matches;
  let inView = true;
  let mode = "detection";
  let yaw = radians(-35);
  let pitch = radians(22);
  let elapsed = 0;
  let frame;
  let animationId = 0;
  let lastFrame = 0;
  let lastPaint = 0;
  let drag = null;

  function render() {
    if (!frame) return;
    ctx.clearRect(0, 0, frame.width, frame.height);
    const view = viewOf(yaw, pitch);
    drawRings(ctx, frame);
    drawSphere(ctx, frame, view);
    drawRoutes(ctx, frame, view, mode, elapsed);
  }

  function resize() {
    const { width, height } = stage.getBoundingClientRect();
    if (width < 10 || height < 10) return;
    const scale = Math.min(window.devicePixelRatio || 1, 2);
    const bufferWidth = Math.round(width * scale);
    const bufferHeight = Math.round(height * scale);
    if (frame && frame.width === width && frame.height === height && canvas.width === bufferWidth && canvas.height === bufferHeight) return;
    canvas.width = bufferWidth;
    canvas.height = bufferHeight;
    ctx.setTransform(bufferWidth / width, 0, 0, bufferHeight / height, 0, 0);
    frame = canvasFrame(ctx, width, height);
    render();
  }

  function animationAllowed() {
    return playing && inView && !document.hidden && !drag;
  }

  function animate(now) {
    animationId = 0;
    if (!animationAllowed()) return;
    const delta = lastFrame ? Math.min((now - lastFrame) / 1000, 0.08) : 0;
    lastFrame = now;
    elapsed += delta;
    yaw = (yaw + delta * 0.11) % TAU;
    if (now - lastPaint >= 32) {
      render();
      lastPaint = now;
    }
    animationId = requestAnimationFrame(animate);
  }

  function syncAnimation() {
    if (animationAllowed()) {
      if (!animationId) animationId = requestAnimationFrame(animate);
    } else {
      if (animationId) cancelAnimationFrame(animationId);
      animationId = 0;
      lastFrame = 0;
    }
  }

  function updateMotionButton() {
    motionLabel.textContent = playing ? "Pause" : "Play";
    motionIcon.textContent = playing ? "Ⅱ" : "▶";
    motionButton.setAttribute("aria-label", playing ? "Pause globe rotation" : "Start globe rotation");
  }

  function setPlaying(value) {
    playing = value;
    updateMotionButton();
    syncAnimation();
  }

  motionButton.addEventListener("click", () => setPlaying(!playing));
  const onMotionChange = (event) => {
    if (event.matches) setPlaying(false);
  };
  if (motionPreference.addEventListener) motionPreference.addEventListener("change", onMotionChange);
  else motionPreference.addListener(onMotionChange);

  modeButtons.forEach((button) => {
    button.addEventListener("click", () => {
      if (!colors[button.dataset.atlasMode]) return;
      mode = button.dataset.atlasMode;
      root.dataset.mode = mode;
      modeButtons.forEach((item) => item.setAttribute("aria-pressed", String(item === button)));
      description.textContent = button.dataset.description;
      projectName.textContent = button.dataset.projectName;
      projectLink.href = button.dataset.projectUrl;
      render();
    });
  });

  canvas.addEventListener("pointerdown", (event) => {
    if (drag || !event.isPrimary || event.button !== 0) return;
    drag = { id: event.pointerId, x: event.clientX, y: event.clientY };
    canvas.setPointerCapture(event.pointerId);
    syncAnimation();
  });
  canvas.addEventListener("pointermove", (event) => {
    if (!drag || event.pointerId !== drag.id) return;
    yaw = (yaw - (event.clientX - drag.x) * 0.008) % TAU;
    pitch = clamp(pitch + (event.clientY - drag.y) * 0.005, radians(-55), radians(65));
    drag.x = event.clientX;
    drag.y = event.clientY;
    render();
  });
  function finishDrag(event) {
    if (!drag || event.pointerId !== drag.id) return;
    drag = null;
    syncAnimation();
  }
  canvas.addEventListener("pointerup", finishDrag);
  canvas.addEventListener("pointercancel", finishDrag);
  canvas.addEventListener("lostpointercapture", finishDrag);
  canvas.addEventListener("keydown", (event) => {
    const step = radians(12);
    if (event.key === "ArrowLeft") yaw -= step;
    else if (event.key === "ArrowRight") yaw += step;
    else if (event.key === "ArrowUp") pitch = clamp(pitch + step, radians(-55), radians(65));
    else if (event.key === "ArrowDown") pitch = clamp(pitch - step, radians(-55), radians(65));
    else return;
    event.preventDefault();
    render();
  });

  canvas.hidden = false;
  resize();
  if (!frame) {
    canvas.hidden = true;
    return;
  }
  poster.hidden = true;
  motionButton.hidden = false;
  options.hidden = false;
  root.querySelector("[data-atlas-gesture]").hidden = false;
  root.dataset.mode = mode;
  updateMotionButton();
  if (typeof ResizeObserver !== "undefined") new ResizeObserver(resize).observe(stage);
  window.addEventListener("resize", resize);
  if (typeof IntersectionObserver !== "undefined") {
    new IntersectionObserver(([entry]) => {
      inView = entry.isIntersecting;
      syncAnimation();
    }).observe(stage);
  }
  document.addEventListener("visibilitychange", syncAnimation);
  syncAnimation();
}
