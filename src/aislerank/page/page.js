// The page asks the server and puts the answer on two shelves. All sorting happens on the server.
const NAMES = {
  keyword: ["🔤 Keyword search", "It looks for the same words."],
  meaning: ["🧠 Semantic search", "It looks for a similar meaning. Other people trained it."],
  trained: ["🎓 Semantic search, trained here", "It looks for a similar meaning. It learned from 12,000 judged searches."],
};
const IDEAS = ["sunglasses without nose pads", "gift for a dad who likes fishing", "usb c charger 65w", "warm gloves for kids"];
const $ = (id) => document.getElementById(id);

// Text from a search or a product is only ever text. It can never become a part of the page itself.
function element(tag, text, className = "") {
  const made = document.createElement(tag);
  made.textContent = text;
  made.className = className;
  return made;
}

async function search(words) {
  $("q").value = words;
  $("message").textContent = "Searching...";
  const answer = await fetch("/api/search?" + new URLSearchParams({ q: words })).catch(() => null);
  if (!answer || !answer.ok) {
    $("shelves").replaceChildren();
    $("message").textContent = answer ? "I cannot search for that. Try a few words." : "The server does not answer. Is it still running?";
    return;
  }
  const result = await answer.json();
  $("message").textContent = "";
  $("shelves").replaceChildren(...result.methods.map((method) => {
    const [name, how] = NAMES[method.method];
    const shelf = document.createElement("section");
    const list = document.createElement("ol");
    list.append(...method.products.map((product) => element("li", product.text)));
    const released = method.method === result.released ? " This method is released." : "";
    shelf.append(element("h2", name), element("p", `${how}${released} ${method.ms} ms`, "note"));
    shelf.append(method.products.length ? list : element("p", "Not one product has these words."));
    return shelf;
  }));
  history.replaceState(null, "", "?" + new URLSearchParams({ q: words }));
}

$("form").addEventListener("submit", (event) => { event.preventDefault(); search($("q").value); });
$("ideas").append(...IDEAS.map((idea) => {
  const button = element("button", idea);
  button.type = "button";
  button.addEventListener("click", () => search(idea));
  return button;
}));
// A shared link such as /?q=red+shoes searches by itself.
search(new URLSearchParams(location.search).get("q") || IDEAS[0]);
