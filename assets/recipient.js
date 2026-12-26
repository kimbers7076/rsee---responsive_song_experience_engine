const audio = document.querySelector("audio");
const playerStatus = document.querySelector("#player-status");
const lyricsPanel = document.querySelector("#lyrics-content");
const closingMessage = document.querySelector("#closing-message");

if (closingMessage) {
  audio.addEventListener("ended", () => { closingMessage.hidden = false; });
  audio.addEventListener("play", () => { closingMessage.hidden = true; });
}

function parseLyrics(markdown) {
  const sections = [];
  let currentSection = null;

  for (const line of markdown.replace(/\r/g, "").split("\n")) {
    if (line.startsWith("## ")) {
      currentSection = { heading: line.slice(3), lines: [] };
      sections.push(currentSection);
    } else if (line.trim() && currentSection) {
      currentSection.lines.push(line);
    }
  }

  return sections;
}

async function loadLyrics() {
  try {
    const response = await fetch(document.body.dataset.lyrics, { cache: "no-cache" });
    if (!response.ok) throw new Error(`Lyrics could not be loaded (${response.status}).`);
    const sections = parseLyrics(await response.text());
    if (!sections.length) throw new Error("No lyric sections were found.");

    const fragment = document.createDocumentFragment();
    for (const section of sections) {
      const article = document.createElement("section");
      article.className = "lyric-section";
      const heading = document.createElement("h3");
      heading.textContent = section.heading;
      article.append(heading);
      for (const line of section.lines) {
        const paragraph = document.createElement("p");
        paragraph.className = "lyric-line";
        paragraph.textContent = line;
        article.append(paragraph);
      }
      fragment.append(article);
    }
    lyricsPanel.replaceChildren(fragment);
    lyricsPanel.setAttribute("aria-busy", "false");
  } catch (error) {
    lyricsPanel.textContent = "Lyrics are unavailable right now. Playback can still be used.";
    lyricsPanel.setAttribute("aria-busy", "false");
  }
}

audio.addEventListener("loadstart", () => { playerStatus.textContent = "Loading the original recording…"; });
audio.addEventListener("loadedmetadata", () => { playerStatus.textContent = "Ready to listen"; });
audio.addEventListener("waiting", () => { playerStatus.textContent = "Buffering…"; });
audio.addEventListener("playing", () => { playerStatus.textContent = "Playing"; });
audio.addEventListener("pause", () => {
  if (!audio.ended && audio.readyState > 0) playerStatus.textContent = "Paused";
});
audio.addEventListener("ended", () => { playerStatus.textContent = "Finished"; });
audio.addEventListener("error", () => {
  const messages = {
    1: "Audio loading was cancelled.",
    2: "A network error interrupted audio loading.",
    3: "The browser could not decode this recording.",
    4: "This recording is unavailable or unsupported."
  };
  const code = audio.error ? audio.error.code : 0;
  playerStatus.textContent = messages[code] || "The recording could not be loaded.";
  playerStatus.dataset.error = "true";
});

if (!document.body.dataset.wordTimings) loadLyrics();
