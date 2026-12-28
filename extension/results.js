const SERVER = "http://127.0.0.1:8765/detect";
const $ = (id) => document.getElementById(id);

function show(verdict, summary) {
  $("verdict").textContent = verdict;
  $("summary").textContent = summary;
}

async function main() {
  const key = location.hash.slice(1);
  const item = (await browser.storage.session.get(key))[key];
  if (!item) return show("Nothing to show", "This result has expired; run the check again.");
  $("summary").textContent = item.title;
  $("text").textContent = item.text;
  let response;
  try {
    response = await fetch(SERVER, {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ text: item.text }),
    });
  } catch (e) {
    return show("No server", "Start it with: python server.py, then reload this tab.");
  }
  const result = await response.json();
  if (!response.ok) return show("Error", result.error);
  if (result.status !== "assessed") {
    const why = {
      insufficient_text: "At least 50 words of English prose are needed.",
      unsupported_language: "Only English is supported.",
    };
    return show("Not scored", why[result.status] || result.status);
  }
  const share = Math.round(100 * result.weighted_ai_fraction);
  show(result.verdict, `AI share ${share}% of ${result.word_count} words scored: ${item.title}`);
  // Offsets count Unicode code points, not UTF-16 units.
  const chars = Array.from(item.text);
  $("text").replaceChildren(...result.raw_segments.map(({ start, end, label }) => {
    const span = document.createElement("span");
    span.className = label;
    span.textContent = chars.slice(start, end).join("");
    return span;
  }));
}

main();
