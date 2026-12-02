(() => {
  "use strict";

  const add = (a, b) => a.map((n, i) => n + b[i]);
  const sub = (a, b) => a.map((n, i) => n - b[i]);
  const scale = (v, s) => v.map(n => n * s);
  const dot = (a, b) => a.reduce((sum, n, i) => sum + n * b[i], 0);
  const cross = (a, b) => [
    a[1] * b[2] - a[2] * b[1],
    a[2] * b[0] - a[0] * b[2],
    a[0] * b[1] - a[1] * b[0]
  ];
  const length = v => Math.hypot(...v);
  const unit = v => scale(v, 1 / (length(v) || 1));
  const clamp = (n, lo, hi) => Math.max(lo, Math.min(hi, n));

  function axisRotation(v, axis, angle) {
    const cosine = Math.cos(angle);
    const sine = Math.sin(angle);
    return add(add(scale(v, cosine), scale(cross(axis, v), sine)),
               scale(axis, dot(v, axis) * (1 - cosine)));
  }

  function facesForBox(geom) {
    const [a, b, c] = geom.size;
    const o = geom.origin;
    const vertices = [
      [-a, -b, -c], [a, -b, -c], [a, b, -c], [-a, b, -c],
      [-a, -b, c], [a, -b, c], [a, b, c], [-a, b, c]
    ].map(v => add(v, o));
    return [[3, 2, 1, 0], [4, 5, 6, 7], [0, 1, 5, 4],
            [2, 3, 7, 6], [0, 4, 7, 3], [1, 2, 6, 5]]
      .map(face => face.map(i => vertices[i]));
  }

  function facesForRoundPart(geom) {
    const radius = geom.size[0];
    const capsule = geom.kind === "capsule";
    const origin = capsule ? geom.fromto.slice(0, 3) : geom.origin;
    const direction = capsule ? sub(geom.fromto.slice(3), origin) : [0, 0, 1];
    const axis = unit(direction);
    const radial = unit(cross(axis, Math.abs(axis[2]) > 0.9 ? [0, 1, 0] : [0, 0, 1]));
    const otherRadial = cross(axis, radial);
    const rings = [];
    const around = 22;
    for (let band = 0; band <= 12; band++) {
      const angle = (band / 12 - 0.5) * Math.PI;
      const r = radius * Math.cos(angle);
      const h = radius * Math.sin(angle) + (capsule && band > 6 ? length(direction) : 0);
      const ring = new Array(around);
      for (let segment = 0; segment < around; segment++) {
        const theta = segment * Math.PI * 2 / around;
        const outward = add(scale(radial, Math.cos(theta) * r),
                            scale(otherRadial, Math.sin(theta) * r));
        ring[segment] = add(add(origin, scale(axis, h)), outward);
      }
      rings.push(ring);
      if (capsule && band === 6) rings.push(ring.map(v => add(v, direction)));
    }
    const faces = [];
    for (let i = 1; i < rings.length; i++) {
      const lower = rings[i - 1];
      const upper = rings[i];
      for (let j = 0; j < around; j++) {
        const k = (j + 1) % around;
        if (i === 1) faces.push([lower[j], upper[k], upper[j]]);
        else if (i === rings.length - 1) faces.push([lower[j], lower[k], upper[j]]);
        else faces.push([lower[j], lower[k], upper[k], upper[j]]);
      }
    }
    return faces;
  }

  const BLOCK_COLOR = [141, 162, 164];
  const PART_COLOR = [190, 136, 76];
  const PAD_COLOR = [219, 171, 102];
  const CONTACT_COLOR = [245, 195, 118];
  const LIGHT = unit([-0.3, -0.7, 1.1]);

  function drawable(geom) {
    const faces = geom.kind === "box" ? facesForBox(geom) : facesForRoundPart(geom);
    return { faces: faces.map(vertices => ({
      vertices,
      normal: unit(cross(sub(vertices[1], vertices[0]), sub(vertices[2], vertices[0])))
    })), geom };
  }

  function fitCanvas(canvas, ctx) {
    const width = canvas.clientWidth;
    const height = canvas.clientHeight;
    const ratio = Math.min(2, window.devicePixelRatio || 1);
    const pixelWidth = Math.max(1, Math.round(width * ratio));
    const pixelHeight = Math.max(1, Math.round(height * ratio));
    if (canvas.width !== pixelWidth || canvas.height !== pixelHeight) {
      canvas.width = pixelWidth;
      canvas.height = pixelHeight;
    }
    ctx.setTransform(pixelWidth / (width || 1), 0, 0, pixelHeight / (height || 1), 0, 0);
    return { width, height };
  }
  window.fitGripCanvas = fitCanvas;

  function bindCameraButton(id, activate) {
    const button = document.getElementById(id);
    let touchStart = null;
    let handledTouch = -Infinity;
    button.addEventListener("pointerdown", event => {
      if (event.pointerType === "touch" && event.isPrimary) {
        touchStart = { id: event.pointerId, x: event.clientX, y: event.clientY };
      }
    });
    button.addEventListener("pointercancel", () => { touchStart = null; });
    button.addEventListener("pointerup", event => {
      if (touchStart?.id !== event.pointerId) return;
      const movement = Math.hypot(event.clientX - touchStart.x, event.clientY - touchStart.y);
      touchStart = null;
      if (movement > 12) return;
      handledTouch = event.timeStamp;
      activate();
    });
    button.addEventListener("click", event => {
      // Browsers can suppress the compatibility click immediately after a model drag.
      // Keep native clicks for keyboard, mouse, assistive technology and older touch engines.
      const touchClick = event.pointerType === "touch" || event.sourceCapabilities?.firesTouchEvents ||
        (!event.pointerType && event.detail > 0);
      if (!touchClick || event.timeStamp - handledTouch > 450) activate();
    });
  }

  class GripScene {
    constructor(canvas, fallback) {
      this.canvas = canvas;
      this.ctx = canvas.getContext("2d");
      this.contacts = 0;
      this.pose = [0, 0];
      this.pointers = new Map();
      this.cameraMode = "rotate";
      this.reset();
      fallback.hidden = Boolean(this.ctx);
      if (this.ctx) this.bind();
    }
    reset() {
      this.yaw = -0.31;
      this.pitch = 0.33;
      this.distanceScale = 1;
      this.panX = 0;
      this.panY = 0;
      this.requestDraw();
    }
    load(fixture) {
      this.fixture = fixture;
      this.block = drawable(fixture.block);
      this.jaws = fixture.jaws.map(jaw => ({...jaw, parts: jaw.geoms.map(drawable)}));
      const bottom = Math.min(fixture.block.origin[2] - fixture.block.size[2],
                              ...this.jaws.map(jaw => jaw.origin[2] - 0.004));
      const top = fixture.block.origin[2] + fixture.block.size[2];
      this.gridZ = bottom - 0.008;
      this.center = [0, 0, (bottom + top) / 2];
      this.baseDistance = Math.max(0.195, (top - this.gridZ) * 1.66);
      this.requestDraw();
    }
    clear() {
      this.fixture = null;
      this.requestDraw();
    }
    frame(pose, contacts) {
      this.pose = pose;
      this.contacts = contacts;
      this.requestDraw();
    }
    mode(value) {
      this.cameraMode = value;
      for (const name of ["pan", "rotate"]) {
        document.getElementById(name).setAttribute("aria-pressed", name === value);
      }
    }
    zoom(factor) {
      this.distanceScale = clamp(this.distanceScale * factor, 0.67, 3.3);
      this.requestDraw();
    }
    move(mode, dx, dy) {
      if (mode === "pan") {
        this.panX = clamp(this.panX + dx, -this.canvas.clientWidth, this.canvas.clientWidth);
        this.panY = clamp(this.panY + dy, -this.canvas.clientHeight, this.canvas.clientHeight);
      } else {
        this.yaw = (this.yaw + dx * 0.011) % (2 * Math.PI);
        this.pitch = clamp(this.pitch - dy * 0.009, -1.14, 1.45);
      }
      this.requestDraw();
    }
    bind() {
      const canvas = this.canvas;
      bindCameraButton("rotate", () => this.mode("rotate"));
      bindCameraButton("pan", () => this.mode("pan"));
      bindCameraButton("reset", () => this.reset());
      bindCameraButton("zoom-in", () => this.zoom(0.82));
      bindCameraButton("zoom-out", () => this.zoom(1.22));
      canvas.addEventListener("wheel", event => {
        event.preventDefault();
        this.zoom(Math.exp(clamp(event.deltaY * 0.002, -0.35, 0.35)));
      }, { passive: false });
      canvas.addEventListener("keydown", event => {
        const arrows = { ArrowLeft: [-22, 0], ArrowRight: [22, 0], ArrowUp: [0, -22], ArrowDown: [0, 22] };
        if (event.key in arrows) this.move(event.shiftKey ? "pan" : this.cameraMode, ...arrows[event.key]);
        else if (event.key === "+" || event.key === "=") this.zoom(0.82);
        else if (event.key === "-" || event.key === "_") this.zoom(1.22);
        else if (event.key === "Home") this.reset();
        else return;
        event.preventDefault();
      });
      canvas.addEventListener("pointerdown", event => {
        if (event.button !== 0 && event.button !== 1) return;
        if (event.button === 1) event.preventDefault();
        canvas.setPointerCapture(event.pointerId);
        this.pointers.set(event.pointerId, [event.clientX, event.clientY]);
      });
      canvas.addEventListener("pointermove", event => {
        const previous = this.pointers.get(event.pointerId);
        if (!previous) return;
        const current = [event.clientX, event.clientY];
        this.pointers.set(event.pointerId, current);
        const [dx, dy] = sub(current, previous);
        if (this.pointers.size === 1) {
          this.move(event.shiftKey || event.buttons === 4 ? "pan" : this.cameraMode, dx, dy);
          return;
        }
        const second = [...this.pointers.entries()].find(([id]) => id !== event.pointerId)[1];
        const before = length(sub(previous, second));
        const after = length(sub(current, second));
        if (before > 5 && after > 5) this.zoom(before / after);
        this.move("pan", dx / 2, dy / 2);
      });
      for (const name of ["pointerup", "pointercancel", "lostpointercapture"]) {
        canvas.addEventListener(name, event => this.pointers.delete(event.pointerId));
      }
      new ResizeObserver(() => this.requestDraw()).observe(canvas);
    }
    requestDraw() {
      if (!this.ctx || this.drawQueued) return;
      this.drawQueued = true;
      requestAnimationFrame(() => {
        this.drawQueued = false;
        this.draw();
      });
    }
    draw() {
      const ctx = this.ctx;
      const { width, height } = fitCanvas(this.canvas, ctx);
      if (!width || !height) return;
      if (!this.fixture) {
        ctx.clearRect(0, 0, width, height);
        return;
      }
      const backdrop = ctx.createRadialGradient(width * 0.45, height * 0.34, 12,
                                                width * 0.5, height * 0.46, width * 0.68);
      backdrop.addColorStop(0, "#314548");
      backdrop.addColorStop(1, "#152225");
      ctx.fillStyle = backdrop;
      ctx.fillRect(0, 0, width, height);
      const y = this.yaw;
      const p = this.pitch;
      const forward = [Math.sin(y) * Math.cos(p), -Math.cos(y) * Math.cos(p), Math.sin(p)];
      const right = [Math.cos(y), Math.sin(y), 0];
      const up = cross(forward, right);
      const eye = add(this.center, scale(forward, this.baseDistance * this.distanceScale));
      const lens = Math.min(width, height) * 1.36;
      const cx = width / 2 + this.panX;
      const cy = height / 2 - 3 + this.panY;
      const project = point => {
        const rel = sub(point, eye);
        const depth = -dot(rel, forward);
        if (depth <= 0.013) return null;
        return [cx + lens * dot(rel, right) / depth, cy - lens * dot(rel, up) / depth, depth];
      };
      const line = (start, end) => {
        const a = project(start), b = project(end);
        if (!a || !b) return;
        ctx.moveTo(a[0], a[1]);
        ctx.lineTo(b[0], b[1]);
      };
      if (eye[2] > this.gridZ) {
        ctx.strokeStyle = "rgba(151,187,188,0.19)";
        ctx.lineWidth = 0.7;
        ctx.beginPath();
        for (let i = -5; i <= 5; i++) {
          const x = i * 0.02;
          line([x, -0.1, this.gridZ], [x, 0.1, this.gridZ]);
          line([-0.1, x, this.gridZ], [0.1, x, this.gridZ]);
        }
        ctx.stroke();
      }

      const shapes = [];
      const process = (part, color, transform, rotateNormal) => {
        for (const { vertices, normal } of part.faces) {
          const v = vertices.map(transform);
          const n = rotateNormal(normal);
          if (dot(n, sub(eye, v[0])) <= 0) continue;
          const projected = v.map(project);
          if (projected.some(point => !point)) continue;
          const depth = projected.reduce((sum, point) => sum + point[2], 0) / projected.length;
          const light = 0.57 + 0.30 * Math.max(0, dot(n, LIGHT)) + 0.15 * Math.max(0, dot(n, forward));
          const rgb = color.map(channel => Math.min(255, Math.round(channel * light)));
          shapes.push({ projected, depth, css: `rgb(${rgb.join(",")})` });
        }
      };
      const identity = v => v;
      process(this.block, BLOCK_COLOR, identity, identity);
      this.jaws.forEach((jaw, i) => {
        const q = this.pose[i];
        const rotate = jaw.kind === "hinge" ? point => axisRotation(point, jaw.axis, q) : identity;
        const origin = jaw.kind === "slide" ? add(jaw.origin, scale(jaw.axis, q)) : jaw.origin;
        for (const part of jaw.parts) {
          const pad = part.geom.kind === "sphere";
          const color = pad ? (this.contacts & (1 << i) ? CONTACT_COLOR : PAD_COLOR) : PART_COLOR;
          process(part, color, point => add(origin, rotate(point)), rotate);
        }
      });
      shapes.sort((a, b) => b.depth - a.depth);
      for (const { projected, css } of shapes) {
        ctx.beginPath();
        ctx.moveTo(projected[0][0], projected[0][1]);
        for (const facePoint of projected.slice(1)) ctx.lineTo(facePoint[0], facePoint[1]);
        ctx.closePath();
        ctx.fillStyle = css;
        ctx.strokeStyle = css;
        ctx.lineWidth = 0.55;
        ctx.fill();
        ctx.stroke();
      }

      const axes = [
        { vector: [1, 0, 0], color: "#e3aa87", name: "X" },
        { vector: [0, 1, 0], color: "#a9d7b1", name: "Y" },
        { vector: [0, 0, 1], color: "#a3d4e3", name: "Z" }
      ];
      const axisOrigin = [34, height - 32];
      ctx.font = "10px system-ui, sans-serif";
      ctx.lineWidth = 1.3;
      for (const { vector, color, name } of axes) {
        const a = axisOrigin[0] + 18 * dot(vector, right);
        const b = axisOrigin[1] - 18 * dot(vector, up);
        ctx.strokeStyle = color;
        ctx.fillStyle = color;
        ctx.beginPath();
        ctx.moveTo(...axisOrigin);
        ctx.lineTo(a, b);
        ctx.stroke();
        ctx.fillText(name, a + (a > axisOrigin[0] ? 3 : -8), b - 3);
      }
    }
  }

  window.GripScene = GripScene;
})();
