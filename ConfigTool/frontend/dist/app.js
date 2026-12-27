let configData = { "root": { "items": [] } };
let currentFolder = "root";
const COLUMNS = 9;
const ROWS = 4;

const API_BASE = "/api";

// Elements
const gridContainer = document.getElementById("deck-grid");
const folderList = document.getElementById("folder-list");
const currentFolderTitle = document.getElementById("current-folder-title");
const btnSave = document.getElementById("btn-save");
const btnNewFolder = document.getElementById("btn-new-folder");

// Modal Elements
const editModal = document.getElementById("edit-modal");
const editForm = document.getElementById("edit-form");
const editRow = document.getElementById("edit-row");
const editCol = document.getElementById("edit-col");
const editType = document.getElementById("edit-type");
const editName = document.getElementById("edit-name");
const editTarget = document.getElementById("edit-target");
const editFolderSelect = document.getElementById("edit-folder-select");
const editActionSelect = document.getElementById("edit-action-select");
const groupTarget = document.getElementById("group-target");
const groupAction = document.getElementById("group-action");
const btnFetchFavicon = document.getElementById("btn-fetch-favicon");
const targetHint = document.getElementById("target-hint");
let availableActions = [];
const editIconFile = document.getElementById("edit-icon-file");
const editIconFilename = document.getElementById("edit-icon-filename");
const editIconPreview = document.getElementById("edit-icon-preview");
const btnModalCancel = document.getElementById("btn-modal-cancel");
const btnModalDelete = document.getElementById("btn-modal-delete");

function isDefaultIcon(filename) {
    return !filename || filename.startsWith("icon_");
}

function setIconPreview(filename) {
    editIconFilename.value = filename || "";
    if (filename) {
        editIconPreview.src = `/Icons/${filename}?t=${Date.now()}`;
        editIconPreview.classList.remove("hidden");
    } else {
        editIconPreview.src = "";
        editIconPreview.classList.add("hidden");
    }
}

async function loadConfig() {
    try {
        const res = await fetch(`${API_BASE}/config`);
        configData = await res.json();
        renderFolders();
        renderGrid();
    } catch (e) {
        console.error("Failed to load config", e);
    }
}

async function loadActions() {
    try {
        const res = await fetch(`${API_BASE}/actions`);
        availableActions = await res.json();
        editActionSelect.innerHTML = '<option value="" disabled selected></option>';
        availableActions.forEach(action => {
            const opt = document.createElement("option");
            opt.value = action.id;
            opt.textContent = action.name;
            editActionSelect.appendChild(opt);
        });
    } catch (e) {}
}

editType.onchange = () => {
    const labelTarget = document.getElementById("label-edit-target");

    // Default reset
    editTarget.classList.remove("hidden");
    editFolderSelect.classList.add("hidden");
    groupAction.classList.add("hidden");
    groupTarget.classList.remove("hidden");
    btnFetchFavicon.classList.add("hidden");
    targetHint.classList.add("hidden");
    targetHint.textContent = "";

    if (editType.value === "action") {
        editTarget.disabled = true;
        editActionSelect.disabled = false;
        groupTarget.classList.add("hidden");
        groupAction.classList.remove("hidden");

        // Auto-select icon if a default is available for the selected action
        const action = availableActions.find(a => a.id === editActionSelect.value);
        if (action && action.icon && isDefaultIcon(editIconFilename.value)) {
            setIconPreview(action.icon);
        }
    } else if (editType.value === "folder") {
        editTarget.disabled = true;
        editActionSelect.disabled = true;
        editTarget.classList.add("hidden");
        editFolderSelect.classList.remove("hidden");
        labelTarget.textContent = "Virtual Folder Name";

        if (isDefaultIcon(editIconFilename.value)) {
            setIconPreview("icon_folder.png");
        }

        // Populate folder select
        const prevVal = editFolderSelect.value;
        editFolderSelect.innerHTML = "";
        Object.keys(configData).forEach(folderId => {
            if (folderId === "root") return;
            const opt = document.createElement("option");
            opt.value = folderId;
            opt.textContent = folderId;
            editFolderSelect.appendChild(opt);
        });
        if (prevVal && configData[prevVal]) {
            editFolderSelect.value = prevVal;
        }
    } else if (editType.value === "web") {
        editTarget.disabled = false;
        editActionSelect.disabled = true;
        labelTarget.textContent = "URL";
        editTarget.placeholder = "https://example.com";
        btnFetchFavicon.classList.remove("hidden");
        targetHint.textContent = "任意のWebページURLを入力し、「ファビコン取得」でサイトのアイコンを自動取得できます。";
        targetHint.classList.remove("hidden");

        if (isDefaultIcon(editIconFilename.value)) {
            setIconPreview("icon_web.png");
        }
    } else if (editType.value === "shortcut") {
        editTarget.disabled = false;
        editActionSelect.disabled = true;
        labelTarget.textContent = "Target Path / URI";
        editTarget.placeholder = "C:\\Path\\To\\App.exe, .lnk, or steam://...";
        targetHint.textContent = ".lnk / .url / .exe ファイルをこの画面にドラッグ＆ドロップすると自動入力されます。";
        targetHint.classList.remove("hidden");
    } else {
        // empty
        editTarget.disabled = true;
        editActionSelect.disabled = true;
        groupTarget.classList.add("hidden");
    }
};

editActionSelect.onchange = () => {
    const action = availableActions.find(a => a.id === editActionSelect.value);
    if (action && action.icon) {
        setIconPreview(action.icon);
    }
};

btnFetchFavicon.onclick = async () => {
    const rawUrl = editTarget.value.trim();
    if (!rawUrl) {
        alert("URLを入力してください。");
        return;
    }

    const originalText = btnFetchFavicon.textContent;
    btnFetchFavicon.disabled = true;
    btnFetchFavicon.textContent = "取得中...";

    try {
        const res = await fetch(`${API_BASE}/fetch_favicon`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ url: rawUrl })
        });
        if (!res.ok) {
            const err = await res.json().catch(() => ({}));
            throw new Error(err.detail || "Invalid URL");
        }
        const data = await res.json();
        if (data.url) {
            editTarget.value = data.url;
        }
        if (data.icon) {
            setIconPreview(data.icon);
        }
        if (!editName.value.trim() && data.hostname) {
            editName.value = data.hostname.replace(/^www\./i, "");
        }
        if (data.fallback) {
            targetHint.textContent = "ファビコンを取得できなかったため、デフォルトのWebアイコンを設定しました。";
        } else {
            targetHint.textContent = "ファビコンを取得しました。";
        }
        targetHint.classList.remove("hidden");
    } catch (err) {
        alert(`ファビコンの取得に失敗しました: ${err.message}`);
    } finally {
        btnFetchFavicon.disabled = false;
        btnFetchFavicon.textContent = originalText;
    }
};

async function saveConfig() {
    try {
        const res = await fetch(`${API_BASE}/config`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ config: configData })
        });
        if (res.ok) {
            alert("Saved successfully!");
        }
    } catch (e) {
        console.error("Failed to save config", e);
        alert("Failed to save!");
    }
}

function renderFolders() {
    folderList.innerHTML = "";
    Object.keys(configData).forEach(folderId => {
        const li = document.createElement("li");
        li.className = `folder-item ${folderId === currentFolder ? 'active' : ''}`;

        const nameSpan = document.createElement("span");
        nameSpan.textContent = folderId;
        li.appendChild(nameSpan);

        if (folderId !== "root") {
            const delBtn = document.createElement("button");
            delBtn.textContent = "×";
            delBtn.className = "btn-delete-folder";
            delBtn.onclick = (e) => {
                e.stopPropagation();
                if (confirm(`Are you sure you want to delete folder '${folderId}'? Any icons pointing to this folder will be emptied.`)) {
                    deleteFolder(folderId);
                }
            };
            li.appendChild(delBtn);
        }

        li.onclick = () => {
            currentFolder = folderId;
            currentFolderTitle.textContent = folderId === "root" ? "Root" : `Folder: ${folderId}`;
            renderFolders();
            renderGrid();
        };
        folderList.appendChild(li);
    });
}

function deleteFolder(folderId) {
    if (folderId === "root") return;

    // Remove the folder
    delete configData[folderId];

    // Cascade delete any items pointing to this folder
    Object.keys(configData).forEach(fId => {
        configData[fId].items = configData[fId].items.filter(item => {
            if (item.type === "folder" && item.target === folderId) {
                return false;
            }
            return true;
        });
    });

    if (currentFolder === folderId) {
        currentFolder = "root";
        currentFolderTitle.textContent = "Root";
    }

    saveConfig();
    renderFolders();
    renderGrid();
}

function renderGrid() {
    gridContainer.innerHTML = "";
    const items = configData[currentFolder]?.items || [];

    // Create lookup
    const lookup = {};
    items.forEach(item => {
        lookup[`${item.row}-${item.col}`] = item;
    });

    for (let r = 0; r < ROWS; r++) {
        for (let c = 0; c < COLUMNS; c++) {
            const cell = document.createElement("div");
            cell.className = "grid-cell";
            cell.dataset.row = r;
            cell.dataset.col = c;

            // Drag and Drop handlers
            cell.ondragover = (e) => e.preventDefault();
            cell.ondrop = (e) => handleDrop(e, r, c);

            // Handle Home/Back fixed slots
            if (currentFolder !== "root" && r === 0 && (c === 0 || c === 1)) {
                cell.classList.add("filled");
                const img = document.createElement("img");
                img.src = `/Icons/` + (c === 0 ? "icon_home.png" : "icon_back.png");
                img.className = "cell-icon";
                cell.appendChild(img);

                const name = document.createElement("div");
                name.className = "cell-name";
                name.textContent = c === 0 ? "Home" : "Back";
                cell.appendChild(name);

                cell.onclick = () => alert("Home/Back slot is locked.");
                gridContainer.appendChild(cell);
                continue;
            }

            const item = lookup[`${r}-${c}`];

            if (item) {
                cell.classList.add("filled");
                cell.draggable = true;
                cell.ondragstart = (e) => {
                    e.dataTransfer.setData("text/plain", JSON.stringify({ sourceRow: r, sourceCol: c }));
                };

                if (item.icon) {
                    const img = document.createElement("img");
                    img.src = `/Icons/${item.icon}`;
                    img.className = "cell-icon";
                    cell.appendChild(img);
                } else {
                    const fallback = document.createElement("div");
                    fallback.className = "cell-icon";
                    fallback.style.background = "rgba(255,255,255,0.1)";
                    cell.appendChild(fallback);
                }

                const name = document.createElement("div");
                name.className = "cell-name";
                name.textContent = item.name || item.type;
                cell.appendChild(name);
            } else {
                cell.innerHTML = `<span style="color:var(--text-dim);font-size:10px;">Empty</span>`;
            }

            cell.onclick = () => openModal(r, c, item);
            gridContainer.appendChild(cell);
        }
    }
}

function handleDrop(e, targetRow, targetCol) {
    e.preventDefault();
    try {
        const data = JSON.parse(e.dataTransfer.getData("text/plain"));
        if (data.sourceRow === undefined || data.sourceCol === undefined) return;

        // Disallow dropping on locked slots
        if (currentFolder !== "root" && targetRow === 0 && (targetCol === 0 || targetCol === 1)) {
            alert("Cannot place item in locked Home/Back slot.");
            return;
        }

        const sourceRow = data.sourceRow;
        const sourceCol = data.sourceCol;
        if (sourceRow === targetRow && sourceCol === targetCol) return;

        // Find items
        let sourceItem = null;
        let targetItem = null;
        configData[currentFolder].items.forEach(i => {
            if (i.row === sourceRow && i.col === sourceCol) sourceItem = i;
            if (i.row === targetRow && i.col === targetCol) targetItem = i;
        });

        // Swap coordinates
        if (sourceItem) {
            sourceItem.row = targetRow;
            sourceItem.col = targetCol;
        }
        if (targetItem) {
            targetItem.row = sourceRow;
            targetItem.col = sourceCol;
        }

        renderGrid();
    } catch (err) {
        // Fallback for file drop (handled by window drop event)
    }
}

function openModal(row, col, item) {
    editRow.value = row;
    editCol.value = col;

    if (item) {
        // Map legacy "app" type to the unified "shortcut" (App / Shortcut) type
        editType.value = item.type === "app" ? "shortcut" : (item.type || "empty");
        editName.value = item.name || "";
        editTarget.value = item.target || "";
        setIconPreview(item.icon || "");
    } else {
        editType.value = "empty";
        editName.value = "";
        editTarget.value = "";
        editFolderSelect.value = "";
        editActionSelect.value = "";
        setIconPreview("");
    }

    editType.dispatchEvent(new Event("change"));

    if (item && item.type === "action") {
        editActionSelect.value = item.target || "";
    } else if (item && item.type === "folder") {
        editFolderSelect.value = item.target || "";
    }

    editModal.classList.remove("hidden");
}

function closeModal() {
    editModal.classList.add("hidden");
    editForm.reset();
}

editIconFile.onchange = async (e) => {
    const file = e.target.files[0];
    if (!file) return;

    const formData = new FormData();
    formData.append("file", file);

    try {
        const res = await fetch(`${API_BASE}/upload_icon`, {
            method: "POST",
            body: formData
        });
        if (!res.ok) {
            throw new Error("Upload failed");
        }
        const data = await res.json();
        editIconFilename.value = data.filename;
        // Show a local object URL for immediate preview
        editIconPreview.src = URL.createObjectURL(file);
        editIconPreview.classList.remove("hidden");
    } catch (err) {
        alert("Failed to upload icon.");
    }
};

editForm.onsubmit = (e) => {
    e.preventDefault();
    const row = parseInt(editRow.value);
    const col = parseInt(editCol.value);
    const type = editType.value;

    if (!configData[currentFolder]) {
        configData[currentFolder] = { items: [] };
    }

    let finalTarget = editTarget.value.trim();
    let finalIcon = editIconFilename.value;

    if (type === "action") {
        finalTarget = editActionSelect.value;
    } else if (type === "folder") {
        finalTarget = editFolderSelect.value;
        if (!finalTarget) {
            alert("フォルダを選択してください。まず左側の「New Folder」からフォルダを作成できます。");
            return;
        }
    } else if (type === "web") {
        if (!finalTarget) {
            alert("WebページのURLを入力してください。");
            return;
        }
        if (!/^https?:\/\//i.test(finalTarget)) {
            finalTarget = "https://" + finalTarget;
        }
        if (!finalIcon) {
            finalIcon = "icon_web.png";
        }
    }

    // Remove existing item at this position
    configData[currentFolder].items = configData[currentFolder].items.filter(i => i.row !== row || i.col !== col);

    if (type !== "empty") {
        const newItem = {
            id: `item_${Date.now()}`,
            type: type,
            name: editName.value.trim(),
            target: finalTarget,
            icon: finalIcon,
            row: row,
            col: col
        };
        configData[currentFolder].items.push(newItem);

        // If type is folder, make sure the folder exists in config
        if (type === "folder" && !configData[finalTarget]) {
            configData[finalTarget] = { items: [] };
            renderFolders();
        }
    }

    closeModal();
    renderGrid();
};

btnModalCancel.onclick = closeModal;

btnModalDelete.onclick = () => {
    const row = parseInt(editRow.value);
    const col = parseInt(editCol.value);
    if (configData[currentFolder]) {
        configData[currentFolder].items = configData[currentFolder].items.filter(i => i.row !== row || i.col !== col);
    }
    closeModal();
    renderGrid();
};

btnSave.onclick = saveConfig;

btnNewFolder.onclick = () => {
    const folderName = prompt("Enter new folder ID (e.g., 'games', 'tools'):");
    if (folderName === "root") {
        alert("'root' is a reserved folder name and cannot be created manually.");
        return;
    }
    if (folderName && !configData[folderName]) {
        configData[folderName] = { items: [] };
        renderFolders();
    }
};

window.addEventListener("dragover", (e) => {
    e.preventDefault();
});

window.addEventListener("drop", async (e) => {
    e.preventDefault();
    if (!editModal.classList.contains("hidden")) {
        const file = e.dataTransfer.files[0];
        const lowerName = file ? file.name.toLowerCase() : "";
        if (file && (lowerName.endsWith(".lnk") || lowerName.endsWith(".exe") || lowerName.endsWith(".url"))) {
            const formData = new FormData();
            formData.append("file", file);
            try {
                const res = await fetch(`${API_BASE}/parse_shortcut`, { method: "POST", body: formData });
                const data = await res.json();

                editType.value = data.suggested_type === "web" ? "web" : "shortcut";
                editType.dispatchEvent(new Event("change"));
                editName.value = data.name;

                if (data.target && !lowerName.endsWith(".exe")) {
                    editTarget.value = data.target;
                } else if (lowerName.endsWith(".exe")) {
                    editTarget.value = "";
                    targetHint.textContent = ".exe ファイルのフルパスはブラウザの制約上取得できないため、手動で入力してください。";
                    targetHint.classList.remove("hidden");
                }

                if (data.icon) {
                    setIconPreview(data.icon);
                }
            } catch (err) {
                alert("Failed to parse file");
            }
        }
    }
});

// Heartbeat
setInterval(() => {
    fetch(`${API_BASE}/heartbeat`).catch(() => {});
}, 2000);

// Start
loadConfig();
loadActions();

