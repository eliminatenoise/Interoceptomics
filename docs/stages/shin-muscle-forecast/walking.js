(() => {
  "use strict";
  const element = id => document.getElementById(id);
  const data = JSON.parse(element("walking-results").textContent);
  const pace = element("pace");
  const metric = element("metric");
  const parameters = new URLSearchParams(location.hash.slice(1));
  const groupNames = {groups: "Pace groups", self: "Self-selected paces", cued: "Paces set by a beat"};
  let method = parameters.get("method");
  if (!data.methods[method] || !Object.hasOwn(data.methods, method)) method = "length_change_history";

  for (const [group, label] of Object.entries(groupNames)) {
    const choices = document.createElement("optgroup");
    choices.label = label;
    for (const [id, scope] of Object.entries(data.scopes)) {
      if (scope.group === group) choices.append(new Option(scope.label, id));
    }
    pace.append(choices);
  }
  pace.value = Object.hasOwn(data.scopes, parameters.get("pace")) ? parameters.get("pace") : "self_paced";
  metric.value = [...metric.options].some(option => option.value === parameters.get("metric")) ?
    parameters.get("metric") : "mean_absolute_error";

  const buttons = Object.entries(data.methods).map(([id, definition]) => {
    const item = document.createElement("li");
    const button = document.createElement("button");
    button.type = "button";
    button.dataset.method = id;
    const label = document.createElement("span");
    label.textContent = definition.label;
    const track = document.createElement("span");
    track.className = "track";
    track.setAttribute("aria-hidden", "true");
    track.append(document.createElement("span"));
    const value = document.createElement("span");
    value.className = "number";
    button.append(label, track, value);
    item.append(button);
    element("bars").append(item);
    button.addEventListener("click", () => {
      method = id;
      render();
    });
    return {id, button, track, value};
  });
  const rowLabel = button => button.firstElementChild.textContent;
  const format = value => value.toFixed(3);

  function render() {
    const scope = data.scopes[pace.value];
    const field = metric.value;
    const maximum = data.axes[field];
    const table = element("values");
    table.replaceChildren();
    for (const {id, button, track, value} of buttons) {
      const errors = scope.errors[id];
      value.textContent = format(errors[field]);
      track.style.setProperty("--share", `${errors[field] / maximum * 100}%`);
      button.setAttribute("aria-pressed", String(id === method));
      const row = table.insertRow();
      const name = document.createElement("th");
      name.scope = "row";
      name.textContent = rowLabel(button);
      row.append(name);
      row.insertCell().textContent = format(errors.mean_absolute_error);
      row.insertCell().textContent = format(errors.pooled_p95);
    }
    element("maximum").textContent = String(maximum);
    element("method-detail").textContent = data.methods[method].input;
    element("coverage").textContent = `${scope.issues.toLocaleString("en-US")} forecasts · ${scope.people} people · recorded length units`;
    const selection = new URLSearchParams({pace: pace.value, metric: field, method}).toString();
    document.body.dataset.shinForecast = selection;
    document.body.dataset.ready = "1";
    element("edition-link").hash = selection;
    const stage = new URL("../", location.href);
    stage.hash = `0.1/shinLength?${new URLSearchParams({"shin-forecast": selection})}`;
    element("stage-link").href = stage.href;
    if (location.hash.slice(1) !== selection) history.replaceState(null, "", "#" + selection);
  }

  for (const control of [pace, metric]) control.addEventListener("change", render);
  render();
})();
