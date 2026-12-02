const state = { banks: [], training: null, bank: "ccaf", domain: "all", practiceTest: "all", search: "", mode: "study", questions: [], quiz: null, trainingQuiz: null, timer: { secondsLeft: 0, running: false, interval: null } };
const $ = (selector) => document.querySelector(selector);
const escapeHtml = (value) => String(value).replace(/[&<>"']/g, (char) => ({ "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#039;" }[char]));

async function init() {
  const menuToggle = document.querySelector(".menu-toggle");
  const siteNav = $("#site-nav");
  if (menuToggle && siteNav) {
    menuToggle.addEventListener("click", () => {
      const open = siteNav.classList.toggle("open");
      menuToggle.setAttribute("aria-expanded", String(open));
    });
    siteNav.addEventListener("click", (event) => {
      if (!event.target.closest("a")) return;
      siteNav.classList.remove("open");
      menuToggle.setAttribute("aria-expanded", "false");
    });
  }
  const dedicatedUdQuiz = document.documentElement.dataset.page === "ud-ccar-f-quiz";
  if (dedicatedUdQuiz) {
    const response = await fetch("ud-ccar-f.json");
    if (!response.ok) throw new Error(`Could not load UD-CCAR-F question bank (${response.status})`);
    state.banks = [await response.json()];
  } else {
    const [response, udResponse] = await Promise.all([fetch("questions.json"), fetch("ud-ccar-f.json")]);
    if (!response.ok) throw new Error(`Could not load question bank (${response.status})`);
    const payload = await response.json();
    state.banks = payload.banks;
    if (udResponse.ok) state.banks.push(await udResponse.json());
  }
  state.banks.forEach(normalizeBank);
  state.snippets = await loadSnippets();
  const requestedBank = new URLSearchParams(window.location.search).get("bank");
  if (dedicatedUdQuiz) state.bank = "ud-ccar-f";
  else if (requestedBank && state.banks.some((bank) => bank.id === requestedBank)) state.bank = requestedBank;
  document.querySelectorAll("[data-bank]").forEach((button) => button.classList.toggle("active", button.dataset.bank === state.bank));
  if (state.bank === "ud-ccar-f" && (document.documentElement.dataset.page === "quiz" || dedicatedUdQuiz)) {
    document.title = "UD-CCAR-F 360-Question Quiz | Claude Foundations";
    const heading = document.querySelector(".section-heading h2");
    if (heading) heading.textContent = "UD-CCAR-F · 360-question practice quiz.";
  }

  // Delegated answer-click listener (attached once, survives #quiz-view re-renders).
  if ($("#quiz-view")) $("#quiz-view").addEventListener("click", (event) => {
    const navigationButton = event.target.closest("[data-quiz-navigation]");
    if (navigationButton && !navigationButton.disabled) {
      navigateQuiz(navigationButton.dataset.quizNavigation);
      return;
    }
    const button = event.target.closest("[data-choice]");
    if (button && !button.disabled) answerQuiz(button.dataset.choice);
  });

  const trainingResponse = await fetch("training.json");
  if (trainingResponse.ok && $("#training-chapters")) {
    state.training = await trainingResponse.json();
    renderTraining();
  }
  if (!$("#study-view")) return;
  updateSummary();
  renderDomainFilter();
  renderPracticeTestFilter();
  render();

  // FIX: bank toggle must not force study mode, must clear stale quiz state,
  // and must restart the quiz if the user was already in quiz mode.
  document.querySelectorAll("[data-bank]").forEach((button) => button.addEventListener("click", () => {
    if (state.bank === button.dataset.bank) return; // no-op if already selected
    state.bank = button.dataset.bank;
    state.domain = "all";
    state.practiceTest = "all";
    state.search = "";
    document.querySelectorAll("[data-bank]").forEach((item) => item.classList.toggle("active", item === button));
    // Clear stale quiz + view so no disabled buttons can swallow clicks.
    state.quiz = null;
    if ($("#quiz-view")) $("#quiz-view").innerHTML = "";
    if ($("#score-value")) $("#score-value").textContent = "0 / 0";
    if ($("#score-percent")) $("#score-percent").textContent = "No answers yet";
    renderDomainFilter();
    renderPracticeTestFilter();
    render();                 // rebuilds study view + timer note for the new bank
    if (state.mode === "quiz") startQuiz();  // fresh pool for the new bank
    else renderQuizPlaceholder();            // keep #quiz-view consistent while hidden
  }));

  if ($("#search")) $("#search").addEventListener("input", (event) => { state.search = event.target.value.trim().toLowerCase(); render(); });
  if ($("#domain-filter")) $("#domain-filter").addEventListener("change", (event) => {
    state.domain = event.target.value;
    // Domain change while in quiz mode: restart with the new filtered pool.
    if (state.mode === "quiz") startQuiz(); else render();
  });
  if ($("#practice-test-filter")) $("#practice-test-filter").addEventListener("change", (event) => {
    state.practiceTest = event.target.value;
    if (state.mode === "quiz") startQuiz(); else render();
  });
  if ($("#study-mode")) $("#study-mode").addEventListener("click", () => setMode("study"));
  if ($("#quiz-mode")) $("#quiz-mode").addEventListener("click", () => setMode("quiz"));
  if ($("#timer-start-stop")) $("#timer-start-stop").addEventListener("click", toggleIndependentTimer);
  if ($("#timer-reset")) $("#timer-reset").addEventListener("click", resetIndependentTimer);
  if ($("#training-timer-start-stop")) $("#training-timer-start-stop").addEventListener("click", toggleTrainingTimer);
  if ($("#training-timer-reset")) $("#training-timer-reset").addEventListener("click", resetTrainingTimer);
  if ($("#hero-quiz")) $("#hero-quiz").addEventListener("click", () => { document.querySelector("#study").scrollIntoView(); startQuiz(); });
  if ($("#nav-quiz")) $("#nav-quiz").addEventListener("click", (event) => { event.preventDefault(); startQuiz(); });

  // data-page lives on <html>, not <body>.
  if (document.documentElement.dataset.page === "quiz" || dedicatedUdQuiz) startQuiz();
}

function currentBank() { return state.banks.find((bank) => bank.id === state.bank); }
function normalizeBank(bank) {
  bank.questions = bank.questions.map((question) => {
    const options = Array.isArray(question.options)
      ? Object.fromEntries(question.options.map((option) => [option.id, option.text]))
      : question.options;
    const correctAnswers = question.correctAnswers || (question.correct_answer ? [question.correct_answer] : []);
    return {
      ...question,
      stem: question.stem || question.question,
      options,
      correctAnswers,
      correct_answer: correctAnswers[0],
      domain_id: question.domain_id ?? question.domain ?? "Unclassified",
      domain_name: question.domain_name || question.domain || "Unclassified",
      explanation: question.explanation || "",
      practiceTest: question.practiceTest ?? null,
      scorable: question.scorable !== false,
    };
  });
  bank.domains = bank.domains || [];
  bank.practiceTests = bank.practiceTests || [];
}
function updateSummary() {
  const total = state.banks.reduce((sum, bank) => sum + bank.questions.length, 0);
  if ($("#total-count")) $("#total-count").textContent = total;
  state.banks.forEach((bank) => { if ($(`#${bank.id}-count`)) $(`#${bank.id}-count`).textContent = bank.questions.length; });
}
function renderDomainFilter() {
  $("#domain-filter").innerHTML = `<option value="all">All domains</option>` +
    currentBank().domains.map((domain) => `<option value="${domain.id}">Domain ${domain.id}: ${escapeHtml(domain.name)}</option>`).join("");
  $("#domain-filter").value = state.domain;
}
function renderPracticeTestFilter() {
  const select = $("#practice-test-filter");
  if (!select) return;
  const tests = currentBank().practiceTests || [];
  select.innerHTML = `<option value="all">All practice tests</option>` +
    tests.map((test) => `<option value="${test.id}">${escapeHtml(test.name)} (${test.questionCount})</option>`).join("");
  select.value = state.practiceTest;
  select.parentElement.classList.toggle("hidden", !tests.length);
}
function filteredQuestions() {
  return currentBank().questions.filter((question) => {
    const text = `${question.stem} ${question.explanation} ${Object.values(question.options).join(" ")}`.toLowerCase();
    return question.scorable && (state.domain === "all" || String(question.domain_id) === state.domain) &&
      (state.practiceTest === "all" || String(question.practiceTest) === state.practiceTest) &&
      (!state.search || text.includes(state.search));
  });
}
function render() {
  state.questions = filteredQuestions();
  $("#results-count").textContent = `${state.questions.length} question${state.questions.length === 1 ? "" : "s"}`;
  const duration = state.questions.length * 2;
  $("#timer-note").textContent = `Official-guide pacing: 2 minutes per question · ${duration >= 60 ? `${Math.floor(duration / 60)}h ${duration % 60}m` : `${duration}m`} total`;
  resetIndependentTimer();
  $("#empty-state").classList.toggle("hidden", state.questions.length > 0 || state.mode === "quiz");
  $("#study-view").classList.toggle("hidden", state.mode !== "study");
  $("#quiz-view").classList.toggle("hidden", state.mode !== "quiz");
  renderTimerPanel();
  if (state.mode === "study") renderStudy();
}
function renderStudy() {
  $("#study-view").innerHTML = state.questions.map((question, index) => {
    const options = Object.entries(question.options).map(([letter, text]) =>
      `<div class="option"><span class="letter">${letter}</span><span>${escapeHtml(text)}</span></div>`).join("");
    const scenario = question.scenarioId && currentBank().scenarios?.find((item) => item.id === question.scenarioId);
    return `<article class="question-card"><div class="question-meta"><span>${question.practiceTest ? `Practice Test ${question.practiceTest} · ` : ""}${escapeHtml(question.domain_name)}</span><span class="question-number">#${question.questionNumber || index + 1}</span></div>${scenario ? `<details class="question-scenario"><summary>Scenario</summary><p>${escapeHtml(scenario.text)}</p></details>` : ""}<h3>${escapeHtml(question.stem)}</h3>${contextSnippetHtml(question)}<div class="options">${options}</div><button class="reveal" type="button" data-answer="${question.id}">Show answer & rationale ↓</button><div class="answer-panel hidden" id="answer-${question.id}"><strong>Correct answer: ${question.correctAnswers.join(", ")}</strong>${question.explanation ? `<br>${escapeHtml(question.explanation)}` : ""}${answerSnippetHtml(question)}</div></article>`;
  }).join("");
  document.querySelectorAll("[data-answer]").forEach((button) => button.addEventListener("click", () => {
    const panel = $(`#answer-${button.dataset.answer}`);
    panel.classList.toggle("hidden");
    button.textContent = panel.classList.contains("hidden") ? "Show answer & rationale ↓" : "Hide answer ↑";
  }));
}
function setMode(mode) {
  state.mode = mode; setModeButtons();
  if (mode === "quiz") startQuiz(); else render();
}
function setModeButtons() {
  if ($("#study-mode")) $("#study-mode").classList.toggle("active", state.mode === "study");
  if ($("#quiz-mode")) $("#quiz-mode").classList.toggle("active", state.mode === "quiz");
}
function startQuiz(timed = false) {
  const questions = filteredQuestions();
  const pool = state.bank === "ud-ccar-f" ? questions : [...questions].sort(() => Math.random() - 0.5);
  if (!pool.length) { renderQuizPlaceholder(); return; }
  state.mode = "quiz"; state.quiz = { questions: pool, index: 0, score: 0, answered: false, selected: new Set(), responses: {}, drafts: {} };
  setModeButtons(); render(); renderQuiz();
  const quizSection = document.querySelector(".study-section");
  if (quizSection) quizSection.scrollIntoView({ behavior: "smooth", block: "start" });
}
function renderQuizPlaceholder() {
  if ($("#quiz-view")) $("#quiz-view").innerHTML = "";
  if ($("#score-value")) $("#score-value").textContent = "0 / 0";
  if ($("#score-percent")) $("#score-percent").textContent = "No answers yet";
}
function renderQuiz() {
  const quiz = state.quiz; const question = quiz.questions[quiz.index]; const progress = quiz.index / quiz.questions.length * 100;
  const answeredCount = Object.keys(quiz.responses).length;
  const response = quiz.responses[quiz.index];
  quiz.answered = Boolean(response);
  quiz.selected = response ? new Set(response.selected) : new Set(quiz.drafts[quiz.index] || []);
  const multiple = question.correctAnswers.length > 1;
  const scenario = question.scenarioId && currentBank().scenarios?.find((item) => item.id === question.scenarioId);
  $("#quiz-view").innerHTML = `<div class="quiz-shell"><div class="quiz-progress"><span>QUESTION ${quiz.index + 1} OF ${quiz.questions.length}</span><span class="quiz-progress-score">${quiz.score} correct · ${answeredCount ? Math.round(quiz.score / answeredCount * 100) : 0}%</span><span>${multiple ? `Select ${question.requiredSelections} answers` : "Single answer"}</span></div><div class="quiz-track"><span style="width:${progress}%"></span></div>${scenario ? `<details class="question-scenario"><summary>Scenario</summary><p>${escapeHtml(scenario.text)}</p></details>` : ""}<h3>${escapeHtml(question.stem)}</h3>${contextSnippetHtml(question)}<div class="quiz-options">${Object.entries(question.options).map(([letter, text]) => `<button class="quiz-option${quiz.selected.has(letter) ? " selected" : ""}${response && question.correctAnswers.includes(letter) ? " correct" : ""}${response && quiz.selected.has(letter) && !question.correctAnswers.includes(letter) ? " incorrect" : ""}" data-choice="${letter}" type="button" aria-pressed="${quiz.selected.has(letter)}"${response ? " disabled" : ""}><span class="letter">${letter}</span><span>${escapeHtml(text)}</span></button>`).join("")}</div>${multiple ? `<button class="quiz-next quiz-submit" data-choice="submit" type="button"${response ? " disabled" : ""}>Submit answer</button>` : ""}<div id="quiz-feedback">${response ? `<div class="quiz-feedback"><strong>${response.correct ? "Correct." : `Incorrect — the correct answer${question.correctAnswers.length > 1 ? "s are" : " is"} ${question.correctAnswers.join(", ")}.`}</strong>${question.explanation ? `<br>${escapeHtml(question.explanation)}` : ""}${answerSnippetHtml(question)}</div>` : ""}</div><div class="quiz-navigation"><button class="quiz-next" type="button" data-quiz-navigation="previous"${quiz.index === 0 ? " disabled" : ""}>← Previous</button><button class="quiz-next" type="button" data-quiz-navigation="next">${quiz.index + 1 === quiz.questions.length ? "See results" : "Next →"}</button></div></div>`;
  updateScoreCard();
}
function renderTimerPanel() {
  const panel = $("#timer-panel");
  if (!panel) return;
  const timer = state.timer;
  const time = timer.secondsLeft ? formatTime(timer.secondsLeft) : "Not started";
  const note = timer.running ? "Timer running independently of quiz answers." : (timer.secondsLeft ? "Timer stopped. Resume when ready." : "Use this optional timer while you work through the quiz.");
  $("#timer-panel-time").textContent = time;
  $("#timer-panel-note").textContent = note;
  const button = $("#timer-start-stop");
  if (button) button.textContent = timer.running ? "Stop timer" : (timer.secondsLeft ? "Start timer" : "Start timer");
}
function formatTime(seconds) { const hours = Math.floor(seconds / 3600); const minutes = Math.floor(seconds % 3600 / 60); const remainder = seconds % 60; return hours ? `${String(hours).padStart(2, "0")}:${String(minutes).padStart(2, "0")}:${String(remainder).padStart(2, "0")}` : `${String(minutes).padStart(2, "0")}:${String(remainder).padStart(2, "0")}`; }
function toggleIndependentTimer() {
  const timer = state.timer;
  if (timer.running) { clearInterval(timer.interval); timer.interval = null; timer.running = false; }
  else {
    if (!timer.secondsLeft) timer.secondsLeft = filteredQuestions().length * 2 * 60;
    timer.running = true; timer.interval = setInterval(() => { timer.secondsLeft--; if (timer.secondsLeft <= 0) { timer.secondsLeft = 0; clearInterval(timer.interval); timer.interval = null; timer.running = false; } renderTimerPanel(); }, 1000);
  }
  renderTimerPanel();
}
function resetIndependentTimer() {
  if (state.timer.interval) clearInterval(state.timer.interval);
  state.timer = { secondsLeft: 0, running: false, interval: null };
  renderTimerPanel();
}
function renderTrainingTimer() {
  const timer = state.timer;
  $("#training-timer-time").textContent = timer.secondsLeft ? formatTime(timer.secondsLeft) : "Not started";
  $("#training-timer-note").textContent = timer.running ? "Timer running independently of quiz answers." : (timer.secondsLeft ? "Timer stopped. Resume when ready." : "Optional pacing timer for 120 questions.");
  $("#training-timer-start-stop").textContent = timer.running ? "Stop timer" : "Start timer";
}
function toggleTrainingTimer() {
  const timer = state.timer;
  if (timer.running) {
    clearInterval(timer.interval);
    timer.interval = null;
    timer.running = false;
  } else {
    if (!timer.secondsLeft) timer.secondsLeft = 240 * 60;
    timer.running = true;
    timer.interval = setInterval(() => {
      timer.secondsLeft--;
      if (timer.secondsLeft <= 0) {
        timer.secondsLeft = 0;
        clearInterval(timer.interval);
        timer.interval = null;
        timer.running = false;
      }
      renderTrainingTimer();
    }, 1000);
  }
  renderTrainingTimer();
}
function resetTrainingTimer() {
  if (state.timer.interval) clearInterval(state.timer.interval);
  state.timer = { secondsLeft: 0, running: false, interval: null };
  renderTrainingTimer();
}
function updateScoreCard() {
  if (!state.quiz || !$("#score-value")) return;
  const total = Object.keys(state.quiz.responses).length;
  const percent = total ? Math.round(state.quiz.score / total * 100) : 0;
  $("#score-value").textContent = `${state.quiz.score} / ${total}`;
  $("#score-percent").textContent = total ? `${percent}% correct so far` : "No answers yet";
}
function answerQuiz(choice) {
  // FIX: guard against stale state so clicks are never silently swallowed.
  const quiz = state.quiz;
  if (!quiz || quiz.answered || !quiz.questions[quiz.index]) return;
  const question = quiz.questions[quiz.index];
  if (question.correctAnswers.length > 1) {
    quiz.selected = quiz.selected || new Set();
    if (choice !== "submit") {
      if (quiz.selected.has(choice)) quiz.selected.delete(choice); else quiz.selected.add(choice);
      quiz.drafts[quiz.index] = [...quiz.selected];
      document.querySelector(`[data-choice="${choice}"]`)?.classList.toggle("selected", quiz.selected.has(choice));
      document.querySelector(`[data-choice="${choice}"]`)?.setAttribute("aria-pressed", String(quiz.selected.has(choice)));
      return;
    }
    if (quiz.selected.size === 0) return;
  }
  quiz.answered = true;
  const selected = question.correctAnswers.length > 1 ? quiz.selected : new Set([choice]);
  const correct = question.correctAnswers.length === selected.size && question.correctAnswers.every((answer) => selected.has(answer));
  if (correct) quiz.score++;
  quiz.responses[quiz.index] = { selected: [...selected], correct };
  delete quiz.drafts[quiz.index];
  updateScoreCard();
  document.querySelectorAll("[data-choice]").forEach((button) => {
    button.disabled = true;
    if (question.correctAnswers.includes(button.dataset.choice)) button.classList.add("correct");
    else if (selected.has(button.dataset.choice)) button.classList.add("incorrect");
  });
  $("#quiz-feedback").innerHTML = `<div class="quiz-feedback"><strong>${correct ? "Correct." : `Incorrect — the correct answer${question.correctAnswers.length > 1 ? "s are" : " is"} ${question.correctAnswers.join(", ")}.`}</strong>${question.explanation ? `<br>${escapeHtml(question.explanation)}` : ""}${answerSnippetHtml(question)}</div>`;
  $("#quiz-view [data-quiz-navigation='next']").disabled = false;
}
function navigateQuiz(direction) {
  const quiz = state.quiz;
  if (!quiz) return;
  if (direction === "previous" && quiz.index > 0) {
    quiz.index--;
    renderQuiz();
  } else if (direction === "next") {
    if (quiz.index + 1 === quiz.questions.length) showQuizResult();
    else {
      quiz.index++;
      renderQuiz();
    }
  }
}
function showQuizResult(timeExpired = false) {
  const quiz = state.quiz;
  const answeredCount = Object.keys(quiz.responses).length;
  const percent = answeredCount ? Math.round(quiz.score / answeredCount * 100) : 0;
  const summary = answeredCount ? `You answered ${quiz.score} of ${answeredCount} attempted question${answeredCount === 1 ? "" : "s"} correctly${timeExpired ? " before the timer ended" : ""}.` : `You didn't answer any questions${timeExpired ? " before the timer ended" : ""}.`;
  $("#quiz-view").innerHTML = `<div class="quiz-shell quiz-result"><p class="eyebrow">${timeExpired ? "Time is up" : "Quiz complete"}</p><strong>${percent}%</strong><p>${summary}</p><button class="quiz-next" type="button" id="try-again">${quiz.timed ? "Start Timer again" : "Try another quiz"}</button></div>`;
  $("#try-again").addEventListener("click", () => startQuiz());
}
init().catch((error) => { $("#study-view").innerHTML = `<div class="empty-state"><h3>Question bank unavailable</h3><p>${escapeHtml(error.message)}</p></div>`; });

/* ---------- Code snippets (data: ud-ccar-f-snippets.json, built by scripts/build_snippets.py) ---------- */
async function loadSnippets() {
  try {
    const response = await fetch("ud-ccar-f-snippets.json");
    return response.ok ? await response.json() : null;
  } catch (error) { return null; }   // snippets are an enhancement; the quiz works without them
}
const SNIPPET_KEYWORDS = {
  python: "def|return|if|else|elif|for|in|not|import|from|try|except|class|None|True|False|and|or|lambda|raise|while|break|assert|with|as|continue|yield|pass",
  javascript: "const|let|var|function|return|if|else|for|of|in|new|await|async|throw|import|from|true|false|null|undefined|test|expect|class|try|catch",
  java: "try|catch|new|return|throw|public|class|void|if|else|final|static",
  bash: "git|claude|mkdir|mv|rm|cp|cat|jq|echo|exit|if|then|fi|for|do|done|cd|npm|python3|pytest|grep|curl",
};
const SNIPPET_LANGS = {
  json: { c: "\\/\\/[^\\n]*", y: "\"(?:[^\"\\\\\\n]|\\\\.)*\"(?=\\s*:)", s: "\"(?:[^\"\\\\\\n]|\\\\.)*\"", k: "\\b(?:true|false|null)\\b", n: "-?\\b\\d+(?:\\.\\d+)?\\b" },
  yaml: { c: "#[^\\n]*", y: "^[ \\t-]*[A-Za-z_][\\w.\\-/]*(?=:)", s: "\"(?:[^\"\\\\\\n]|\\\\.)*\"", k: "\\b(?:true|false|null)\\b", n: "\\b\\d+(?:\\.\\d+)?\\b" },
  python: { c: "#[^\\n]*", s: "f?\"(?:[^\"\\\\\\n]|\\\\.)*\"|f?'(?:[^'\\\\\\n]|\\\\.)*'", k: `\\b(?:${SNIPPET_KEYWORDS.python})\\b`, n: "\\b\\d+(?:\\.\\d+)?\\b" },
  javascript: { c: "\\/\\/[^\\n]*", s: "\"(?:[^\"\\\\\\n]|\\\\.)*\"|'(?:[^'\\\\\\n]|\\\\.)*'|`(?:[^`\\\\]|\\\\.)*`", k: `\\b(?:${SNIPPET_KEYWORDS.javascript})\\b`, n: "\\b\\d+(?:\\.\\d+)?\\b" },
  java: { c: "\\/\\/[^\\n]*|\\/\\*[\\s\\S]*?\\*\\/", s: "\"(?:[^\"\\\\\\n]|\\\\.)*\"", k: `\\b(?:${SNIPPET_KEYWORDS.java})\\b`, n: "\\b\\d+\\b" },
  bash: { c: "#[^\\n]*", s: "\"(?:[^\"\\\\\\n]|\\\\.)*\"|'(?:[^'\\\\\\n]*)'", y: "(?<=\\s)--?[A-Za-z][\\w-]*", k: `\\b(?:${SNIPPET_KEYWORDS.bash})\\b`, n: "\\b\\d+\\b" },
  markdown: { c: "<!--[\\s\\S]*?-->", y: "^#{1,6} [^\\n]*", k: "@[\\w./-]+", n: "(?!)" },
};
SNIPPET_LANGS.typescript = SNIPPET_LANGS.javascript;
const SNIPPET_REGEX = Object.fromEntries(Object.entries(SNIPPET_LANGS).map(([lang, r]) =>
  [lang, new RegExp(Object.entries(r).map(([group, pattern]) => `(?<${group}>${pattern})`).join("|"), "gm")]));
const SNIPPET_CLASS = { c: "tk-comment", y: "tk-key", s: "tk-string", k: "tk-keyword", n: "tk-number" };

function highlightCode(code, lang) {
  if (lang === "diff") {
    return code.split("\n").map((line) => `<span class="${line[0] === "+" ? "tk-add" : line[0] === "-" ? "tk-del" : "tk-plain"}">${escapeHtml(line)}</span>`).join("\n");
  }
  const regex = SNIPPET_REGEX[lang];
  if (!regex) return escapeHtml(code);
  regex.lastIndex = 0;
  let html = "", last = 0, match;
  while ((match = regex.exec(code)) !== null) {
    if (match[0] === "") { regex.lastIndex++; continue; }
    const group = Object.keys(match.groups).find((name) => match.groups[name] !== undefined);
    html += escapeHtml(code.slice(last, match.index)) + `<span class="${SNIPPET_CLASS[group]}">${escapeHtml(match[0])}</span>`;
    last = match.index + match[0].length;
  }
  return html + escapeHtml(code.slice(last));
}
function codeBlockHtml(block) {
  return `<figure class="code-block"><figcaption><span class="code-label">${escapeHtml(block.label)}</span><span class="code-lang">${escapeHtml(block.lang)}</span><button class="code-copy" type="button">Copy</button></figcaption><pre><code>${highlightCode(block.code, block.lang)}</code></pre></figure>`;
}
function snippetFor(question) {
  const snippets = state.snippets;
  if (!snippets || !snippets.map) return null;
  // UD-CCAR-F ids are already globally unique strings; Quiz Hub banks use "<bank>:<id>".
  const key = state.bank === "ud-ccar-f" ? question.id : `${state.bank}:${question.id}`;
  return snippets.templates[snippets.map[key]] || null;
}
function contextSnippetHtml(question) {
  const snippet = snippetFor(question);
  if (!snippet?.ctx?.length) return "";
  return `<details class="snippet-panel snippet-context" open><summary><span class="snippet-badge">&lt;/&gt; Code context</span><span class="snippet-sub">What the question is describing, in code</span></summary>${snippet.ctx.map(codeBlockHtml).join("")}</details>`;
}
function answerSnippetHtml(question) {
  const snippet = snippetFor(question);
  if (!snippet?.ans?.length) return "";
  return `<div class="snippet-panel snippet-answer"><div class="snippet-head"><span class="snippet-badge good">✔ Correct answer in code</span></div>${snippet.ans.map(codeBlockHtml).join("")}${snippet.tip ? `<p class="snippet-tip"><strong>Key idea:</strong> ${escapeHtml(snippet.tip)}</p>` : ""}</div>`;
}
document.addEventListener("click", (event) => {
  const button = event.target.closest(".code-copy");
  if (!button) return;
  const text = button.closest(".code-block").querySelector("code").textContent;
  const done = () => { button.textContent = "Copied"; setTimeout(() => { button.textContent = "Copy"; }, 1200); };
  if (navigator.clipboard?.writeText) navigator.clipboard.writeText(text).then(done, () => {});
  else done();
});

function renderTraining() {
  const training = state.training;
  const audioCount = training.chapters.reduce((sum, chapter) => sum + chapter.audio.length, 0);
  if ($("#training-count")) $("#training-count").textContent = `${training.chapters.length} chapters · ${audioCount} podcast episodes · ${training.quiz.length} quiz questions`;
  if ($("#training-chapters")) $("#training-chapters").innerHTML = training.chapters.map((chapter) => `
    <article class="chapter-card">
      <div class="chapter-number">0${chapter.number}</div>
      <div class="chapter-body"><p class="chapter-label">Chapter ${chapter.number}</p><h3>${escapeHtml(chapter.title)}</h3>
      <details><summary>Listen to chapter podcast <span>(${chapter.audio.length} episodes)</span></summary>
      <div class="audio-list">${chapter.audio.map((episode) => `<div class="audio-row"><span>${escapeHtml(episode.title)}</span><audio controls preload="none" src="${encodeURI(episode.file)}"></audio></div>`).join("")}</div></details></div>
    </article>`).join("");
  if ($("#material-links")) {
    const samePage = $("#notes-viewer");
    $("#material-links").innerHTML = training.chapters.map((chapter) => `<a href="${encodeURI(chapter.material)}"${samePage ? ` data-note="${encodeURI(chapter.material)}"` : ' target="_blank" rel="noopener"'}><span>Chapter ${chapter.number}</span>${escapeHtml(chapter.title)} <b>↗</b></a>`).join("");
    if (samePage) {
      const links = document.querySelectorAll("[data-note]");
      links.forEach((link) => link.addEventListener("click", (event) => {
        event.preventDefault();
        samePage.src = link.dataset.note;
        links.forEach((item) => item.classList.toggle("selected", item === link));
      }));
      links[0]?.click();
    }
  }
  if ($("#training-quiz-intro")) $("#training-quiz-intro").textContent = `Practice with all ${training.quiz.length} scenario-based questions from the five training domains.`;
  if ($("#training-quiz-start")) $("#training-quiz-start").addEventListener("click", startTrainingQuiz);
  if (document.documentElement.classList.contains("intensive-theme") && $("#training-quiz-card")) startTrainingQuiz();
}
function startTrainingQuiz() {
  state.trainingQuiz = { questions: [...state.training.quiz].sort(() => Math.random() - 0.5), index: 0, score: 0, answered: false, responses: {} };
  if ($("#training-quiz-start")) $("#training-quiz-start").classList.add("hidden");
  renderTrainingQuestion();
}
function renderTrainingQuestion() {
  const quiz = state.trainingQuiz; const question = quiz.questions[quiz.index];
  const response = quiz.responses[quiz.index];
  quiz.answered = Boolean(response);
  $("#training-quiz-card").classList.remove("hidden");
  $("#training-quiz-card").innerHTML = `<div class="training-quiz-progress">Question ${quiz.index + 1} of ${quiz.questions.length} · ${quiz.score} correct</div><h4>${escapeHtml(question.stem)}</h4><div class="training-options">${question.options.map((option, index) => `<button type="button" class="training-option${response && index === question.correct ? " correct" : ""}${response && index === response.selected && index !== question.correct ? " incorrect" : ""}" data-training-choice="${index}"${response ? " disabled" : ""}><span>${String.fromCharCode(65 + index)}</span>${escapeHtml(option)}</button>`).join("")}</div><div id="training-feedback">${response ? `<div class="training-feedback"><strong>${response.correct ? "Correct." : `The correct answer is ${String.fromCharCode(65 + question.correct)}.`}</strong><br>${escapeHtml(question.explanation)}</div>` : ""}</div><div class="quiz-navigation"><button class="quiz-next" type="button" data-training-navigation="previous"${quiz.index === 0 ? " disabled" : ""}>← Previous</button><button class="quiz-next" type="button" data-training-navigation="next">${quiz.index + 1 === quiz.questions.length ? "Finish quiz" : "Next →"}</button></div>`;
  document.querySelectorAll("[data-training-choice]").forEach((button) => button.addEventListener("click", () => answerTrainingQuestion(Number(button.dataset.trainingChoice))));
  document.querySelectorAll("[data-training-navigation]").forEach((button) => button.addEventListener("click", () => {
    if (!button.disabled) navigateTrainingQuestion(button.dataset.trainingNavigation);
  }));
}
function answerTrainingQuestion(choice) {
  const quiz = state.trainingQuiz; if (quiz.answered) return; quiz.answered = true;
  const question = quiz.questions[quiz.index]; const correct = choice === question.correct; if (correct) quiz.score++;
  quiz.responses[quiz.index] = { selected: choice, correct };
  document.querySelectorAll("[data-training-choice]").forEach((button) => { button.disabled = true; if (Number(button.dataset.trainingChoice) === question.correct) button.classList.add("correct"); else if (Number(button.dataset.trainingChoice) === choice) button.classList.add("incorrect"); });
  $("#training-feedback").innerHTML = `<div class="training-feedback"><strong>${correct ? "Correct." : `The correct answer is ${String.fromCharCode(65 + question.correct)}.`}</strong><br>${escapeHtml(question.explanation)}</div>`;
  $("#training-quiz-card [data-training-navigation='next']").disabled = false;
}
function navigateTrainingQuestion(direction) {
  const quiz = state.trainingQuiz;
  if (!quiz) return;
  if (direction === "previous" && quiz.index > 0) {
    quiz.index--;
    renderTrainingQuestion();
  } else if (direction === "next") {
    if (quiz.index + 1 === quiz.questions.length) {
      const answeredCount = Object.keys(quiz.responses).length;
      $("#training-quiz-card").innerHTML = `<div class="training-result"><strong>${quiz.score}/${answeredCount}</strong><p>${answeredCount ? `Correct out of ${answeredCount} attempted questions.` : "You didn't answer any questions."} Keep going — revisit a chapter guide and try again.</p><button class="quiz-next" id="training-retry" type="button">Try another quiz</button></div>`;
      $("#training-retry").addEventListener("click", startTrainingQuiz);
    } else {
      quiz.index++;
      renderTrainingQuestion();
    }
  }
}
