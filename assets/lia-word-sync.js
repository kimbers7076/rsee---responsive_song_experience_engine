const syncAudio = document.querySelector("audio");
const syncPanel = document.querySelector("#lyrics-content");

function parseSyncLyrics(markdown) {
  const sections = [];
  let current = null;
  for (const line of markdown.replace(/\r/g, "").split("\n")) {
    if (line.startsWith("## ")) {
      current = { heading: line.slice(3), lines: [] };
      sections.push(current);
    } else if (line.trim() && current) {
      current.lines.push(line);
    }
  }
  return sections;
}

function findLatestWord(words, time) {
  let low = 0;
  let high = words.length;
  while (low < high) {
    const middle = (low + high) >>> 1;
    if (words[middle].start <= time) low = middle + 1;
    else high = middle;
  }
  return low - 1;
}

async function startLiaWordSync() {
  try {
    const [lyricsResponse, timingResponse] = await Promise.all([
      fetch(document.body.dataset.lyrics, { cache: "no-cache" }),
      fetch(document.body.dataset.wordTimings, { cache: "no-cache" })
    ]);
    if (!lyricsResponse.ok || !timingResponse.ok) throw new Error("Lyrics or word timing data could not be loaded.");
    const sections = parseSyncLyrics(await lyricsResponse.text());
    const timing = await timingResponse.json();
    const sourceLines = sections.flatMap(section => section.lines);
    if (timing.version !== 1 || timing.lines.length !== sourceLines.length) throw new Error("Word timing data does not match the lyrics.");

    const lines = [];
    let lineIndex = 0;
    for (const section of sections) {
      for (const text of section.lines) {
        const record = timing.lines[lineIndex];
        const tokens = text.split(/\s+/);
        if (record.text !== text || record.words.length !== tokens.length) throw new Error(`Word timing data does not match lyric line ${lineIndex + 1}.`);
        if (record.words.some((word, index) => word.text !== tokens[index])) throw new Error(`Word timing data does not match words on lyric line ${lineIndex + 1}.`);
        lines.push({ section: section.heading, text, tokens, words: record.words, elements: [] });
        lineIndex += 1;
      }
    }
    const sectionLabel = document.createElement("p");
    sectionLabel.className = "lyric-section-label";
    sectionLabel.setAttribute("aria-live", "polite");
    const windowElement = document.createElement("div");
    windowElement.className = "lyrics-window";
    windowElement.setAttribute("aria-label", "Synchronized lyrics, seven-line window");
    windowElement.setAttribute("aria-live", "off");
    syncPanel.replaceChildren(sectionLabel, windowElement);

    for (const [lineNumber, line] of lines.entries()) {
      line.elements = line.tokens.map((token, wordNumber) => {
        const word = document.createElement("span");
        word.className = "lyric-word";
        word.textContent = token;
        line.elements[wordNumber] = word;
        return word;
      });
    }

    const orderedWords = lines.flatMap((line, lineNumber) => line.tokens.map((text, wordNumber) => ({
      text,
      start: line.words[wordNumber].start,
      end: line.words[wordNumber].end,
      lineNumber,
      wordNumber,
      element: line.elements[wordNumber]
    })));
    if (orderedWords.some((word, index) => !Number.isFinite(word.start) || !Number.isFinite(word.end) || word.start < 0 || word.end <= word.start || (index > 0 && word.start <= orderedWords[index - 1].start))) {
      throw new Error("Word timing data has invalid or unordered word intervals.");
    }

    let activeLine = -1;
    let activeElement = null;
    let animationFrame = 0;
    function showWindow(centerLine) {
      const fragment = document.createDocumentFragment();
      for (let offset = -3; offset <= 3; offset += 1) {
        const index = centerLine + offset;
        if (index < 0 || index >= lines.length) {
          const spacer = document.createElement("p");
          spacer.className = "lyric-spacer";
          spacer.setAttribute("aria-hidden", "true");
          fragment.append(spacer);
          continue;
        }
        const line = lines[index];
        const paragraph = document.createElement("p");
        paragraph.className = "lyric-line";
        paragraph.dataset.lineIndex = String(index);
        if (index === centerLine) paragraph.setAttribute("aria-current", "true");
        line.elements.forEach((word, wordNumber) => {
          paragraph.append(word);
          if (wordNumber < line.elements.length - 1) paragraph.append(document.createTextNode(" "));
        });
        fragment.append(paragraph);
      }
      windowElement.replaceChildren(fragment);
      sectionLabel.textContent = lines[centerLine].section;
    }

    function update() {
      const time = syncAudio.currentTime;
      const wordIndex = findLatestWord(orderedWords, time);
      const lineIndex = wordIndex < 0 ? 0 : orderedWords[wordIndex].lineNumber;
      if (lineIndex !== activeLine) {
        activeLine = lineIndex;
        showWindow(activeLine);
      }
      if (wordIndex < 0 || time >= orderedWords[wordIndex].end) {
        activeElement?.removeAttribute("aria-current");
        activeElement = null;
        return;
      }
      const current = orderedWords[wordIndex];
      if (activeElement !== current.element) {
        activeElement?.removeAttribute("aria-current");
        current.element.setAttribute("aria-current", "true");
        activeElement = current.element;
      }
    }

    function frame() {
      update();
      if (!syncAudio.paused && !syncAudio.ended) animationFrame = requestAnimationFrame(frame);
    }
    function updateNow() {
      if (animationFrame) cancelAnimationFrame(animationFrame);
      update();
      if (!syncAudio.paused && !syncAudio.ended) animationFrame = requestAnimationFrame(frame);
    }
    syncAudio.addEventListener("play", updateNow);
    syncAudio.addEventListener("playing", updateNow);
    syncAudio.addEventListener("timeupdate", updateNow);
    syncAudio.addEventListener("seeking", updateNow);
    syncAudio.addEventListener("seeked", updateNow);
    syncAudio.addEventListener("pause", updateNow);
    syncAudio.addEventListener("ended", updateNow);
    syncAudio.addEventListener("emptied", () => { activeLine = -1; activeElement = null; updateNow(); });
    syncPanel.setAttribute("aria-busy", "false");
    update();
  } catch (error) {
    syncPanel.textContent = "Synchronized lyrics are unavailable because the word timing data needs attention.";
    syncPanel.setAttribute("aria-busy", "false");
    console.error(error);
  }
}

startLiaWordSync();
