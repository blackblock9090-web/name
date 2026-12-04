// 카테고리 이름과 픽셀 아이콘을 한곳에서 관리해요.
// 아이콘의 글자 하나가 색칠할 픽셀 하나예요. 점은 투명한 칸이에요.
const categories = {
  school: "학교",
  daily: "일상",
  game: "게임",
  promise: "약속",
  other: "기타",
};

const artwork = {
  chest: {
    colors: { o: "#263127", l: "#c8c389", m: "#a49f64", d: "#716d48", g: "#f0d79a", s: "#535942" },
    rows: [
      "................",
      "................",
      "...oooooooooo...",
      "..ollllllllllo..",
      ".olmmmmmmmmmddo.",
      ".olmlmmlmmlmddo.",
      ".olmmmmmmmmmddo.",
      ".oooooogggooooo.",
      ".ommmdoglgoddso.",
      ".olmmmoooooddso.",
      ".olmlmmlmmlmdso.",
      ".olmmmmmmmmmdso.",
      ".oddddddddddsso.",
      "..oooooooooooo..",
      "................",
      "................",
    ],
  },
  school: {
    colors: { o: "#293e33", l: "#97b899", m: "#5b846b", d: "#3a6152", p: "#f1dfb6", g: "#cbad73" },
    rows: [
      "................",
      "....oooooooo....",
      "...ollllllllo...",
      "..olmmmmmmmlo...",
      "..odmmpppmmlo...",
      "..odmppppmmlo...",
      "..odmmmgmmmlo...",
      "..odmmmmmmmlo...",
      "..odmmmmmmmlo...",
      "..odddddddddo...",
      "..opppppppppo...",
      "..opgggggggpo...",
      "...oooooooooo...",
      "......gg........",
      "......g.........",
      "................",
    ],
  },
  daily: {
    colors: { o: "#634e35", l: "#f4dc97", m: "#d4aa5d", d: "#a98043", p: "#fff0bd" },
    rows: [
      "................",
      ".......oo.......",
      "...o...ll...o...",
      "..ol..oooo..lo..",
      "....oolllmoo....",
      "....olppllmo....",
      "...olppplllmo...",
      ".ololllllllmolo.",
      ".ololllllllmolo.",
      "...olllllmddo...",
      "....olmmdddo....",
      "....oodddoo.....",
      "..ol..oooo..lo..",
      "...o...ll...o...",
      ".......oo.......",
      "................",
    ],
  },
  game: {
    colors: { o: "#3d374e", l: "#c7bad8", m: "#9a89b0", d: "#706185", s: "#f5ddad", g: "#a8cdb3" },
    rows: [
      "................",
      "................",
      ".......oo.......",
      "........oo......",
      "...oooooooooo...",
      "..ollllllllllo..",
      ".olmlommmmsmldo.",
      ".olmooommgmlsdo.",
      ".olmlommmmgmldo.",
      ".olmmmmmmmmmmdo.",
      ".odmdooooodmddo.",
      "..odoo...ooddo..",
      "..ooo......ooo..",
      "................",
      "................",
      "................",
    ],
  },
  promise: {
    colors: { o: "#604239", l: "#e6aa96", d: "#b67160", p: "#f4dec1", m: "#d8bb9f", g: "#825446" },
    rows: [
      "................",
      "....oo....oo....",
      "...oggooooggo...",
      "..olgllllllglo..",
      "..ollllllllllo..",
      "..oddddddddddo..",
      "..opppppppppdo..",
      "..opggppggppdo..",
      "..oppmppmgppdo..",
      "..opggppppppdo..",
      "..oppmppggppdo..",
      "..opppppppppdo..",
      "..ommmmmmmmmdo..",
      "...oooooooooo...",
      "................",
      "................",
    ],
  },
  other: {
    colors: { o: "#334c51", l: "#c6e5d5", m: "#88b5af", d: "#578d91", g: "#e3d19b" },
    rows: [
      "................",
      "............g...",
      "...........ggg..",
      ".....oooo...g...",
      "....olllmo......",
      "...ollllmdo.....",
      "..olmomomddo....",
      "..oomlmoddoo....",
      "...omlmoddo.....",
      "....ommodo......",
      ".g...omoo.......",
      "ggg...oo........",
      ".g..............",
      "................",
      "................",
      "................",
    ],
  },
};

// 처음 열 때만 예시를 넣어요. 예시를 모두 지워도 다시 생기지 않아요.
const examples = [
  { slot: 0, category: "school", title: "과학 보고서", content: "금요일까지 식물 관찰 기록을 정리하고, 시간별로 찍은 사진을 넣기." },
  { slot: 1, category: "daily", title: "책 반납하기", content: "수요일 하교길에 도서관에 들러 빌린 책 두 권 반납하기." },
  { slot: 2, category: "game", title: "탐험 준비물", content: "다음 탐험에는 지도, 회복 아이템, 여분의 식량 챙기기." },
  { slot: 3, category: "promise", title: "토요일 약속", content: "토요일 오후 2시에 도서관 앞에서 친구 만나기." },
  { slot: 4, category: "other", title: "읽고 싶은 책", content: "다음에 도서관에 가면 별과 밤하늘에 관한 책 찾아보기." },
];

const storageKey = "memory-inventory-v1";
const baseSlots = 27;
const storageMessage = document.querySelector("#storage-message");

const slots = document.querySelector("#slots");
const filters = document.querySelector("#filters");
const search = document.querySelector("#search");
const resultCount = document.querySelector("#result-count");
const memoryCount = document.querySelector("#memory-count");
const detailIcon = document.querySelector("#detail-icon");
const detailCategory = document.querySelector("#detail-category");
const detailTitle = document.querySelector("#detail-title");
const detailContent = document.querySelector("#detail-content");
const detailActions = document.querySelector("#detail-actions");
const addButton = document.querySelector("#add-memory");

const formDialog = document.querySelector("#memory-dialog");
const form = document.querySelector("#memory-form");
const titleInput = document.querySelector("#memory-title");
const categoryInput = document.querySelector("#memory-category");
const contentInput = document.querySelector("#memory-content");
const formError = document.querySelector("#form-error");
const deleteDialog = document.querySelector("#delete-dialog");
const deleteError = document.querySelector("#delete-error");

let memories = loadMemories();
let activeCategory = "all";
let selectedSlot = memories[0]?.slot ?? null;
let editingMemory = null;
let targetSlot = null;
let renderedColumns = 0;

function showError(element, message) {
  element.textContent = message;
  element.hidden = !message;
}

function loadMemories() {
  try {
    const saved = localStorage.getItem(storageKey);
    if (saved === null) {
      localStorage.setItem(storageKey, JSON.stringify(examples));
      return examples;
    }
    const storedMemories = JSON.parse(saved);
    if (Array.isArray(storedMemories)) return storedMemories;
    throw new Error("저장된 기억의 형식이 올바르지 않습니다.");
  } catch {
    showError(storageMessage, "기억을 불러올 수 없어요. 브라우저의 저장 설정을 확인해 주세요.");
    return [];
  }
}

// 저장이 성공한 뒤에만 화면에 쓸 목록을 바꿔요.
function saveMemories(updatedMemories, errorElement) {
  try {
    localStorage.setItem(storageKey, JSON.stringify(updatedMemories));
    memories = updatedMemories;
    showError(storageMessage, "");
    return true;
  } catch {
    showError(errorElement, "기억을 저장할 수 없어요. 브라우저의 저장 공간이나 설정을 확인해 주세요.");
    return false;
  }
}

function drawIcon(name) {
  const { colors, rows } = artwork[name];
  const canvas = document.createElement("canvas");
  canvas.width = 16;
  canvas.height = 16;
  canvas.setAttribute("aria-hidden", "true");
  const brush = canvas.getContext("2d");

  rows.forEach((row, y) => {
    [...row].forEach((pixel, x) => {
      if (colors[pixel]) {
        brush.fillStyle = colors[pixel];
        brush.fillRect(x, y, 1, 1);
      }
    });
  });
  return canvas;
}

function matchesFilters(memory) {
  const keyword = search.value.trim().toLowerCase();
  const correctCategory = activeCategory === "all" || memory.category === activeCategory;
  const containsKeyword = memory.title.toLowerCase().includes(keyword) ||
    memory.content.toLowerCase().includes(keyword);
  return correctCategory && containsKeyword;
}

// 검색이나 필터를 쓰면 결과를 왼쪽부터 모아 보여 줘요.
// 전체 보기로 돌아오면 기억은 원래 슬롯에 표시돼요.
function isFiltered() {
  return activeCategory !== "all" || search.value.trim() !== "";
}

function getColumnCount() {
  return Number(getComputedStyle(slots).getPropertyValue("--columns"));
}

function renderInventory() {
  const visibleMemories = memories.filter(matchesFilters);
  if (!visibleMemories.some((memory) => memory.slot === selectedSlot)) selectedSlot = null;

  const filtered = isFiltered();
  const positions = new Map();
  visibleMemories.forEach((memory, index) => {
    positions.set(filtered ? index : memory.slot, memory);
  });
  const lastPosition = Math.max(-1, ...positions.keys());
  // CSS의 열 수에 맞춰 마지막 줄도 빈 슬롯으로 채워요.
  renderedColumns = getColumnCount();
  const neededSlots = Math.max(baseSlots, lastPosition + 1);
  const slotCount = Math.ceil(neededSlots / renderedColumns) * renderedColumns;
  const slotButtons = document.createDocumentFragment();

  let firstEmpty = true;
  for (let index = 0; index < slotCount; index++) {
    const memory = positions.get(index);
    slotButtons.append(createSlot(memory, index, filtered, firstEmpty));
    if (!memory) firstEmpty = false;
  }
  slots.replaceChildren(slotButtons);
  memoryCount.textContent = memories.length;
  resultCount.textContent = filtered
    ? (visibleMemories.length ? "검색 결과 " + visibleMemories.length + "개" : "일치하는 기억이 없어요.")
    : "";
  updateFilterButtons();
  showDetail();
}

function createSlot(memory, index, filtered, firstEmpty) {
  const button = document.createElement("button");
  button.type = "button";
  button.className = "slot";

  if (memory) {
    button.dataset.memorySlot = memory.slot;
    button.setAttribute("aria-pressed", "false");
    const label = document.createElement("span");
    label.className = "slot-name";
    label.textContent = memory.title;
    button.append(drawIcon(memory.category), label);
    button.title = memory.title;
    button.addEventListener("click", () => {
      selectedSlot = memory.slot;
      showDetail();
    });
  } else {
    button.classList.add("empty");
    if (firstEmpty) button.classList.add("first-empty");
    button.setAttribute("aria-label", (index + 1) + "번 빈 슬롯에 기억 추가");
    const plus = document.createElement("span");
    plus.className = "plus-icon";
    plus.setAttribute("aria-hidden", "true");
    button.append(plus);
    button.addEventListener("click", () => openForm(null, filtered ? null : index));
  }
  return button;
}

function showDetail() {
  const memory = memories.find((item) => item.slot === selectedSlot);
  for (const button of slots.querySelectorAll("[data-memory-slot]")) {
    const selected = Number(button.dataset.memorySlot) === selectedSlot;
    button.classList.toggle("selected", selected);
    button.setAttribute("aria-pressed", String(selected));
  }

  detailIcon.replaceChildren();
  detailCategory.hidden = !memory;
  detailActions.hidden = !memory;
  if (memory) {
    detailIcon.append(drawIcon(memory.category));
    detailCategory.textContent = categories[memory.category];
    detailTitle.textContent = memory.title;
    detailContent.textContent = memory.content;
  } else {
    detailIcon.append(drawIcon("chest"));
    detailTitle.textContent = "기억을 선택하세요";
    detailContent.textContent = "아이템을 누르면 기억의 내용을 볼 수 있어요.";
  }
}

function updateFilterButtons() {
  for (const button of filters.children) {
    button.setAttribute("aria-pressed", String(button.dataset.category === activeCategory));
  }
}

function createFilters() {
  for (const [category, label] of Object.entries({ all: "전체", ...categories })) {
    const button = document.createElement("button");
    button.type = "button";
    button.className = "filter";
    button.dataset.category = category;
    if (category !== "all") button.append(drawIcon(category));
    button.append(label);
    button.addEventListener("click", () => {
      activeCategory = category;
      renderInventory();
    });
    filters.append(button);
  }
}

function openForm(memory = null, slot = null) {
  editingMemory = memory;
  targetSlot = slot;
  document.querySelector("#form-title").textContent = memory ? "기억 수정" : "새 기억 추가";
  titleInput.value = memory?.title ?? "";
  contentInput.value = memory?.content ?? "";
  categoryInput.value = memory?.category ?? (activeCategory === "all" ? "school" : activeCategory);
  showError(formError, "");
  formDialog.showModal();
}

// 추가 버튼을 누른 경우에는 가장 앞에 있는 빈 슬롯을 사용해요.
function findEmptySlot() {
  const used = new Set(memories.map((memory) => memory.slot));
  let slot = 0;
  while (used.has(slot)) slot++;
  return slot;
}

function submitMemory(event) {
  event.preventDefault();
  const title = titleInput.value.trim();
  const content = contentInput.value.trim();
  if (!title || !content) {
    showError(formError, "제목과 내용을 모두 적어 주세요.");
    (title ? contentInput : titleInput).focus();
    return;
  }

  const memory = {
    slot: editingMemory?.slot ?? targetSlot ?? findEmptySlot(),
    title,
    content,
    category: categoryInput.value,
  };
  const updated = editingMemory
    ? memories.map((item) => item.slot === memory.slot ? memory : item)
    : [...memories, memory];
  if (!saveMemories(updated, formError)) return;

  // 현재 필터에 가려지는 기억도 저장 직후에는 확인할 수 있게 해요.
  if (!matchesFilters(memory)) {
    search.value = "";
    activeCategory = "all";
  }
  selectedSlot = memory.slot;
  formDialog.close();
  renderInventory();
  slots.querySelector(".selected").focus();
}

function openDeleteDialog() {
  const memory = memories.find((item) => item.slot === selectedSlot);
  if (!memory) return;
  document.querySelector("#delete-description").textContent =
    "‘" + memory.title + "’ 기억을 삭제하면 복구할 수 없어요.";
  showError(deleteError, "");
  deleteDialog.showModal();
}

function deleteMemory() {
  const updated = memories.filter((item) => item.slot !== selectedSlot);
  if (!saveMemories(updated, deleteError)) return;
  selectedSlot = null;
  deleteDialog.close();
  renderInventory();
  addButton.focus();
}

// 화면을 처음 그린 뒤 검색, 추가, 수정, 삭제 버튼을 연결해요.
for (const element of document.querySelectorAll("[data-icon]")) {
  element.append(drawIcon(element.dataset.icon));
}
for (const [category, label] of Object.entries(categories)) {
  categoryInput.add(new Option(label, category));
}
createFilters();
renderInventory();

search.addEventListener("input", renderInventory);
window.addEventListener("resize", () => {
  if (getColumnCount() !== renderedColumns) renderInventory();
});
form.addEventListener("submit", submitMemory);
form.addEventListener("input", () => showError(formError, ""));
addButton.addEventListener("click", () => openForm());
document.querySelector("#edit-memory").addEventListener("click", () => {
  const memory = memories.find((item) => item.slot === selectedSlot);
  if (memory) openForm(memory);
});
document.querySelector("#delete-memory").addEventListener("click", openDeleteDialog);
document.querySelector("#confirm-delete").addEventListener("click", deleteMemory);
document.querySelector("#cancel-delete").addEventListener("click", () => deleteDialog.close());
document.querySelector("#close-form").addEventListener("click", () => formDialog.close());
document.querySelector("#cancel-form").addEventListener("click", () => formDialog.close());
