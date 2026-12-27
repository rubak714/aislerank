// The sorting game. A shopper typed a search, and the player taps six products in the best order.
// Then the labels appear, together with the reason for the score and the orders of the two machines.
//
// round: which search we are at. order: the products tapped so far. orders: all finished searches.
// closed: true as soon as the order is checked and the labels may be shown.

// Points for each letter: an exact match is worth ten substitutes.
const GAIN = { E: 1, S: 0.1, C: 0.01, I: 0 };
const NAMES = { E: "Exact", S: "Substitute", C: "Complement", I: "Irrelevant" };
const MEANING = {
  E: "Exactly what the shopper asked for: 1 point",
  S: "Not quite right, but useful: 0.1 points",
  C: "Belongs to the product, but is something else: 0.01 points",
  I: "Has nothing to do with the search: 0 points",
};
const $ = (id) => document.getElementById(id);
let round, order, orders, closed;

// Make one piece of the page. The text goes in as plain text, so a strange product name can never
// turn into program code.
function el(tag, className, text) {
  const node = document.createElement(tag);
  if (className) node.className = className;
  if (text !== undefined) node.textContent = text;
  return node;
}

// How much a place counts: 1.00 for the first, 0.63 for the second, 0.50 for the third, and so on.
const worth = (place) => 1 / Math.log2(place + 2);

// The same score as ndcg() in src/aislerank/metrics.py.
function score(item, ids) {
  const label = Object.fromEntries(item.products.map((p) => [p.id, p.label]));
  const sum = (gains) => gains.reduce((total, gain, place) => total + gain * worth(place), 0);
  const gains = ids.map((id) => GAIN[label[id]]);
  const points = sum(gains), best = sum([...gains].sort((a, b) => b - a));
  return { ndcg: points / best, points, best, labels: ids.map((id) => label[id]), missort: label[ids[0]] === "I" };
}

function badge(letter) {
  const node = el("span", `label ${letter}`, NAMES[letter]);
  node.title = MEANING[letter];
  return node;
}

// One sentence that says where the points were won or lost.
function reason({ ndcg, labels }) {
  const exact = labels.indexOf("E") + 1;
  if (ndcg > 0.999) return "This is the best possible order. Nothing to improve.";
  if (exact > 1) {
    return `The first exact product is in place ${exact}, where it counts ${worth(exact - 1).toFixed(2)} times. `
      + "In place 1, it would count fully.";
  }
  return "A good start: an exact product is in front. Some points were lost further down, where a better product "
    + "stands behind a weaker one.";
}

// After checking: the points, the reason, and three rows that show who sorted how.
function explain(item) {
  const mine = score(item, order);
  const box = el("div", "explain");
  box.append(el("h3", "", `Your score: ${mine.ndcg.toFixed(2)} of 1`), el("p", "", reason(mine)));
  const table = el("table"), head = el("tr"), body = el("tbody");
  ["Sorter", "Order, best place first", "Score"].forEach((title) => head.append(el("th", "", title)));
  [["You", order], ["Keyword search", item.keyword], ["Semantic search", item.meaning]].forEach(([name, ids]) => {
    const row = el("tr"), cell = el("td", "letters"), result = score(item, ids);
    result.labels.forEach((letter) => {
      const mark = el("span", `label ${letter}`, letter);
      mark.title = NAMES[letter];
      cell.append(mark);
    });
    row.append(el("td", "", name), cell, el("td", "", result.ndcg.toFixed(2)));
    body.append(row);
  });
  table.append(el("thead"), body);
  table.tHead.append(head);
  const more = el("details");
  more.append(el("summary", "", "How is this calculated?"), el("p", "", "Each product gives points for its label, "
    + "multiplied by the value of its place (1.00, 0.63, 0.50, 0.43, 0.39, 0.36). You got "
    + `${mine.points.toFixed(2)} points. The best possible order gets ${mine.best.toFixed(2)}. `
    + `${mine.points.toFixed(2)} divided by ${mine.best.toFixed(2)} is your score.`));
  box.append(table, more);
  return box;
}

// Paint the current search. This runs again after every tap.
function draw() {
  const item = GAME[round], left = item.products.length - order.length;
  $("count").textContent = `Search ${round + 1} of ${GAME.length}`;
  $("progress").value = round + (closed ? 1 : 0);
  $("query").textContent = `“${item.query}”`;
  $("hint").textContent = closed ? "The labels show how people judged the products."
    : !left ? "All six have a place. Check your order, or undo the last tap."
      : order.length ? `Good. Which one comes next? ${left} left.` : "Tap the product that fits best.";
  $("belt").replaceChildren(...item.products.map((product) => {
    const place = order.indexOf(product.id);
    const button = el("button", place < 0 ? "" : "chosen");
    button.append(el("span", "place", place < 0 ? "" : place + 1), el("span", "", product.text));
    if (closed) button.append(badge(product.label));
    button.disabled = closed || place >= 0;
    button.onclick = () => { order.push(product.id); draw(); };
    const row = el("li");
    row.append(button);
    return row;
  }));
  $("undo").disabled = closed || !order.length;
  $("next").disabled = left > 0;
  $("next").textContent = !closed ? "Check my order" : round + 1 < GAME.length ? "Next search" : "Show my result";
  $("result").replaceChildren(...(closed ? [explain(item)] : []));
}

// The end: average points for everybody, best sorter on top.
function report() {
  $("round").hidden = true;
  $("report").hidden = false;
  const average = (all) => {
    const scores = GAME.map((item, i) => score(item, all[i]));
    return { ndcg: scores.reduce((t, s) => t + s.ndcg, 0) / scores.length, missorts: scores.filter((s) => s.missort).length };
  };
  const sorters = [["You", average(orders)], ["Keyword search", average(GAME.map((g) => g.keyword))],
    ["Semantic search", average(GAME.map((g) => g.meaning))]];
  const beaten = sorters.slice(1).filter(([, s]) => sorters[0][1].ndcg > s.ndcg).length;
  // Losing is allowed. Being boring about it is not.
  $("verdict").textContent = ["Both machines win this time. They also never need a coffee, which is hardly fair.",
    "One machine beaten, one to go.", "Both machines beaten. Please tell them gently."][beaten];
  $("rows").replaceChildren(...sorters.sort((a, b) => b[1].ndcg - a[1].ndcg).map(([name, s]) => {
    const row = el("tr");
    row.append(el("td", "", name), el("td", "", s.ndcg.toFixed(3)), el("td", "", `${s.missorts} of ${GAME.length}`));
    return row;
  }));
}

function start() {
  [round, order, orders, closed] = [0, [], [], false];
  $("round").hidden = false;
  $("report").hidden = true;
  draw();
}

$("undo").onclick = () => { order.pop(); draw(); };
$("again").onclick = start;
$("next").onclick = () => {
  // First click: show the labels. Second click: next search.
  if (!closed) { closed = true; orders.push(order); return draw(); }
  if (round + 1 === GAME.length) return report();
  [round, order, closed] = [round + 1, [], false];
  draw();
  $("query").focus();
};
// The file is made inside the browser. Nothing is sent anywhere.
$("save").onclick = () => {
  const file = new Blob([JSON.stringify({ date: new Date().toISOString().slice(0, 10), orders }, null, 1) + "\n"]);
  const link = el("a");
  link.href = URL.createObjectURL(file);
  link.download = "my-hand-sort.json";
  link.click();
  URL.revokeObjectURL(link.href);
};

// The knowledge check. right: the number of the correct answer, counted from 0.
const QUESTIONS = [
  { ask: "Somebody searches for “snack bars without sugar”. Which product is exact?",
    options: ["Classic snack bars", "Sugar-free snack bars", "A jar of sugar"], right: 1,
    why: "The shopper wants the bars, but not the sugar. Classic bars could be a substitute." },
  { ask: "Which method was better in the experiment with 1,000 searches?",
    options: ["Keyword search", "Semantic search", "Nobody is proven better"], right: 2,
    why: "Semantic search has a slightly higher average, but the difference is so small that it may be luck." },
  { ask: "Why compare a new AI model with a simple baseline?",
    options: ["To see if it is worth the extra cost", "Because baselines are always better", "To make the chart longer"],
    right: 0, why: "A new model costs time and money. If a simple method is just as good, take the simple one." },
];
$("questions").append(...QUESTIONS.map(({ ask, options, right, why }, number) => {
  const box = el("fieldset"), answer = el("p");
  answer.setAttribute("role", "status");
  box.append(el("legend", "", `${number + 1}. ${ask}`), ...options.map((text, i) => {
    const button = el("button", "", text);
    button.onclick = () => {
      box.querySelectorAll("button").forEach((other) => other.classList.remove("yes", "no"));
      button.classList.add(i === right ? "yes" : "no");
      answer.textContent = i === right ? `✅ Yes. ${why}` : "🤔 Not quite. Try another one.";
    };
    return button;
  }), answer);
  return box;
}));
start();
