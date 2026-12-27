import * as T from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { STLLoader } from "three/addons/loaders/STLLoader.js";

const V = T.Vector3,
  tau = 2 * Math.PI;
const clamp = (x) => Math.min(1, Math.max(0, x));
const colors = {
  Pin: 0xffae38,
  Screw: 0xe9efff,
  Cone: 0x50e4c6,
  Rotor: 0x749dff,
  Frame: 0x7787a7,
  Motor: 0x485777,
  Belt: 0xe4fd68,
};
const cache = new Map();
async function geometry(url) {
  if (!url) throw Error("Missing component");
  if (!cache.has(url)) {
    if (cache.size >= 30) cache.delete(cache.keys().next().value);
    cache.set(
      url,
      new STLLoader()
        .loadAsync(url)
        .then((g) => {
          g.computeVertexNormals();
          g.computeBoundingBox();
          return g;
        })
        .catch((e) => {
          cache.delete(url);
          throw e;
        }),
    );
  }
  return cache.get(url);
}

// External tangents around the three effective pulley radii, at the -37 mm slot setting.
function belt() {
  const wheels = [
    [5.08, 0, 2.8],
    [0, 0, 2.8],
    [2.54, -37, 5.8],
  ];
  const angles = wheels.map(([x, y, r], i) => {
    const [u, v, s] = wheels[(i + 1) % 3];
    return (
      Math.atan2(v - y, u - x) - Math.acos((r - s) / Math.hypot(u - x, v - y))
    );
  });
  const curve = new T.CurvePath();
  let prev, first;
  wheels.forEach(([x, y, r], i) => {
    const start = angles[(i + 2) % 3],
      span = (angles[i] - start + tau) % tau;
    for (let n = 0; n <= 48; n++) {
      const a = start + (n * span) / 48;
      const point = new V(x + r * Math.cos(a), y + r * Math.sin(a), 16);
      if (prev) curve.add(new T.LineCurve3(prev, point));
      else first = point;
      prev = point;
    }
  });
  curve.add(new T.LineCurve3(prev, first));
  return new T.TubeGeometry(curve, 256, 0.5, 10, true);
}

export function viewer(root, mode, lookup, part) {
  const bank = mode === "bank",
    direct = mode === "direct",
    motion = bank || direct;
  root.innerHTML = `
    <div class="stage">
      <div class="tools"><button id="reset">Reset view</button><button id="full" aria-label="Fullscreen">⛶</button></div>
      <span id="hint">Loading geometry…</span><div id="key"></div>
      <div class="playbar" ${motion ? "" : "hidden"}>
        <button id="play">▶︎ Play</button><button id="reverse" aria-label="Reverse playback">⇄</button>
        <input aria-label="Motion" type="range" min="0" max="10" step=".001" id="time" value="3.7">
        <output></output>
      </div>
    </div>
    <div class="settings" ${motion ? "" : "hidden"}>
      ${bank ? '<select id="channel" aria-label="Clutches"><option value="1">Left clutch</option><option value="2">Right clutch</option><option value="3">Both clutches</option><option value="0">Neither clutch</option></select>' : ""}
      <label><input type="checkbox" id="frame"> Frame</label>
      <label><input type="checkbox" id="explode"> Explode</label>
      <select id="focus" aria-label="Isolate"><option value="">All parts</option></select>
    </div>`;
  const $ = (s) => root.querySelector(s),
    stage = $(".stage"),
    hint = $("#hint");
  let renderer;
  try {
    renderer = new T.WebGLRenderer({ antialias: true, alpha: true });
  } catch {
    hint.textContent = "Enable WebGL to rotate this model.";
    return () => {};
  }
  const camera = new T.PerspectiveCamera(29, 1, 0.05, 5000),
    scene = new T.Scene();
  camera.up.set(0, 0, 1);
  stage.append(renderer.domElement);
  renderer.setPixelRatio(Math.min(2, devicePixelRatio));
  const controls = new OrbitControls(camera, renderer.domElement);
  const render = () => renderer.render(scene, camera);
  controls.addEventListener("change", render);
  scene.add(new T.HemisphereLight(0xffffff, 0x8298cb, 1.35));
  for (const [x, y, z, p] of [
    [-5, -7, 8, 2.1],
    [4, 2, 4, 2],
    [6, -4, 0, 0.7],
  ]) {
    const l = new T.DirectionalLight(0xfffaff, p);
    l.position.set(x, y, z);
    scene.add(l);
  }
  let dead = false,
    playing = false,
    dir = 1,
    raf,
    last,
    parts = [],
    owned = [],
    center = new V(),
    extent = 80;
  const time = $("#time"),
    play = $("#play"),
    frame = $("#frame"),
    explode = $("#explode"),
    focus = $("#focus");
  function add(g, type, x, y, z, offset = [0, 0, 0], travel = false) {
    const mesh = new T.Mesh(
      g,
      new T.MeshStandardMaterial({
        color: colors[type],
        roughness: 0.48,
        metalness: 0.18,
        side: T.DoubleSide,
      }),
    );
    const base = new V(x, y, z);
    mesh.position.copy(base);
    mesh.name = type;
    scene.add(mesh);
    parts.push({ mesh, base, offset: new V(...offset), travel });
    return mesh;
  }
  const pairs = [],
    pins = [];
  let wheel, cup, shaft;
  function pose() {
    const t = +time.value,
      split = explode.checked;
    const mask = bank ? Number($("#channel").value) : 1;
    const lift = bank ? 8 * clamp((t - 1) / 4) : 3 * (1 - Math.abs(t / 5 - 1));
    const turn = (-tau * lift) / 3;
    for (const { mesh, base, offset, travel } of parts) {
      mesh.position.copy(base);
      if (split) mesh.position.add(offset);
      if (travel) mesh.position.y += 5.08 * clamp((t - 6) / 2);
      mesh.visible =
        (!focus.value || mesh.name === focus.value) &&
        (frame.checked ||
          focus.value ||
          !["Frame", "Motor"].includes(mesh.name));
    }
    if (bank) {
      pairs.forEach(([r, c], i) => {
        r.rotation.z = c.rotation.z = turn;
        if (mask & (1 << i)) c.position.z += 2.4 * (clamp(t) - clamp(t - 5));
      });
      wheel.rotation.z = shaft.rotation.z = (turn * 2.8) / 5.8;
      pins.forEach(([s, p], i) => {
        const h = i < 2 && mask & (1 << i) ? lift : 0;
        s.rotation.z = (-tau * h) / 3;
        p.position.z += h;
      });
    } else if (direct) {
      cup.rotation.z = pins[0][0].rotation.z = turn;
      pins[0][1].position.z += lift;
    }
    if (motion) {
      $("output").textContent = (mask ? lift : 0).toFixed(1) + " mm";
      hint.textContent = split
        ? "Exploded view"
        : focus.value
          ? focus.value
          : direct
            ? "Single drive"
            : t < 1
              ? mask
                ? "Engage"
                : "Parked"
              : t < 5
                ? "Drive"
                : t < 6
                  ? "Retract"
                  : t < 8
                    ? "Index by hand"
                    : "Row 2";
    }
    render();
  }
  function fit() {
    const box = new T.Box3();
    parts
      .filter((o) => o.mesh.visible)
      .forEach(({ mesh }) => box.expandByObject(mesh));
    if (box.isEmpty()) return;
    center = box.getCenter(new V());
    const size = box.getSize(new V());
    extent = Math.max(
      size.z * 1.12,
      (size.x + size.y * 0.6) / camera.aspect,
      size.length() * 0.78,
    );
    const direction = motion ? new V(0.83, -1, 0.42) : new V(0.75, -1, 0.76);
    camera.position
      .copy(center)
      .addScaledVector(direction.normalize(), extent * (motion ? 2.6 : 2.36));
    controls.target.copy(center);
    controls.update();
    render();
  }
  const observer = new ResizeObserver(() => {
    camera.aspect = stage.clientWidth / stage.clientHeight;
    camera.updateProjectionMatrix();
    renderer.setSize(stage.clientWidth, stage.clientHeight, false);
    fit();
  });
  observer.observe(stage);
  function stop() {
    playing = false;
    cancelAnimationFrame(raf);
    play.textContent = "▶︎ Play";
  }
  function tick(now) {
    if (!playing) return;
    time.value = +time.value + dir * Math.min(0.12, (now - last) / 1000);
    last = now;
    pose();
    if (+time.value === (dir === 1 ? 10 : 0)) stop();
    else raf = requestAnimationFrame(tick);
  }
  let firstPlay = true;
  function start() {
    if (explode.checked) {
      explode.checked = false;
      pose();
      fit();
    }
    if (firstPlay || +time.value === (dir === 1 ? 10 : 0)) time.value = dir === 1 ? 0 : 10;
    firstPlay = false;
    playing = true;
    play.textContent = "Ⅱ Pause";
    last = performance.now();
    raf = requestAnimationFrame(tick);
  }
  $("#full").onclick = () =>
    document.fullscreenElement
      ? document.exitFullscreen()
      : stage.requestFullscreen?.();
  $("#reset").onclick = fit;
  async function load() {
    const names = bank
      ? [
          "pin",
          "screw",
          "male",
          "rotor",
          "motorpulley",
          "bank",
          "cap",
          "motorplate",
          "guide",
          "upper",
          "lower0",
          "lower1",
          "lower2",
        ]
      : direct
        ? ["pin", "screw", "cup", "half"]
        : ["part"];
    const meshes = await Promise.all(
      names.map((n) => geometry(motion ? lookup(n) : part)),
    );
    if (dead) return;
    const g = Object.fromEntries(names.map((n, i) => [n, meshes[i]]));
    if (bank) {
      for (const y of [0, 5.08])
        for (const x of [0, 5.08]) {
          const dx = x ? 8 : -8,
            dy = y ? 8 : -8;
          pins.push([
            add(g.screw, "Screw", x, y, 29, [dx, dy, 8]),
            add(g.pin, "Pin", x, y, 40.2, [dx, dy, 38]),
          ]);
          if (!y)
            pairs.push([
              add(g.rotor, "Rotor", x, y, 12, [dx, dy, -18], true),
              add(g.male, "Cone", x, y, 8.6, [dx, dy, -4], true),
            ]);
        }
      wheel = add(g.motorpulley, "Rotor", 2.54, -37, 10, [0, 0, -18], true);
      // A contrasting witness mark makes rotation visible on circular parts.
      const stripe = new T.BoxGeometry(1.7, 0.32, 0.035);
      const paint = new T.MeshBasicMaterial({ color: 0x10121a });
      for (const pulley of [wheel, ...pairs.map((pair) => pair[0])]) {
        const mark = new T.Mesh(stripe, paint);
        mark.position.set(pulley === wheel ? 4.25 : 1.75, 0, 8.018);
        if (pulley !== wheel) mark.scale.x = 0.6;
        pulley.add(mark);
      }
      owned = [
        stripe,
        paint,
        belt(),
        new T.BoxGeometry(42.3, 42.3, 40),
        new T.CylinderGeometry(2.5, 2.5, 11, 32),
      ];
      add(owned[2], "Belt", 0, 0, 0, [0, 0, -24], true);
      add(owned[3], "Motor", 2.54, -37, -13, [0, 0, -54], true);
      shaft = add(owned[4], "Motor", 2.54, -37, 12.5, [0, 0, -54], true);
      shaft.rotation.x = Math.PI / 2;
      add(g.bank, "Frame", 0, 0, 0, [0, 0, -36], true);
      add(g.motorplate, "Frame", 0, 0, 9, [0, 0, -34], true);
      add(g.cap, "Frame", 0, 0, 18.2, [22, 0, -8], true);
      for (let i = 0; i < 3; i++)
        add(g["lower" + i], "Frame", 0, 0, 31.35, [0, (i - 1) * 23, 0]);
      add(g.upper, "Frame", 0, 0, 35.05, [30, 0, 14]);
      for (const z of [50, 66]) add(g.guide, "Frame", 0, 0, z, [-32, 0, 20]);
    } else if (direct) {
      pins.push([
        add(g.screw, "Screw", 0, 0, 26.2),
        add(g.pin, "Pin", 0, 0, 31.6, [0, 0, 18]),
      ]);
      cup = add(g.cup, "Rotor", 0, 0, 28.8, [0, 0, -10]);
      cup.rotation.order = "ZXY";
      cup.rotation.x = Math.PI;
      for (const i of [0, 1]) {
        const half = add(g.half, "Frame", 0, 0, 0, [0, i ? -18 : 18, 0]);
        half.rotation.order = "ZXY";
        half.rotation.set(-Math.PI / 2, 0, i * Math.PI);
      }
    } else {
      add(g.part, "Rotor", 0, 0, 0);
      hint.textContent =
        g.part.boundingBox
          .getSize(new V())
          .toArray()
          .map((n) => n.toFixed(2))
          .join(" × ") + " mm";
    }
    if (motion) {
      for (const name of new Set(parts.map((o) => o.mesh.name))) {
        focus.add(new Option(name, name));
        if (!["Motor", "Frame"].includes(name))
          $("#key").innerHTML +=
            '<button data-type="' +
            name +
            '"><i style="background:#' +
            colors[name].toString(16) +
            '"></i>' +
            name +
            "</button>";
      }
      for (const el of [frame, explode, focus])
        el.onchange = () => {
          stop();
          pose();
          fit();
        };
      $("#key").onclick = (e) => {
        const type = e.target.closest("button")?.dataset.type;
        if (type) {
          focus.value = focus.value === type ? "" : type;
          focus.onchange();
        }
      };
      if (bank) $("#channel").onchange = pose;
      play.onclick = () => (playing ? stop() : start());
      $("#reverse").onclick = () => {
        dir *= -1;
        if (!playing) start();
      };
      time.oninput = () => {
        firstPlay = false;
        stop();
        pose();
      };
    }
    pose();
    fit();
  }
  load().catch((e) => {
    hint.textContent = "Could not load geometry";
    console.error(e);
  });
  return () => {
    dead = true;
    stop();
    observer.disconnect();
    controls.dispose();
    parts.forEach(({ mesh }) => {
      mesh.geometry.dispose();
      mesh.material.dispose();
    });
    owned.forEach((item) => item.dispose());
    renderer.dispose();
    renderer.forceContextLoss();
  };
}
