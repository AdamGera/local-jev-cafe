import { showDeveloperPanel } from "./dev.js?v=4";
import { copy } from "./i18n.js?v=6";
import { createVoiceInput } from "./voice.js?v=3";

const $ = (id) => document.getElementById(id);
const stage = $("stage");
const progress = $("progress");
const orderPanel = $("order");
const languageButton = $("language-button");
const filmOpen = $("film-open");
const filmDialog = $("film-dialog");
const film = $("cafe-film");
const voice = $("voice");
const voiceButton = $("voice-button");
const voiceHint = $("voice-hint");
const voiceIcon = $("voice-icon");
const voiceState = $("voice-state");
const waveform = $("waveform");
const photo = $("cup-photo");
const cupJump = $("cup-jump");
const reducedMotion = matchMedia("(prefers-reduced-motion: reduce)");
const notice = $("notice");
const savedLanguage = () => {
  try { return localStorage.getItem("jev-language"); } catch { return null; }
};

let menu;
let state;
let language;
let displayLanguage = "en";
let choosingLanguage = true;
let socket;
let connected = false;
let reconnectTimer;
let connectionNotice = null;
let micNotice = null;
let awaitingState = false;
let activeFlight;
let undoDeadline = 0;
let undoTick;
let stageAudio;

const text = () => copy[displayLanguage];
const productArt = (file) => "/static/illustrations/" + file + ".png";

function prepareStageChime() {
  if (!window.AudioContext) return;
  try {
    // Unlock playback on the click or keypress, before the server and animation finish.
    stageAudio ??= new AudioContext();
    if (stageAudio.state !== "running") stageAudio.resume().catch(() => {});
  } catch {
    // Audio feedback is optional. Keep ordering available if audio setup fails.
  }
}

function playStageChime() {
  if (stageAudio?.state !== "running" || document.hidden || document.querySelector("dialog[open]")) return;

  const start = stageAudio.currentTime;
  const notes = [
    { frequency: 523.25, delay: 0, volume: .04, duration: .15 },
    { frequency: 659.25, delay: .055, volume: .027, duration: .18 },
  ];
  for (const { frequency, delay, volume, duration } of notes) {
    const note = stageAudio.createOscillator();
    const envelope = stageAudio.createGain();
    const when = start + delay;
    note.frequency.value = frequency;
    envelope.gain.setValueAtTime(.0001, when);
    envelope.gain.linearRampToValueAtTime(volume, when + .012);
    envelope.gain.exponentialRampToValueAtTime(.0001, when + duration);
    note.connect(envelope);
    envelope.connect(stageAudio.destination);
    note.onended = () => {
      note.disconnect();
      envelope.disconnect();
    };
    note.start(when);
    note.stop(when + duration);
  }
}

const icons = {
  globe: '<circle cx="12" cy="12" r="9"/><path d="M3 12h18M12 3a17 17 0 0 1 0 18 17 17 0 0 1 0-18"/>',
  chevron: '<path d="m9 5 7 7-7 7"/>',
  back: '<path d="M20 12H4m7-7-7 7 7 7"/>',
  check: '<path d="m5 12 4 4L19 6"/>',
  microphone: '<path d="M9 6.2a3 3 0 0 1 6 0v4.7a3 3 0 0 1-6 0z"/><path d="M6.2 10.6a5.8 5.8 0 0 0 11.6 0M12 16.7v3.6m-3 0h6"/>',
  stop: '<path fill="currentColor" stroke-width=".8" d="M6.7 5.7 17.5 5.5q1.1 0 1.1 1.3l-.2 10.7q0 1.1-1.2 1.1l-10.7-.2q-1.1 0-1.1-1.2L5.7 6.9q0-1.1 1-1.2Z"/>',
};

function icon(name) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "icon " + (name === "chevron" || name === "back" ? "directional" : ""));
  svg.setAttribute("viewBox", "0 0 24 24");
  svg.setAttribute("fill", "none");
  svg.setAttribute("stroke", "currentColor");
  svg.setAttribute("stroke-width", "1.7");
  svg.setAttribute("stroke-linecap", "round");
  svg.setAttribute("stroke-linejoin", "round");
  svg.setAttribute("aria-hidden", "true");
  svg.innerHTML = icons[name];
  return svg;
}

function node(tag, className, label) {
  const el = document.createElement(tag);
  if (className) el.className = className;
  if (label) el.textContent = label;
  return el;
}

function button(className, label, action, glyph) {
  const el = node("button", className);
  el.type = "button";
  if (glyph) el.append(icon(glyph));
  el.append(label);
  el.addEventListener("click", action);
  return el;
}

function setDocumentLanguage() {
  const locale = menu.locales.find((item) => item.id === displayLanguage);
  document.documentElement.lang = displayLanguage;
  document.documentElement.dir = locale.dir;
  $("dev-footer-label").textContent = text().developers;
  $("dev-open").textContent = text().howItWorks;
  filmOpen.setAttribute("aria-label", text().watchHowItWorks);
  film.setAttribute("aria-label", text().filmLabel);
  $("film-tip").textContent = text().howItWorks;
  $("film-title").textContent = text().howItWorks;
  $("film-close").textContent = text().close;
  const suffix = displayLanguage === "ja" ? "-ja" : "";
  const source = film.querySelector("source");
  const filmPath = `/demo/local-jev-cafe${suffix}.mp4`;
  if (source.getAttribute("src") !== filmPath) {
    source.setAttribute("src", filmPath);
    film.poster = `/static/film-poster${suffix}.jpg`;
    film.load();
  }
}

function chooseLanguage(code) {
  language = code;
  displayLanguage = code;
  choosingLanguage = false;
  try { localStorage.setItem("jev-language", code); } catch { /* Optional persistence. */ }
  if (connected) {
    send({ type: "language", lang: code });
    render(true);
  } else {
    connect();
    render(true);
  }
}

function openLanguages() {
  choosingLanguage = true;
  mic.stop();
  micNotice = null;
  render(true);
}

function send(payload, wait = false) {
  if (!connected || socket?.readyState !== WebSocket.OPEN || awaitingState) return;
  awaitingState = wait;
  socket.send(JSON.stringify(payload));
}

function connect() {
  clearTimeout(reconnectTimer);
  if (!language) return;
  if (socket?.readyState === WebSocket.CONNECTING) return;
  const protocol = location.protocol === "https:" ? "wss:" : "ws:";
  const connection = new WebSocket(protocol + "//" + location.host + "/ws?lang=" + encodeURIComponent(language));
  socket = connection;

  connection.onmessage = ({ data }) => {
    if (socket !== connection) return;
    const next = JSON.parse(data);
    if (next.type === "voice_unmatched") {
      if (mic.listening && next.step === state?.active_step) {
        micNotice = "micTryChoice";
        showVoice();
      }
      return;
    }
    if (next.event && micNotice === "micTryChoice") micNotice = null;
    const stageChanged = state?.active_step !== next.active_step;
    const focus = connected && (stageChanged || next.event === "reset" || next.event === "undo");
    connected = true;
    connectionNotice = null;
    awaitingState = false;
    state = next;
    undoDeadline = next.undo ? performance.now() + next.undo.remaining_ms : 0;
    if (state.language !== language) send({ type: "language", lang: language });
    if (!choosingLanguage && next.event === "selected") {
      const reveal = () => {
        render(focus && document.activeElement !== $("undo-button"));
        enterStage();
        if (stageChanged) playStageChime();
      };
      if (flySelection(next.selection, reveal)) {
        showVoice();
        showUndo();
      } else {
        reveal();
      }
    } else {
      render(focus);
    }
  };
  connection.onclose = () => {
    if (socket !== connection) return;
    connected = false;
    awaitingState = false;
    connectionNotice = "reconnecting";
    mic.stop();
    render();
    reconnectTimer = setTimeout(connect, 1600);
  };
}

function getStep(id) {
  return menu.steps.find((step) => step.id === id);
}

function optionLabel(id, value) {
  return getStep(id).options.find((option) => value === option.id)?.label[displayLanguage];
}

function drinkPhoto(drink, temperature, milk) {
  const recipe = menu.recipes[drink];
  if (!recipe) return "cafe";
  const serving = temperature || "Hot";
  if (milk && milk !== "No milk" && recipe.withMilk) return recipe.withMilk[serving];
  return recipe.photos[serving];
}

function showProgress() {
  progress.hidden = choosingLanguage || !state;
  if (progress.hidden) return;
  progress.setAttribute("aria-label", text().progress);
  const numbers = new Intl.NumberFormat(displayLanguage === "ar" ? "ar-u-nu-arab" : displayLanguage);
  const list = node("ol");
  menu.steps.forEach((step, i) => {
    const current = state.active_step === step.id;
    const done = Boolean(state.order[step.id]) && !current;
    const control = button("", step.title[displayLanguage], () => send({ type: "set_step", step: step.id }, true));
    const marker = node("span", "step-number", numbers.format(i + 1));
    marker.setAttribute("aria-hidden", "true");
    if (done) marker.replaceChildren(icon("check"));
    control.prepend(marker);
    if (current) control.setAttribute("aria-current", "step");
    if (done) control.classList.add("is-done");
    control.disabled = !connected || current || !state.editable.includes(step.id);
    const li = node("li");
    li.append(control);
    list.append(li);
  });
  progress.replaceChildren(list);
}

function heading(parts) {
  const el = node("h1", "", parts[0]);
  el.id = "stage-title";
  el.tabIndex = -1;
  if (parts[1]) el.append(displayLanguage === "ja" ? "" : " ", node("em", "", parts[1]));
  return el;
}

function showLanguageStage() {
  stage.className = "stage language-stage";
  const title = heading(text().languageTitle);
  const alternate = node("p", "language-subtitle", text().alternateTitle);
  alternate.lang = text().alternateLang;
  const list = node("div", "language-list");
  for (const locale of menu.locales) {
    const option = button("language-option", locale.label, () => chooseLanguage(locale.id));
    option.lang = locale.id;
    option.dir = locale.dir;
    option.append(icon(locale.id === language ? "check" : "chevron"));
    list.append(option);
  }
  stage.replaceChildren(title, alternate, list);
  if (language) {
    list.append(button("text-button", text().back, () => {
      choosingLanguage = false;
      render(true);
    }, "back"));
  }
}

function showComplete() {
  stage.className = "stage complete-stage";
  const order = state.order;
  const drink = optionLabel("drink", order.drink);
  const details = text().serveWith(drink, ["temp", "milk"].map((id) => optionLabel(id, order[id])));
  const actions = node("div", "complete-actions");
  actions.append(
    button("primary", text().buildAnother, () => send({ type: "reset" }, true)),
    button("text-button", text().back, () => send({ type: "back" }, true), "back"),
  );
  stage.replaceChildren(heading(text().completeTitle), node("p", "complete-summary", details), actions, voice);
}

function showMenuStage() {
  stage.className = "stage menu-stage";
  if (state?.complete) {
    showComplete();
    return;
  }
  const id = state?.active_step || "drink";
  const step = getStep(id);
  const order = state?.order || {};
  const splash = menu.recipes[order.drink]?.milk === "splash";
  const titles = { drink: "coffeeTitle", temp: "temperatureTitle", milk: splash ? "splashTitle" : "milkTitle" };
  const header = node("div", "stage-heading");
  header.append(heading(text()[titles[id]] || [step.prompt[displayLanguage]]));
  if (state?.can_go_back) {
    const actions = node("div", "stage-actions");
    actions.append(button("text-button", text().back, () => send({ type: "back" }, true), "back"));
    header.append(actions);
  }
  const cards = node("div", "choices");
  cards.dataset.step = id;
  const allowed = state?.options || step.options.map((option) => option.id);
  for (const opt of step.options.filter((option) => allowed.includes(option.id))) {
    const label = opt.label[displayLanguage];
    const selected = opt.id === order[id];
    const card = button("choice" + (selected ? " is-selected" : ""), "", () => {
      prepareStageChime();
      send({ type: "select", step: id, value: opt.id }, true);
    });
    card.dataset.value = opt.id;
    card.disabled = !connected;
    if (selected) card.setAttribute("aria-current", "true");
    const file = opt.image || drinkPhoto(
      id === "drink" ? opt.id : order.drink,
      id === "temp" ? opt.id : order.temp,
      id === "temp" ? order.milk : null,
    );
    const img = node("img");
    img.src = productArt(file);
    img.alt = "";
    const name = node("span", "choice-label");
    const arrow = icon(selected ? "check" : "chevron");
    arrow.classList.add("choice-icon");
    name.append(node("span", "", label), arrow);
    const frame = node("span", "choice-frame");
    frame.append(img, name);
    if (id === "drink" && Object.keys(menu.recipes[opt.id].photos).length === 1) {
      frame.append(node("span", "choice-serving", text().hotOnly));
    }
    card.append(frame);
    cards.append(card);
  }
  stage.replaceChildren(header, voice, cards);
}

function showPreview() {
  const order = choosingLanguage ? {} : state?.order || {};
  const file = drinkPhoto(order.drink, order.temp, order.milk);
  const url = productArt(file);
  if (photo.getAttribute("src") !== url) {
    photo.src = url;
    $("cup-thumb").src = url;
  }
  cupJump.hidden = choosingLanguage;
  cupJump.setAttribute("aria-label", text().order);
  $("cup-jump-label").textContent = text().order;
  orderPanel.hidden = choosingLanguage;
  if (orderPanel.hidden) return;
  const header = node("div", "order-header");
  header.append(node("h2", "", text().order));
  if (order.drink) header.append(button("text-button", text().reset, () => {
    mic.stop();
    send({ type: "reset" }, true);
  }));
  const list = node("dl");
  for (const step of menu.steps) {
    const row = node("div", "order-line");
    row.append(node("dt", "", step.title[displayLanguage]));
    const value = optionLabel(step.id, order[step.id]);
    const detail = node("dd", value ? "" : "is-empty");
    if (value && connected && state.editable.includes(step.id) && state.active_step !== step.id) {
      const edit = button("", value, () => send({ type: "set_step", step: step.id }, true));
      edit.setAttribute("aria-label", text().orderEdit + " " + step.title[displayLanguage] + " · " + value);
      edit.append(icon("chevron"));
      detail.append(edit);
    } else {
      detail.textContent = value || "—";
    }
    row.append(detail);
    list.append(row);
  }
  orderPanel.replaceChildren(header, list);
}

function showVoice() {
  voice.hidden = choosingLanguage;
  const complete = stage.classList.contains("complete-stage") && !choosingLanguage;
  voiceHint.hidden = !complete;
  if (complete) {
    voiceHint.textContent = text().buildAnotherHint(text().buildAnother);
    voiceButton.setAttribute("aria-describedby", voiceHint.id);
  } else {
    voiceButton.removeAttribute("aria-describedby");
  }
  voiceButton.disabled = !connected || mic.starting;
  voiceButton.setAttribute("aria-pressed", String(mic.listening));
  voiceButton.setAttribute("aria-label", mic.listening ? text().stop : text().start);
  voiceIcon.replaceChildren(icon(mic.listening ? "stop" : "microphone"));
  waveform.hidden = !mic.listening;
  voiceState.textContent = mic.listening ? text().listening : "";
  let message = micNotice || connectionNotice || (!connected && !choosingLanguage ? "connecting" : null);
  if (complete && message === "micTryChoice") message = "micTryCommand";
  notice.textContent = message ? text()[message] : "";
  notice.hidden = !message || choosingLanguage;
}

function cancelFlight() {
  activeFlight?.cancel();
  activeFlight = null;
}

function enterStage() {
  if (reducedMotion.matches) return;
  stage.querySelectorAll(".stage-heading, :scope > #stage-title, .choice, .complete-summary, .complete-actions").forEach((element, index) => {
    element.animate([
      { opacity: 0, transform: "translateY(11px)" },
      { opacity: 1, transform: "translateY(0)" },
    ], { duration: 500, delay: 75 + Math.min(index, 7) * 42, easing: "cubic-bezier(.2,.75,.25,1)", fill: "backwards" });
  });
}

function smoothStep(value) {
  const progress = Math.max(0, Math.min(1, value));
  return progress * progress * (3 - 2 * progress);
}

function flySelection(selection, reveal) {
  cancelFlight();
  if (!selection || reducedMotion.matches) return false;
  const choices = stage.querySelector(".choices");
  if (choices?.dataset.step !== selection.step) return false;
  const selected = [...choices.children].find((card) => card.dataset.value === selection.value);
  if (!selected) return false;
  const from = selected.getBoundingClientRect();
  const mobile = matchMedia("(max-width: 700px)").matches;
  const receiver = mobile ? cupJump : photo.parentElement;
  const to = receiver.getBoundingClientRect();
  if (from.bottom < 0 || from.top > innerHeight || !to.width) return false;

  const x = to.left + to.width / 2 - from.left - from.width / 2;
  const destinationY = Math.max(30, Math.min(innerHeight - 42, to.top + to.height * .51));
  const startY = from.top + from.height / 2;
  const y = destinationY - startY;
  const lift = Math.min(112, 28 + Math.abs(x) * .085, Math.min(startY, destinationY) * .38);
  const duration = mobile ? 1320 : 1520;
  const clone = selected.cloneNode(true);
  clone.classList.add("choice-flight");
  clone.setAttribute("aria-hidden", "true");
  clone.inert = true;
  clone.style.setProperty("--flight-duration", duration + "ms");
  Object.assign(clone.style, {
    left: from.left + "px",
    top: from.top + "px",
    width: from.width + "px",
    height: from.height + "px",
  });
  document.body.append(clone);

  choices.inert = true;
  const outgoing = [...choices.children].map((card, index) => {
    if (card === selected) return card.animate([{ opacity: 1 }, { opacity: 0 }], { duration: 130, fill: "forwards" });
    return card.animate([
      { opacity: 1, transform: "translateY(0) scale(1)" },
      { opacity: 0, transform: "translateY(8px) scale(.975)" },
    ], { duration: 470, delay: 95 + index * 42, easing: "cubic-bezier(.4,0,.3,1)", fill: "forwards" });
  });
  outgoing.push($("stage-title").animate([
    { opacity: 1, transform: "translateY(0)" },
    { opacity: 0, transform: "translateY(-6px)" },
  ], { duration: 370, delay: 710, easing: "ease-in-out", fill: "forwards" }));

  // Sample one continuous arc with separate easing for the lift and landing.
  const frames = Array.from({ length: 31 }, (_, index) => {
    const time = index / 30;
    const travel = smoothStep((time - .07) / .93);
    const offsetX = x * travel;
    const offsetY = y * travel - Math.sin(Math.PI * travel) * lift;
    const scale = 1 + .13 * smoothStep(time / .23) - .99 * smoothStep((time - .26) / .74);
    return {
      transform: `translate(${offsetX}px, ${offsetY}px) scale(${scale})`,
      opacity: 1 - smoothStep((time - .75) / .25),
    };
  });
  const animation = clone.animate(frames, { duration, fill: "both" });
  const flight = {
    finish() {
      if (activeFlight !== flight) return;
      reveal();
      if (!reducedMotion.matches) {
        receiver.animate([
          { boxShadow: "0 0 0 0 #e6cf8aa0" },
          { boxShadow: "0 0 0 11px #e6cf8a00" },
        ], { duration: 520, easing: "ease-out" });
      }
    },
    cancel() {
      animation.cancel();
      outgoing.forEach((effect) => effect.cancel());
      choices.inert = false;
      clone.remove();
    },
  };
  activeFlight = flight;
  animation.finished.then(flight.finish, () => {});
  return true;
}

function showUndo() {
  clearInterval(undoTick);
  const undo = state?.undo;
  const shell = $("undo-notice");
  shell.hidden = !undo || choosingLanguage || !connected || performance.now() >= undoDeadline;
  if (shell.hidden) return;
  const label = text().selected(optionLabel(undo.step, undo.value));
  if ($("undo-selection").textContent !== label) $("undo-selection").textContent = label;
  $("undo-button").textContent = text().undo;
  const timer = $("undo-timer");
  timer.max = undo.duration_ms;
  const tick = () => {
    timer.value = Math.max(0, undoDeadline - performance.now());
    if (!timer.value) {
      const focused = document.activeElement === $("undo-button");
      clearInterval(undoTick);
      shell.hidden = true;
      if (focused) $("stage-title").focus({ preventScroll: true });
    }
  };
  tick();
  if (!shell.hidden) undoTick = setInterval(tick, 35);
}

function render(focus = false) {
  if (!menu) return;
  cancelFlight();
  setDocumentLanguage();
  languageButton.hidden = choosingLanguage;
  languageButton.setAttribute("aria-label", text().changeLanguage);
  const locale = menu.locales.find((item) => item.id === displayLanguage);
  languageButton.replaceChildren(icon("globe"), locale.label);
  $("workbench").classList.toggle("is-welcome", choosingLanguage);
  showProgress();
  if (choosingLanguage) showLanguageStage();
  else showMenuStage();
  showPreview();
  showVoice();
  showUndo();
  if (focus) $("stage-title").focus();
}

const mic = createVoiceInput(waveform, {
  onAudio: (pcm) => {
    if (connected && socket?.readyState === WebSocket.OPEN && socket.bufferedAmount < 64 * 1024) {
      socket.send(pcm);
    }
  },
  onChange: showVoice,
  onStop: () => send({ type: "reset_audio" }),
  onError: (reason) => {
    micNotice = reason;
    showVoice();
  },
});

photo.addEventListener("load", () => {
  photo.classList.remove("art-enter");
  requestAnimationFrame(() => photo.classList.add("art-enter"));
});
voiceButton.addEventListener("click", () => {
  micNotice = null;
  if (mic.listening) mic.stop();
  else {
    prepareStageChime();
    mic.start();
  }
});
reducedMotion.addEventListener("change", ({ matches }) => {
  if (matches) activeFlight?.finish();
});
languageButton.addEventListener("click", openLanguages);
filmOpen.addEventListener("click", () => {
  mic.stop();
  filmDialog.showModal();
});
filmDialog.addEventListener("close", () => film.pause());
$("dev-open").addEventListener("click", () => {
  mic.stop();
  showDeveloperPanel(displayLanguage, text());
});
$("undo-button").addEventListener("click", () => {
  if (state?.undo && performance.now() < undoDeadline) {
    send({ type: "undo", id: state.undo.id }, true);
  }
});
cupJump.addEventListener("click", () => {
  $("preview").scrollIntoView({ block: "start", behavior: reducedMotion.matches ? "instant" : "smooth" });
});
window.addEventListener("pagehide", () => {
  mic.stop();
  stageAudio?.close().catch(() => {});
  stageAudio = null;
  clearTimeout(reconnectTimer);
});
window.addEventListener("pageshow", ({ persisted }) => {
  if (persisted && language && socket?.readyState > WebSocket.OPEN) connect();
});

async function loadMenu() {
  try {
    const response = await fetch("/api/menu");
    if (!response.ok) throw new Error("Menu unavailable");
    menu = await response.json();
    const stored = savedLanguage();
    if (menu.locales.some(({ id }) => id === stored && copy[id])) chooseLanguage(stored);
    else render();
  } catch {
    stage.replaceChildren(heading([text().loadError]), button("outline", text().retry, loadMenu));
  }
}

loadMenu();
