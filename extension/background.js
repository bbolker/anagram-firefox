browser.runtime.onInstalled.addListener(() => {
  browser.menus.create({
    id: "anagram",
    title: "Check with Anagram",
    contexts: ["selection", "page"],
  });
});

// Runs in the web page: the selection if there is one, else the main text.
function grabText() {
  const selection = String(window.getSelection());
  if (selection.trim()) return selection;
  const main = document.querySelector("article") || document.querySelector("main");
  return (main || document.body).innerText;
}

async function check(tab, fallback) {
  let text = fallback || "";
  try {
    const [frame] = await browser.scripting.executeScript({
      target: { tabId: tab.id },
      func: grabText,
    });
    if (frame.result) text = frame.result;
  } catch (e) {
    // Scripts can't run on some pages (PDF viewer, about:, addons.mozilla.org).
    console.warn(e);
  }
  const key = crypto.randomUUID();
  await browser.storage.session.set({ [key]: { text, title: tab.title } });
  await browser.tabs.create({ url: `results.html#${key}`, index: tab.index + 1 });
}

browser.menus.onClicked.addListener((info, tab) => check(tab, info.selectionText));
browser.action.onClicked.addListener((tab) => check(tab));
