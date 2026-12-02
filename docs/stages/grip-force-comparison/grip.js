(() => {
  "use strict";

  const element = id => document.getElementById(id);
  const mechanisms = element("mechanism");
  const dynamics = element("dynamics");
  const controllers = element("controller");
  const opening = element("opening");
  const canvas = element("scene");
  const scene = new window.GripScene(canvas, element("fallback"));
  const study = window.GRIP_COMPARISON;
  let fixture;

  const controllerNotes = {
    direct: "Direct control sent the request with passive spring and geometry compensation.",
    feedback: "Proportional feedback adjusted the drive using the difference between requested force and simulated pad force.",
    trained: "The simulator-trained correction used a fit from three other slide mechanisms.",
    preview: "Simulated preview chose a drive by testing possible moves 20 ms ahead in the nominal simulation.",
    both: "Correction with preview used the fitted controller as the starting point for the short simulation."
  };

  const selectedText = select => select.selectedOptions[0].textContent;
  const force = value => value.toFixed(4) + " N";

  function showOpening() {
    const fraction = Number(opening.value) / 100;
    const poses = fixture.jaws.map(jaw => fraction * jaw.range[0]);
    const isSlide = fixture.jaws[0].kind === "slide";
    const travel = isSlide ? Math.abs(poses[0]) * 1000 : Math.abs(poses[0]) * 180 / Math.PI;
    const unit = isSlide ? " mm" : "°";
    const label = travel.toFixed(1) + unit + " per jaw";
    element("position").value = label;
    opening.setAttribute("aria-valuetext", label);
    scene.frame(poses, 0);
  }

  function showCondition() {
    const fixtureKey = mechanisms.value + "--" + dynamics.value;
    const selected = study.fixtures[fixtureKey];
    if (fixture !== selected) {
      fixture = selected;
      scene.load(fixture);
      showOpening();
    }
    const score = study.conditions[fixtureKey][controllers.value];
    element("condition").textContent = [
      selectedText(mechanisms), selectedText(dynamics), selectedText(controllers)
    ].join(" · ");
    const contact = (fixture.settings.contactTime * 1000).toFixed(1);
    const actuator = (fixture.settings.actuatorTime * 1000).toFixed(1);
    element("response").textContent = `Contact time ${contact} ms · Actuator time ${actuator} ms`;
    element("controller-description").textContent = controllerNotes[controllers.value];
    element("tracking").textContent = force(score.tracking);
    element("human").textContent = force(score.human);
    element("forecast").textContent = force(study.forecast);
  }

  for (const control of [mechanisms, dynamics, controllers]) {
    control.addEventListener("change", showCondition);
  }
  opening.addEventListener("input", showOpening);
  if (!scene.ctx) {
    canvas.hidden = true;
    element("camera").hidden = true;
    element("camera-help").hidden = true;
    opening.closest(".joint").hidden = true;
  }
  showCondition();
})();
