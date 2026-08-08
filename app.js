const screens = [...document.querySelectorAll(".screen")];
const progressDots = document.querySelector("#progressDots");
const toast = document.querySelector("#toast");
const likeScale = document.querySelector("#likeScale");
const scaleValue = document.querySelector("#scaleValue");
const scaleLabel = document.querySelector("#scaleLabel");
const scaleHint = document.querySelector("#scaleHint");
const scaleMaxLabel = document.querySelector("#scaleMaxLabel");
const scalePanel = document.querySelector(".scale-panel");
const stressButton = document.querySelector("#stressButton");
const whyForm = document.querySelector("#whyForm");
const whyText = document.querySelector("#whyText");
const charCount = document.querySelector("#charCount");
const answerTicket = document.querySelector("#answerTicket");
const galleryGrid = document.querySelector("#galleryGrid");
const memoryUpload = document.querySelector("#memoryUpload");
const whatsappButton = document.querySelector("#whatsappButton");
const replayButton = document.querySelector("#replayButton");
const lightbox = document.querySelector("#lightbox");
const lightboxBody = document.querySelector("#lightboxBody");
const lightboxCaption = document.querySelector("#lightboxCaption");
const lightboxClose = document.querySelector("#lightboxClose");

const screenOrder = ["intro", "q1", "q2", "q3", "q4", "q5", "museum"];
const WHATSAPP_NUMBER = "26776580694";
const answers = {
  q1: "",
  q2: "10",
  q3: "",
  q4: "",
  q5: ""
};

let scaleUpgraded = false;
let activeMemories = [];

const fallbackMemories = [
  {
    type: "image",
    src: "assets/memory-placeholder-1.png",
    title: "First memory waiting for your photo"
  },
  {
    type: "image",
    src: "assets/memory-placeholder-2.png",
    title: "Soft laughs and cute plans"
  },
  {
    type: "image",
    src: "assets/memory-placeholder-3.png",
    title: "A future chills corner"
  },
  {
    type: "image",
    src: "assets/memory-placeholder-4.png",
    title: "Kemo Seleka museum pass"
  }
];

function buildProgress() {
  progressDots.innerHTML = screenOrder
    .map((screen) => `<span class="progress-dot" data-dot="${screen}"></span>`)
    .join("");
}

function showToast(message) {
  toast.textContent = message;
  toast.classList.add("show");
  window.clearTimeout(showToast.timeout);
  showToast.timeout = window.setTimeout(() => toast.classList.remove("show"), 2200);
}

function showScreen(name) {
  screens.forEach((screen) => {
    screen.classList.toggle("active", screen.dataset.screen === name);
  });

  const fallbackIndex = screenOrder.indexOf("q1");
  const activeIndex = Math.max(screenOrder.indexOf(name), fallbackIndex);
  document.querySelectorAll(".progress-dot").forEach((dot, index) => {
    dot.classList.toggle("active", index <= activeIndex);
  });

  if (name === "museum") {
    renderTicket();
    loadGallery();
  }
}

function saveAnswer(button) {
  const key = button.dataset.answer;
  if (!key) return;

  answers[key] = button.dataset.value;

  document.querySelectorAll(`[data-answer="${key}"]`).forEach((item) => {
    item.classList.toggle("selected", item === button);
  });

  localStorage.setItem("kemoSurveyAnswers", JSON.stringify(answers));
}

function goFromButton(button) {
  saveAnswer(button);
  const target = button.dataset.go;
  if (!target) return;

  if (button.classList.contains("auto-next")) {
    showToast(button.dataset.value === "yes" ? "Noted, Kemo." : "Noted with dramatic respect.");
    window.setTimeout(() => showScreen(target), 420);
    return;
  }

  showScreen(target);
}

function updateScale(value) {
  scaleValue.textContent = String(value);
  answers.q2 = String(value);

  if (Number(value) === 10 && !scaleUpgraded) {
    scaleLabel.textContent = "perfect score";
    scaleHint.textContent = "Careful, the scale has feelings.";
    return;
  }

  scaleLabel.textContent = scaleUpgraded ? "new official score" : "selected score";
}

function upgradeScale() {
  scaleUpgraded = true;
  likeScale.min = "10";
  likeScale.max = "100";
  likeScale.value = "100";
  scaleMaxLabel.textContent = "100";
  scalePanel.classList.remove("upgraded");
  void scalePanel.offsetWidth;
  scalePanel.classList.add("upgraded");
  scaleHint.textContent = "Nice try, the scale has upgraded itself to 100.";
  updateScale(100);
  showToast("The scale said 100. We respect the scale.");
}

function renderTicket() {
  const items = [
    ["Truth", answers.q1 || "yes"],
    ["Like scale", `${answers.q2 || "10"} / ${scaleUpgraded ? "100" : "10"}`],
    ["Chills", answers.q3 || "pending"],
    ["No emotions", answers.q4 || "pending"],
    ["Why", answers.q5 || "Kemo kept it mysterious."]
  ];

  answerTicket.innerHTML = items
    .map(([label, value]) => {
      return `<div class="ticket-item"><span>${label}</span><strong>${escapeHtml(value)}</strong></div>`;
    })
    .join("");
}

function buildWhatsAppMessage() {
  return [
    "Kemo Seleka Sweet Survey replies",
    "",
    `Truth: ${answers.q1 || "yes"}`,
    `Like scale: ${answers.q2 || "10"} / ${scaleUpgraded ? "100" : "10"}`,
    `Chills and bonding: ${answers.q3 || "pending"}`,
    `Cool with each other no emotions: ${answers.q4 || "pending"}`,
    `Why: ${answers.q5 || "Kemo kept it mysterious."}`
  ].join("\n");
}

function buildWhatsAppUrl() {
  return `https://wa.me/${WHATSAPP_NUMBER}?text=${encodeURIComponent(buildWhatsAppMessage())}`;
}

function openWhatsApp() {
  const whatsappUrl = buildWhatsAppUrl();
  const opened = window.open(whatsappUrl, "_blank");

  if (!opened) {
    window.location.href = whatsappUrl;
    return;
  }

  showToast("WhatsApp message ready. Tap Send there.");
}

function escapeHtml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;")
    .replaceAll("'", "&#039;");
}

async function loadGallery() {
  try {
    const response = await fetch("/api/memories", { cache: "no-store" });
    if (!response.ok) throw new Error("No memory API");
    const memories = await response.json();
    activeMemories = memories.length ? memories : fallbackMemories;
  } catch {
    activeMemories = fallbackMemories;
  }

  renderGallery(activeMemories);
}

function renderGallery(memories) {
  galleryGrid.innerHTML = "";

  memories.forEach((memory, index) => {
    const button = document.createElement("button");
    button.className = "memory-card";
    button.type = "button";
    button.setAttribute("aria-label", `Open ${memory.title}`);

    const media =
      memory.type === "video"
        ? `<video src="${memory.src}" muted playsinline preload="metadata"></video>`
        : `<img src="${memory.src}" alt="${escapeHtml(memory.title)}" loading="${index > 2 ? "lazy" : "eager"}" />`;

    button.innerHTML = `${media}<span>${escapeHtml(memory.title)}</span>`;
    button.addEventListener("click", () => openMemory(memory));
    galleryGrid.append(button);
  });
}

function openMemory(memory) {
  lightboxBody.innerHTML =
    memory.type === "video"
      ? `<video src="${memory.src}" controls autoplay></video>`
      : `<img src="${memory.src}" alt="${escapeHtml(memory.title)}" />`;
  lightboxCaption.textContent = memory.title;

  if (typeof lightbox.showModal === "function") {
    lightbox.showModal();
  } else {
    lightbox.setAttribute("open", "");
  }
}

document.querySelectorAll("[data-go]").forEach((button) => {
  button.addEventListener("click", () => goFromButton(button));
});

stressButton.addEventListener("click", () => {
  stressButton.classList.add("shake");
  showToast("Stress accepted. We are still going.");
  window.setTimeout(() => showScreen("q1"), 650);
});

stressButton.addEventListener("animationend", () => {
  stressButton.classList.remove("shake");
});

likeScale.addEventListener("input", () => {
  const value = Number(likeScale.value);
  if (!scaleUpgraded && value < 10) {
    upgradeScale();
    return;
  }
  updateScale(value);
});

whyText.addEventListener("input", () => {
  charCount.textContent = `${whyText.value.length} / 260`;
});

whyForm.addEventListener("submit", (event) => {
  event.preventDefault();
  const answer = whyText.value.trim();

  if (answer.length < 2) {
    whyText.classList.remove("shake");
    void whyText.offsetWidth;
    whyText.classList.add("shake");
    showToast("Kemo must leave at least a tiny reason.");
    return;
  }

  answers.q5 = answer;
  localStorage.setItem("kemoSurveyAnswers", JSON.stringify(answers));
  showScreen("museum");
  openWhatsApp();
});

memoryUpload.addEventListener("change", (event) => {
  const uploads = [...event.target.files].map((file) => ({
    type: file.type.startsWith("video") ? "video" : "image",
    src: URL.createObjectURL(file),
    title: file.name.replace(/\.[^.]+$/, "").replaceAll(/[-_]+/g, " ")
  }));

  if (!uploads.length) return;

  activeMemories = [...uploads, ...activeMemories];
  renderGallery(activeMemories);
  showToast("Added to the museum for this visit.");
});

whatsappButton.addEventListener("click", openWhatsApp);

replayButton.addEventListener("click", () => {
  showScreen("intro");
});

lightboxClose.addEventListener("click", () => {
  lightbox.close();
  lightboxBody.innerHTML = "";
});

lightbox.addEventListener("click", (event) => {
  if (event.target === lightbox) {
    lightbox.close();
    lightboxBody.innerHTML = "";
  }
});

buildProgress();
showScreen("intro");
