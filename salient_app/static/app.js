(() => {
  "use strict";

  const NS = "http://www.w3.org/2000/svg";
  const RED = "#ff3038";
  const ALT = "#ffe45c";
  const objects = {
    shell: {
      name: "Shell",
      note: "Invite the learner to notice the shell's curved outer edge and the repeated ridges. Use only the details that are meaningful for this learner.",
      art: '<path d="M180 555 C205 340 330 155 500 120 C670 155 795 340 820 555 Q500 650 180 555Z" fill="#d9a56d" stroke="#fff0d8" stroke-width="12"/><path d="M500 125 Q430 335 180 555 M500 125 Q470 365 340 600 M500 125 L500 620 M500 125 Q560 365 660 600 M500 125 Q570 335 820 555" fill="none" stroke="#98633f" stroke-width="17" stroke-linecap="round"/>',
      features: [
        { id: "shell-edge", name: "Curved outer shell", path: "M180 555 C205 340 330 155 500 120 C670 155 795 340 820 555" },
        { id: "shell-ridges", name: "Several raised ridges", path: "M500 125 Q430 335 180 555 M500 125 Q470 365 340 600 M500 125 L500 620 M500 125 Q560 365 660 600 M500 125 Q570 335 820 555" },
        { id: "shell-point", name: "Pointed top", path: "M425 205 L500 120 L575 205" }
      ]
    },
    train: {
      name: "Train",
      note: "Look for the long row of windows and the large front door or front face. Keep the language concrete and visually descriptive.",
      art: '<rect x="140" y="220" width="720" height="330" rx="45" fill="#d9b58c" stroke="#fff0d8" stroke-width="12"/><path d="M140 410 H860" stroke="#76513d" stroke-width="18"/><rect x="190" y="275" width="135" height="105" rx="8" fill="#7b9ba5"/><rect x="355" y="275" width="135" height="105" rx="8" fill="#7b9ba5"/><rect x="520" y="275" width="135" height="105" rx="8" fill="#7b9ba5"/><rect x="685" y="275" width="120" height="105" rx="8" fill="#7b9ba5"/><rect x="410" y="425" width="180" height="125" rx="10" fill="#98633f"/><circle cx="270" cy="570" r="52" fill="#30231d" stroke="#d9b58c" stroke-width="12"/><circle cx="730" cy="570" r="52" fill="#30231d" stroke="#d9b58c" stroke-width="12"/>',
      features: [
        { id: "train-windows", name: "Row of many windows", path: "M190 275 H805 V380 H190 Z" },
        { id: "train-door", name: "Large door in front", path: "M410 425 H590 V550 H410 Z" },
        { id: "train-wheels", name: "Two large round wheels", path: "M270 570 m-52 0 a52 52 0 1 0 104 0 a52 52 0 1 0 -104 0 M730 570 m-52 0 a52 52 0 1 0 104 0 a52 52 0 1 0 -104 0" }
      ]
    },
    cat: {
      name: "Cat",
      note: "A cat may be recognized by visual details such as triangle-shaped ears, whiskers, and a tail. Select the features that are consistently visible in the chosen image.",
      art: '<path d="M280 250 L250 100 L410 205 Q500 170 590 205 L750 100 L720 250 Q790 340 750 470 Q680 600 500 600 Q320 600 250 470 Q210 340 280 250Z" fill="#c89b75" stroke="#fff0d8" stroke-width="12"/><path d="M335 350 Q390 300 445 350 M555 350 Q610 300 665 350" fill="none" stroke="#30231d" stroke-width="18" stroke-linecap="round"/><path d="M470 425 Q500 400 530 425 Q500 465 470 425Z" fill="#8d5148"/><path d="M500 450 L500 490 M500 490 Q460 520 430 490 M500 490 Q540 520 570 490" fill="none" stroke="#30231d" stroke-width="10"/><path d="M270 440 L100 410 M270 475 L100 485 M730 440 L900 410 M730 475 L900 485 M735 520 C900 600 900 340 800 390" stroke="#fff0d8" stroke-width="10"/>',
      features: [
        { id: "cat-ears", name: "Two triangle-shaped ears", path: "M280 250 L250 100 L410 205 M590 205 L750 100 L720 250" },
        { id: "cat-whiskers", name: "Long whiskers", path: "M270 440 L100 410 M270 475 L100 485 M730 440 L900 410 M730 475 L900 485" },
        { id: "cat-tail", name: "Curved tail", path: "M735 520 C900 600 900 340 800 390" }
      ]
    },
    elephant: {
      name: "Elephant",
      note: "Notice the large body, broad ears, and long trunk. Choose the details that are most visible and meaningful for this learner.",
      art: '<ellipse cx="470" cy="405" rx="235" ry="165" fill="#b99a7b" stroke="#fff0d8" stroke-width="12"/><ellipse cx="680" cy="285" rx="135" ry="125" fill="#b99a7b" stroke="#fff0d8" stroke-width="12"/><path d="M640 250 C530 95 420 170 465 340 C500 410 590 385 625 330" fill="#c9aa8c" stroke="#fff0d8" stroke-width="12"/><path d="M770 310 C875 370 850 500 785 520 C735 535 730 485 760 455" fill="none" stroke="#b99a7b" stroke-width="75" stroke-linecap="round"/><path d="M770 310 C875 370 850 500 785 520 C735 535 730 485 760 455" fill="none" stroke="#fff0d8" stroke-width="12" stroke-linecap="round"/><path d="M315 500 L300 625 Q360 650 405 620 L415 545 M535 545 L550 625 Q610 650 650 615 L625 480" fill="#b99a7b" stroke="#fff0d8" stroke-width="12"/><circle cx="720" cy="260" r="12" fill="#30231d"/>',
      features: [
        { id: "elephant-body", name: "Large body", path: "M235 405 A235 165 0 1 0 705 405 A235 165 0 1 0 235 405" },
        { id: "elephant-ears", name: "Big floppy ears", path: "M640 250 C530 95 420 170 465 340 C500 410 590 385 625 330" },
        { id: "elephant-trunk", name: "Long trunk", path: "M770 310 C875 370 850 500 785 520 C735 535 730 485 760 455" }
      ]
    },
    mug: {
      name: "Mug",
      note: "Look for the cup's round opening, tall body, and curved handle. These are visible structural features rather than the mug's use.",
      art: '<path d="M250 220 H700 L660 590 Q475 640 290 590Z" fill="#b77b55" stroke="#fff0d8" stroke-width="14"/><ellipse cx="475" cy="220" rx="225" ry="65" fill="#e9d6bf" stroke="#fff0d8" stroke-width="14"/><ellipse cx="475" cy="220" rx="175" ry="38" fill="#49352b"/><path d="M700 300 C920 250 920 540 675 520" fill="none" stroke="#d6b18e" stroke-width="65"/><path d="M700 300 C920 250 920 540 675 520" fill="none" stroke="#fff0d8" stroke-width="13"/>',
      features: [
        { id: "mug-opening", name: "Round opening at the top", path: "M250 220 A225 65 0 1 0 700 220 A225 65 0 1 0 250 220" },
        { id: "mug-handle", name: "Large curved handle", path: "M700 300 C920 250 920 540 675 520" },
        { id: "mug-body", name: "Tall cup body", path: "M250 220 L290 590 Q475 640 660 590 L700 220" }
      ]
    }
  };

  const el = (id) => document.getElementById(id);
  const svg = el("object-preview");
  const art = el("object-art");
  const overlays = el("feature-overlays");
  const activeStroke = el("active-stroke");
  let current = "";
  let customImage = null;
  let customName = "";
  let customOutlineColor = RED;
  let features = [];
  let drawing = false;
  let points = [];
  let keyboardPoint = { x: 500, y: 350 };
  let visible = new Set();
  let generatedOverlayGroups = null;
  let generatedZipJobId = "";

  function contrastColor() {
    if (customImage) return ALT;
    return current === "shell" ? RED : RED;
  }
  function setPreviewStatus(message) { el("preview-status").textContent = message; }

  let generationBusy = false;
  function updateGenerateButtonState() {
    const button = el("generate-stimuli");
    const item = objects[current];
    const approved = Boolean(item && item.approved === true && !current.startsWith("generated-"));
    button.disabled = generationBusy || !approved;
    button.title = generationBusy ? "Generation is in progress."
      : !current ? "Choose an approved dictionary object before generating images."
      : !approved ? "This item requires educator approval before generation."
      : "Generate the approved object's feature images and download the ZIP.";
  }

  function renderFeatureList() {
    const list = el("feature-list");
    list.replaceChildren();
    features.forEach((feature, index) => {
      const li = document.createElement("li");
      const button = document.createElement("button");
      button.type = "button";
      button.className = "feature-choice";
      button.setAttribute("aria-pressed", String(visible.has(feature.id)));
      const dot = document.createElement("span");
      dot.className = "feature-dot";
      dot.style.borderColor = feature.color || contrastColor();
      dot.setAttribute("aria-hidden", "true");
      const text = document.createElement("span");
      text.textContent = feature.name;
      button.append(dot, text);
      button.addEventListener("click", () => {
        if (visible.has(feature.id)) visible.delete(feature.id);
        else visible.add(feature.id);
        renderOverlays();
        renderFeatureList();
        setPreviewStatus(feature.name + (visible.has(feature.id) ? " highlighted." : " outline hidden."));
      });
      li.append(button);
      list.append(li);
    });
    if (!features.length) {
      const li = document.createElement("li");
      li.textContent = "No feature outlines yet. Add one using the drawing tool.";
      list.append(li);
    }
  }

  function renderOverlays() {
    if (generatedOverlayGroups) {
      generatedOverlayGroups.forEach((group, featureId) => {
        group.setAttribute("visibility", visible.has(featureId) ? "visible" : "hidden");
      });
    } else {
      overlays.replaceChildren();
      features.forEach((feature) => {
        if (!visible.has(feature.id)) return;
        const path = document.createElementNS(NS, "path");
        path.setAttribute("d", feature.path);
        path.setAttribute("class", "feature-path");
        path.setAttribute("stroke", feature.color || contrastColor());
        path.setAttribute("aria-label", feature.name);
        overlays.append(path);
      });
    }
    const shown = features.filter(f => visible.has(f.id)).map(f => f.name);
    el("svg-title").textContent = (customName || objects[current].name) + (shown.length ? " with highlighted salient features" : " — original object");
    el("svg-desc").textContent = shown.join(", ") || "Complete object with no feature outlines.";
  }

  function loadObject(key) {
    current = key;
    customImage = null;
    customName = "";
    const item = objects[key];
    features = item.features.map(f => ({ ...f }));
    generatedOverlayGroups = null;
    overlays.replaceChildren();
    if (item.generatedSvg) {
      const parsed = new DOMParser().parseFromString(item.generatedSvg, "image/svg+xml");
      const sourceArt = parsed.querySelector("#object-art");
      const sourceOverlays = parsed.querySelector("#feature-overlays");
      if (parsed.querySelector("parsererror") || !sourceArt || !sourceOverlays) {
        setPreviewStatus("The generated SVG preview could not be parsed.");
        return;
      }
      art.replaceChildren(...[...sourceArt.childNodes].map(node => document.importNode(node, true)));
      const groups = [...sourceOverlays.querySelectorAll("[data-feature-id]")];
      groups.forEach(group => overlays.append(document.importNode(group, true)));
      generatedOverlayGroups = new Map([...overlays.querySelectorAll("[data-feature-id]")].map(group => [group.getAttribute("data-feature-id"), group]));
      visible = new Set();
    } else {
      visible = new Set(features.map(f => f.id));
      art.innerHTML = item.art || "";
    }
    const oldImage = art.querySelector("image");
    if (oldImage) oldImage.remove();
    el("preview-title").textContent = item.name;
    updateGenerateButtonState();
    el("teaching-note").textContent = item.note;
    el("object-select").value = key;
    el("image-upload").value = "";
    svg.setAttribute("viewBox", "0 0 1000 700");
    renderFeatureList();
    renderOverlays();
    setPreviewStatus(item.generatedSvg
      ? "Showing the complete " + item.name.toLowerCase() + " with all feature traces hidden. Select features to reveal their outlines."
      : "Showing " + item.name.toLowerCase() + " and " + features.length + " salient visual features.");
  }

  function svgPoint(event) {
    const p = svg.createSVGPoint();
    p.x = event.clientX; p.y = event.clientY;
    return p.matrixTransform(svg.getScreenCTM().inverse());
  }
  function updateActiveStroke() {
    activeStroke.setAttribute("d", points.map((p, i) => (i ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1)).join(" "));
  }

  function finishDrawing() {
    if (!drawing) return;
    drawing = false;
    svg.classList.remove("drawing");
    el("draw-toggle").setAttribute("aria-pressed", "false");
    el("draw-toggle").textContent = "Start drawing";
    el("finish-draw").disabled = true;
    const name = el("feature-name").value.trim() || "Custom visual feature";
    if (points.length >= 2) {
      const path = points.map((p, i) => (i ? "L" : "M") + p.x.toFixed(1) + " " + p.y.toFixed(1)).join(" ");
      const feature = { id: "custom-" + Date.now(), name, path, color: contrastColor() };
      features.push(feature);
      visible.add(feature.id);
      renderFeatureList();
      renderOverlays();
      setPreviewStatus(name + " added to the feature list.");
      el("feature-name").value = "";
    } else {
      setPreviewStatus("The outline was too short. Start again and draw a longer line.");
    }
    points = [];
    activeStroke.setAttribute("d", "");
    el("draw-help").textContent = "Drawing is off. Select Start drawing to trace another feature.";
  }

  svg.addEventListener("keydown", (event) => {
    if (!drawing) return;
    const step = event.shiftKey ? 20 : 6;
    const moves = {
      ArrowLeft: [-step, 0], ArrowRight: [step, 0],
      ArrowUp: [0, -step], ArrowDown: [0, step]
    };
    if (moves[event.key]) {
      event.preventDefault();
      if (!points.length) points.push({ ...keyboardPoint });
      keyboardPoint = {
        x: Math.max(0, Math.min(1000, keyboardPoint.x + moves[event.key][0])),
        y: Math.max(0, Math.min(700, keyboardPoint.y + moves[event.key][1]))
      };
      points.push({ ...keyboardPoint });
      updateActiveStroke();
      el("draw-help").textContent = "Keyboard trace point " + Math.round(keyboardPoint.x) + ", " + Math.round(keyboardPoint.y) + ". Use arrow keys to continue; Enter finishes; Escape cancels.";
      return;
    }
    if (event.key === "Enter" || event.key === " ") {
      event.preventDefault();
      if (points.length >= 2) finishDrawing();
      else { points.push({ ...keyboardPoint }); updateActiveStroke(); }
    }
    if (event.key === "Escape") {
      event.preventDefault();
      el("draw-toggle").click();
    }
  });

  svg.addEventListener("pointerdown", (event) => {
    if (!drawing) return;
    event.preventDefault();
    svg.setPointerCapture(event.pointerId);
    points = [svgPoint(event)];
    updateActiveStroke();
  });
  svg.addEventListener("pointermove", (event) => {
    if (!drawing || !points.length || !svg.hasPointerCapture(event.pointerId)) return;
    const p = svgPoint(event);
    const last = points[points.length - 1];
    if (Math.hypot(p.x - last.x, p.y - last.y) > 3) points.push(p);
    updateActiveStroke();
  });
  svg.addEventListener("pointerup", () => {
    if (drawing && points.length) finishDrawing();
  });
  svg.addEventListener("pointercancel", finishDrawing);


  // Import prompt-generated stimuli as editable candidates. The educator still
  // supplies the image and traces outlines; text suggestions are never treated
  // as verified image coordinates.
  el("stimuli-upload").addEventListener("change", (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    const reader = new FileReader();
    reader.onload = () => {
      try {
        const payload = JSON.parse(String(reader.result));
        const rows = Array.isArray(payload.stimuli) ? payload.stimuli : [];
        if (!rows.length) throw new Error("The JSON must contain a non-empty stimuli array.");
        let imported = 0;
        rows.forEach((row) => {
          const name = String(row.object_name || "").trim();
          const candidates = Array.isArray(row.visual_features) ? row.visual_features : [];
          const valid = candidates.filter(f => f && f.visual_only === true && String(f.label || "").trim());
          if (!name || valid.length < 2 || valid.length > 3) return;
          const id = String(row.id || name.toLowerCase().replace(/[^a-z0-9]+/g, "-")).replace(/[^a-z0-9-]/g, "");
          if (!id) return;
          const key = "generated-" + id;
          objects[key] = {
            name,
            note: "AI-generated candidate features. Educator review is required. Upload a matching image, verify each detail is visible and useful for this learner, then trace the feature outlines.",
            art: "",
            features: valid.map((f, index) => ({
              id: key + "-feature-" + (index + 1),
              name: String(f.label).trim(),
              path: ""
            }))
          };
          let option = el("object-select").querySelector('option[value="' + key + '"]');
          if (!option) {
            option = document.createElement("option");
            option.value = key;
            el("object-select").append(option);
          }
          option.textContent = name + " (review)";
          imported++;
        });
        if (!imported) throw new Error("No valid stimuli found. Each item needs an object_name and 2–3 visual_features with visual_only: true.");
        const first = Object.keys(objects).filter(key => key.startsWith("generated-")).slice(-imported)[0];
        loadObject(first);
        setPreviewStatus(imported + " candidate object(s) imported. Review descriptions, upload the matching image, and trace each outline before use.");
      } catch (error) {
        setPreviewStatus("Could not import stimuli JSON: " + error.message);
      }
    };
    reader.readAsText(file);
  });


  el("object-select").addEventListener("change", (event) => { if (event.target.value) loadObject(event.target.value); });

  // Search the local FTS5 index across approved and review-only records.
  el("search-dictionary").addEventListener("click", async () => {
    const status=el("dictionary-status");
    try {
      const response=await fetch("/api/dictionary/search?q="+encodeURIComponent(el("dictionary-search").value.trim()));
      const result=await response.json();
      if(!response.ok) throw new Error(result.error || "Dictionary search failed.");
      const select=el("object-select"); select.replaceChildren();
      (result.items||[]).forEach(item=>{
        const option=document.createElement("option"); option.value=item.id;
        option.textContent=item.label+(item.approved?"":" (review required)"); select.append(option);
        const existing=objects[item.id]||{};
        objects[item.id]={name:item.label,note:item.approved?"Educator-approved dictionary entry.":"Review-only candidate. Check descriptions against the actual image before instruction.",
          art:existing.art||"",approved:item.approved,features:(item.visual_features||[]).map(f=>({id:f.id,name:f.label,path:""}))};
      });
      if(result.items&&result.items.length) loadObject(result.items[0].id);
      status.textContent=(result.items||[]).length+" matching item(s). Candidate entries require educator review.";
    } catch(error){status.textContent=error.message;}
  });

  const addDialog=el("add-item-dialog");
  el("open-add-item").addEventListener("click",()=>addDialog.showModal());
  el("cancel-add-item").addEventListener("click",()=>addDialog.close());
  el("add-item-form").addEventListener("submit",async event=>{
    event.preventDefault();
    const status=el("dictionary-status");
    const payload={
      label:el("new-item-label").value.trim(),category:el("new-item-category").value.trim(),
      description:el("new-item-description").value.trim(),source_note:el("new-item-source").value.trim(),
      features:el("new-item-features").value.split(String.fromCharCode(10)).map(x=>x.trim()).filter(Boolean)
    };
    try{
      const response=await fetch("/api/dictionary/items",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
      const result=await response.json(); if(!response.ok) throw new Error(result.error||"Could not save item.");
      const item=result.item;
      objects[item.id]={name:item.label,note:"Newly submitted candidate. Educator review is required before generation.",art:"",approved:false,
        features:item.visual_features.map(f=>({id:f.id,name:f.label,path:""}))};
      const option=document.createElement("option"); option.value=item.id; option.textContent=item.label+" (review required)";
      el("object-select").prepend(option); el("object-select").value=item.id; loadObject(item.id);
      event.currentTarget.reset(); addDialog.close();
      status.textContent="Saved "+item.label+" as a review-only candidate. It is searchable but not generation-approved.";
    }catch(error){status.textContent=error.message;}
  });

  // Educator review workflow. The server is authoritative for every approval rule.
  const reviewDialog = el("review-items-dialog");
  let reviewQueue = [];
  let activeReviewItem = null;

  function renderReviewFeatures(featureRecords) {
    const container = el("review-feature-list");
    container.replaceChildren();
    featureRecords.forEach((feature, index) => {
      const card = document.createElement("fieldset");
      card.className = "review-feature-card";
      const legend = document.createElement("legend");
      legend.textContent = "Feature " + (index + 1);
      const nameLabel = document.createElement("label");
      nameLabel.textContent = "Feature name";
      const name = document.createElement("input");
      name.type = "text"; name.maxLength = 120; name.required = true;
      name.id = "review-feature-" + index + "-name"; nameLabel.htmlFor = name.id;
      name.className = "review-feature-name"; name.value = feature.label || "";
      const descriptionLabel = document.createElement("label");
      descriptionLabel.textContent = "Observable visual description";
      const description = document.createElement("textarea");
      description.rows = 2; description.maxLength = 600; description.required = true;
      description.id = "review-feature-" + index + "-description"; descriptionLabel.htmlFor = description.id;
      description.className = "review-feature-description"; description.value = feature.description || feature.label || "";
      const visualLabel = document.createElement("label");
      visualLabel.className = "review-visual-label";
      const visual = document.createElement("input");
      visual.type = "checkbox"; visual.id = "review-feature-" + index + "-visual"; visual.className = "review-feature-visual";
      visual.checked = feature.visual_only === true;
      visualLabel.htmlFor = visual.id;
      visualLabel.append(visual, document.createTextNode(" This feature is visual-only"));
      const decisionLabel = document.createElement("label");
      decisionLabel.textContent = "Educator decision";
      const decision = document.createElement("select");
      decision.id = "review-feature-" + index + "-decision"; decisionLabel.htmlFor = decision.id;
      decision.className = "review-feature-decision";
      [["pending","Pending"],["approved","Approve"],["rejected","Reject"]].forEach(([value,text])=>{
        const option=document.createElement("option"); option.value=value; option.textContent=text; decision.append(option);
      });
      decision.value = ["pending","approved","rejected"].includes(feature.review_status) ? feature.review_status : "pending";
      card.dataset.featureId = feature.id || "";
      card.append(legend,nameLabel,name,descriptionLabel,description,visualLabel,decisionLabel,decision);
      container.append(card);
    });
  }

  function showReviewItem(item) {
    activeReviewItem = item || null;
    const fields = ["review-item-label","review-item-category","review-item-description","review-item-source"];
    if (!item) {
      fields.forEach(id=>{el(id).value="";});
      el("review-feature-list").replaceChildren();
      return;
    }
    el("review-item-label").value = item.label || "";
    el("review-item-category").value = item.category || "";
    el("review-item-description").value = item.description || "";
    el("review-item-source").value = item.source_note || "";
    renderReviewFeatures(item.visual_features || []);
  }

  function renderReviewQueueOptions(selectedId) {
    const select=el("review-item-select");
    const query=el("review-queue-search").value.trim().toLocaleLowerCase();
    const matches=reviewQueue.filter(item=>{
      const text=[item.label,item.category,item.description,...(item.aliases||[]),
        ...(item.visual_features||[]).flatMap(feature=>[feature.label,feature.description])]
        .join(" ").toLocaleLowerCase();
      return !query || text.includes(query);
    });
    select.replaceChildren();
    matches.forEach(item=>{
      const option=document.createElement("option"); option.value=item.id;
      option.textContent=item.label+" · "+(item.visual_features||[]).length+" feature(s)";
      select.append(option);
    });
    if(!matches.length) {
      const option=document.createElement("option"); option.value=""; option.textContent="No candidates match this filter";
      select.append(option); return;
    }
    select.value=matches.some(item=>item.id===selectedId)?selectedId:matches[0].id;
  }

  async function loadReviewQueue(selectedId) {
    const status = el("review-queue-status");
    status.textContent = "Loading candidates awaiting review…";
    try {
      const response = await fetch("/api/dictionary/review");
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Could not load review candidates.");
      reviewQueue = result.items || [];
      if (!reviewQueue.length) {
        showReviewItem(null);
        renderReviewQueueOptions("");
        status.textContent="There are no candidates awaiting review.";
        return;
      }
      const next = reviewQueue.find(item=>item.id===selectedId) || reviewQueue[0];
      renderReviewQueueOptions(next.id);
      showReviewItem(reviewQueue.find(item=>item.id===el("review-item-select").value));
      status.textContent=reviewQueue.length+" candidate(s) awaiting educator review.";
    } catch(error) {
      status.textContent=error.message;
    }
  }

  el("open-review-items").addEventListener("click", async ()=>{
    reviewDialog.showModal();
    await loadReviewQueue();
  });
  el("close-review-items").addEventListener("click",()=>reviewDialog.close());
  el("review-queue-search").addEventListener("input",()=>{
    const selected=el("review-item-select").value;
    renderReviewQueueOptions(selected);
    showReviewItem(reviewQueue.find(item=>item.id===el("review-item-select").value));
  });
  el("review-item-select").addEventListener("change",()=>{
    showReviewItem(reviewQueue.find(item=>item.id===el("review-item-select").value));
  });
  el("add-review-feature").addEventListener("click",()=>{
    const features = [...el("review-feature-list").querySelectorAll(".review-feature-card")].map(card=>({
      id:card.dataset.featureId,
      label:card.querySelector(".review-feature-name").value,
      description:card.querySelector(".review-feature-description").value,
      visual_only:card.querySelector(".review-feature-visual").checked,
      review_status:card.querySelector(".review-feature-decision").value
    }));
    features.push({id:"",label:"",description:"",visual_only:false,review_status:"pending"});
    renderReviewFeatures(features);
  });

  el("review-items-form").addEventListener("submit",async event=>{
    event.preventDefault();
    if (!activeReviewItem) return;
    const action=event.submitter?.dataset.reviewAction || "save";
    if (action==="reject" && !window.confirm("Reject this dictionary item? It will remain stored but will leave the pending review queue.")) return;
    const features=[...el("review-feature-list").querySelectorAll(".review-feature-card")].map(card=>({
      id:card.dataset.featureId,
      label:card.querySelector(".review-feature-name").value.trim(),
      description:card.querySelector(".review-feature-description").value.trim(),
      visual_only:card.querySelector(".review-feature-visual").checked,
      decision:card.querySelector(".review-feature-decision").value
    }));
    const payload={
      item_id:activeReviewItem.id,action,
      label:el("review-item-label").value.trim(),
      category:el("review-item-category").value.trim(),
      description:el("review-item-description").value.trim(),
      source_note:el("review-item-source").value.trim(),
      features
    };
    const status=el("review-queue-status");
    const submitButtons=[...el("review-items-form").querySelectorAll('button[type="submit"]')];
    submitButtons.forEach(button=>button.disabled=true);
    status.textContent=action==="approve"?"Validating educator approval…":"Saving review decision…";
    try {
      const response=await fetch("/api/dictionary/review",{
        method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)
      });
      const result=await response.json();
      if(!response.ok) throw new Error(result.error || "Could not save review decision.");
      if(action==="save") {
        status.textContent="Review edits saved. This item is still excluded from image generation.";
        await loadReviewQueue(result.item.id);
      } else {
        status.textContent=action==="approve"
          ?"Approved "+result.item.label+" for generation."
          :"Rejected "+result.item.label+". The record remains in the local dictionary.";
        await loadReviewQueue();
        // Refresh the selector and ensure the approved item is now generation eligible.
        await refreshDictionaryAfterReview();
      }
    } catch(error) {
      status.textContent=error.message;
    } finally {
      submitButtons.forEach(button=>button.disabled=false);
    }
  });

  async function refreshDictionaryAfterReview() {
    try {
      const response=await fetch("/api/dictionary");
      const dictionary=await response.json();
      if(!response.ok) return;
      const select=el("object-select");
      select.replaceChildren();
      (dictionary.items||[]).forEach(item=>{
        const option=document.createElement("option"); option.value=item.id;
        option.textContent=item.label+(item.approved?"":" (review required)");
        select.append(option);
        const existing=objects[item.id]||{};
        objects[item.id]={
          name:item.label,
          note:item.approved?"Educator-approved dictionary entry.":"Review-only candidate.",
          art:existing.art||"",approved:Boolean(item.approved),
          features:(item.visual_features||[]).filter(f=>item.approved?f.approved_for_generation:true)
            .map(f=>({id:f.id,name:f.label,path:""}))
        };
      });
      if(current && objects[current]) select.value=current;
      if(objects[current]) loadObject(current);
    } catch (_) {}
  }

  el("export-dictionary").addEventListener("click",()=>{
    const link=document.createElement("a"); link.href="/api/dictionary/export";
    link.download="salient_features_dictionary.json"; document.body.append(link); link.click(); link.remove();
  });
  el("import-dictionary").addEventListener("change",async event=>{
    const file=event.target.files&&event.target.files[0]; if(!file)return;
    try{
      const payload=JSON.parse(await file.text());
      const response=await fetch("/api/dictionary/import",{method:"POST",headers:{"Content-Type":"application/json"},body:JSON.stringify(payload)});
      const result=await response.json(); if(!response.ok)throw new Error(result.error||"Import failed.");
      el("dictionary-status").textContent="Imported "+result.added+" new item(s); preserved "+result.existing_preserved+" existing record(s). Reloading.";
      window.location.reload();
    }catch(error){el("dictionary-status").textContent="Import failed: "+error.message;}
    finally{event.target.value="";}
  });

  el("draw-toggle").addEventListener("click", () => {
    drawing = !drawing;
    svg.classList.toggle("drawing", drawing);
    if (drawing) {
      keyboardPoint = { x: 500, y: 350 };
      points = [{ ...keyboardPoint }];
      updateActiveStroke();
      svg.focus();
    }
    el("draw-toggle").setAttribute("aria-pressed", String(drawing));
    el("draw-toggle").textContent = drawing ? "Cancel drawing" : "Start drawing";
    el("finish-draw").disabled = !drawing;
    el("draw-help").textContent = drawing ? "Draw a line around or through the important visual detail. Release the pointer to finish." : "Drawing is off.";
    if (!drawing) { points = []; activeStroke.setAttribute("d", ""); }
  });
  el("finish-draw").addEventListener("click", finishDrawing);
  el("show-all").addEventListener("click", () => { visible = new Set(features.map(f => f.id)); renderOverlays(); renderFeatureList(); setPreviewStatus("All feature outlines are visible."); });
  el("hide-all").addEventListener("click", () => { visible.clear(); renderOverlays(); renderFeatureList(); setPreviewStatus("All feature outlines are hidden."); });

  el("image-upload").addEventListener("change", (event) => {
    const file = event.target.files && event.target.files[0];
    if (!file) return;
    if (!file.type.startsWith("image/")) { setPreviewStatus("Please choose a supported image file."); return; }
    const reader = new FileReader();
    reader.onload = () => {
      const image = new Image();
      image.onload = () => {
        customImage = reader.result;
        customName = file.name.replace(/\.[^.]+$/, "") || "Uploaded object";
        const maxW = 1000, maxH = 700, scale = Math.min(maxW / image.naturalWidth, maxH / image.naturalHeight);
        const w = Math.round(image.naturalWidth * scale), h = Math.round(image.naturalHeight * scale);
        const x = Math.round((maxW - w) / 2), y = Math.round((maxH - h) / 2);
        art.replaceChildren();
        const imageNode = document.createElementNS(NS, "image");
        imageNode.setAttribute("href", customImage);
        imageNode.setAttribute("x", x); imageNode.setAttribute("y", y);
        imageNode.setAttribute("width", w); imageNode.setAttribute("height", h);
        imageNode.setAttribute("preserveAspectRatio", "none");
        art.append(imageNode);
        features = [];
        visible.clear();
        el("preview-title").textContent = customName;
        el("teaching-note").textContent = "Identify two or three consistent visual details that distinguish this object. Trace each detail and give it a short, concrete visual description.";
        renderFeatureList(); renderOverlays();
        setPreviewStatus("Uploaded " + customName + ". Add individualized salient feature outlines.");
      };
      image.src = reader.result;
    };
    reader.readAsDataURL(file);
  });

  function downloadPng(includeOutlines, filename) {
    const clone = svg.cloneNode(true);
    clone.setAttribute("xmlns", NS);
    clone.setAttribute("width", "2000");
    clone.setAttribute("height", "1400");
    clone.querySelector("#active-stroke")?.remove();
    if (!includeOutlines) clone.querySelector("#feature-overlays")?.remove();
    clone.querySelectorAll(".feature-path").forEach(path => {
      if (!includeOutlines) path.remove();
    });
    const source = new XMLSerializer().serializeToString(clone);
    const blob = new Blob([source], { type: "image/svg+xml;charset=utf-8" });
    const url = URL.createObjectURL(blob);
    const image = new Image();
    image.onload = () => {
      const canvas = document.createElement("canvas");
      canvas.width = 2000; canvas.height = 1400;
      const ctx = canvas.getContext("2d");
      ctx.fillStyle = "#000000";
      ctx.fillRect(0, 0, canvas.width, canvas.height);
      ctx.drawImage(image, 0, 0, canvas.width, canvas.height);
      URL.revokeObjectURL(url);
      canvas.toBlob((png) => {
        if (!png) { setPreviewStatus("PNG export failed. Please try again."); return; }
        const link = document.createElement("a");
        const pngUrl = URL.createObjectURL(png);
        link.href = pngUrl; link.download = filename;
        document.body.append(link); link.click(); link.remove();
        URL.revokeObjectURL(pngUrl);
        setPreviewStatus("Downloaded " + filename + ".");
      }, "image/png");
    };
    image.onerror = () => { URL.revokeObjectURL(url); setPreviewStatus("Could not render the image for export."); };
    image.src = url;
  }
  el("download-image").addEventListener("click", () => downloadPng(true, "salient-features-" + (customName || current) + ".png"));
  el("download-original").addEventListener("click", () => downloadPng(false, "object-preview-" + (customName || current) + ".png"));


  // Provider configuration is fetched from the local server. Secret API keys
  // are never returned to this browser.
  async function initializeGeneration() {
    const status = el("provider-status");
    try {
      const [configResponse, dictionaryResponse] = await Promise.all([
        fetch("/api/config"),
        fetch("/api/dictionary")
      ]);
      if (!configResponse.ok || !dictionaryResponse.ok) throw new Error("Could not read local provider configuration or dictionary.");
      const config = await configResponse.json();
      const dictionary = await dictionaryResponse.json();
      (dictionary.items || dictionary.entries || []).forEach((entry) => {
        const existing = objects[entry.id] || {};
        const paths = new Map((existing.features || []).map(feature => [feature.id, feature.path]));
        objects[entry.id] = {
          name: entry.label,
          note: existing.note || (entry.approved ? "Educator-approved dictionary entry." : "Review-only candidate. Check descriptions against the actual image before instruction."),
          art: existing.art || "",
          approved: Boolean(entry.approved),
          features: (entry.visual_features || []).map(feature => ({
            id: feature.id,
            name: feature.label,
            path: paths.get(feature.id) || ""
          }))
        };
        if (!el("object-select").querySelector('option[value="' + entry.id + '"]')) {
          const option = document.createElement("option");
          option.value = entry.id;
          option.textContent = entry.label;
          el("object-select").append(option);
        }
      });
      const select = el("ai-provider");
      if (config.default_provider && [...select.options].some(option => option.value === config.default_provider)) {
        select.value = config.default_provider;
      }
      const providers = config.providers || {};
      function describeProvider() {
        const provider = providers[select.value];
        if (!provider || !provider.configured) {
          status.textContent = select.value === "ollama"
            ? "Ollama is not responding yet; start Ollama locally and check OLLAMA_BASE_URL."
            : "Not configured. Add the matching API key to .env, then restart the app.";
          return;
        }
        status.textContent = "Configured · " + provider.model + (select.value === "ollama" ? " · local endpoint" : " · API key stored locally");
      }
      select.addEventListener("change", describeProvider);
      describeProvider();
      updateGenerateButtonState();
    } catch (error) {
      status.textContent = error.message;
    }
  }

  function appendGenerationEvent(event) {
    const list = el("llm-activity-log");
    const item = document.createElement("li");
    item.className = "activity-event";
    const heading = document.createElement("strong");
    const detail = document.createElement("span");
    const providerName = ({chatgpt:"OpenAI",openrouter:"OpenRouter",claude:"Claude",gemini:"Gemini",ollama:"Ollama"})[event.provider] || event.provider || "Provider";
    if (event.type === "request_started") {
      item.classList.add("event-pending");
      heading.textContent = "Request initiated";
      detail.textContent = providerName + " · " + event.model + " · " + event.feature_label + " · " + event.prompt_chars.toLocaleString() + " prompt characters";
      const promptDetails = document.createElement("details");
      const summary = document.createElement("summary");
      summary.textContent = "View exact prompt sent";
      const prompt = document.createElement("pre");
      prompt.textContent = event.prompt || "";
      promptDetails.append(summary, prompt);
      item.append(heading, detail, promptDetails);
      el("llm-activity-status").textContent = providerName + " is processing the prompt with " + event.model + " · waiting for the model response…";
      el("llm-activity-status").classList.add("is-processing");
    } else if (event.type === "response_received") {
      item.classList.add("event-success");
      heading.textContent = "Provider response received";
      detail.textContent = providerName + " · " + event.model + " · " + event.feature_label + " · " + event.response_chars.toLocaleString() + " response characters";
      item.append(heading, detail);
      el("llm-activity-status").textContent = providerName + " returned a response · validating the generated SVG…";
      el("llm-activity-status").classList.remove("is-processing");
    } else if (event.type === "request_failed") {
      item.classList.add("event-error");
      heading.textContent = "Provider request failed";
      detail.textContent = providerName + " · " + event.model + " · " + event.feature_label + " · " + event.error;
      item.append(heading, detail);
      el("llm-activity-status").textContent = providerName + " request failed for " + event.feature_label + ".";
      el("llm-activity-status").classList.remove("is-processing");
    } else if (event.type === "preview_ready") {
      item.classList.add("event-success");
      heading.textContent = "Whole-object preview ready";
      detail.textContent = "The complete object is displayed with every feature trace hidden.";
      item.append(heading, detail);
      el("llm-activity-status").textContent = "The complete object is now available in the preview. Feature traces are being prepared for the ZIP.";
      el("llm-activity-status").classList.remove("is-processing");
    } else if (event.type === "variant_complete") {
      item.classList.add("event-success");
      heading.textContent = "Feature image prepared";
      detail.textContent = event.feature_label + " · SVG and PNG created";
      item.append(heading, detail);
      el("llm-activity-status").textContent = event.feature_label + " image files prepared.";
      el("llm-activity-status").classList.remove("is-processing");
    } else {
      heading.textContent = "Generation update";
      detail.textContent = event.type || "Update";
      item.append(heading, detail);
    }
    list.append(item);
    item.scrollIntoView({block:"nearest"});
  }

  async function loadGeneratedPreview(jobId, objectId) {
    const response = await fetch("/api/generate/preview?job_id=" + encodeURIComponent(jobId));
    const preview = await response.json();
    if (!response.ok) throw new Error(preview.error || "The generated object preview could not be loaded.");
    objects[objectId].generatedSvg = preview.svg;
    objects[objectId].features = objects[objectId].features.map(feature => ({...feature, path: ""}));
    loadObject(objectId);
    setPreviewStatus("Generated " + objects[objectId].name + ". The complete unoutlined object is displayed while feature files finish preparing.");
  }

  async function monitorGenerationJob(jobId, onPreviewReady) {
    let lastSequence = 0;
    while (true) {
      const response = await fetch("/api/generate/status?job_id=" + encodeURIComponent(jobId) + "&after=" + lastSequence);
      const result = await response.json();
      if (!response.ok) throw new Error(result.error || "Could not read generation status.");
      for (const event of (result.events || []).filter(event => event.sequence > lastSequence)) {
        appendGenerationEvent(event);
        lastSequence = Math.max(lastSequence, event.sequence);
        if (event.type === "preview_ready" && onPreviewReady) await onPreviewReady();
      }
      if (result.state === "failed") throw new Error(result.error || "The provider request failed.");
      if (result.state === "complete") return result;
      await new Promise(resolve => window.setTimeout(resolve, 700));
    }
  }

  el("generate-stimuli").addEventListener("click", async () => {
    const button = el("generate-stimuli");
    const provider = el("ai-provider").value;
    const objectId = current;
    if (!objects[objectId] || objectId.startsWith("generated-") || objects[objectId].approved !== true) {
      setPreviewStatus("This item is a review-only candidate. Educator approval is required before image generation.");
      return;
    }
    generationBusy = true;
    updateGenerateButtonState();
    button.textContent = "Generating complete object…";
    el("download-generation-zip").disabled = true;
    generatedZipJobId = "";
    el("llm-activity-log").replaceChildren();
    el("llm-activity-status").textContent = "Queued · preparing one complete object illustration and its separate feature traces.";
    el("llm-activity-status").classList.remove("is-processing");
    setPreviewStatus("Generating the complete " + objects[objectId].name.toLowerCase() + " and tracing its features.");
    try {
      const response = await fetch("/api/generate", {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ object_id: objectId, provider })
      });
      const started = await response.json();
      if (!response.ok) throw new Error(started.error || "Could not start image generation.");
      el("llm-activity-status").textContent = "Generation job " + started.job_id.slice(0, 8) + " · waiting for the complete object illustration…";
      const result = await monitorGenerationJob(started.job_id, () => loadGeneratedPreview(started.job_id, objectId));
      generatedZipJobId = started.job_id;
      el("download-generation-zip").disabled = false;
      el("llm-activity-status").textContent = "Complete · the whole object is now in the preview. Select individual features to reveal their traces; download the ZIP whenever you are ready.";
      el("llm-activity-status").classList.remove("is-processing");
      setPreviewStatus("Generated " + objects[objectId].name + ". The unoutlined object is displayed; feature traces are available to toggle.");
    } catch (error) {
      el("llm-activity-status").textContent = "Generation failed · " + error.message;
      el("llm-activity-status").classList.remove("is-processing");
      setPreviewStatus("Generation error: " + error.message);
    } finally {
      generationBusy = false;
      button.textContent = "Generate object and feature traces";
      updateGenerateButtonState();
    }
  });

  el("download-generation-zip").addEventListener("click", () => {
    if (!generatedZipJobId) return;
    window.location.assign("/api/generate/download?job_id=" + encodeURIComponent(generatedZipJobId));
  });

  initializeGeneration();
})();
