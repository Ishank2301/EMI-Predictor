'use strict';
const byId = id => document.getElementById(id);
const value = id => byId(id).value;
const number = id => Number(value(id));
const results = byId('results');

function row(name, metric) {
  const item = document.createElement('div');
  item.className = 'row';
  const label = document.createElement('span');
  const score = document.createElement('b');
  label.textContent = name;
  score.textContent = metric;
  item.append(label, score);
  results.append(item);
}
function note(text) {
  const item = document.createElement('div');
  item.className = 'note';
  item.textContent = text;
  results.append(item);
}
function options(id, labels) {
  byId(id).replaceChildren(...labels.map(text => new Option(text, text)));
}


const inr = new Intl.NumberFormat('en-IN', {style:'currency', currency:'INR'});
function render() {
  const rate = number('rate') / 1200;
  const months = number('months');
  const factor = rate ? -Math.expm1(-months * Math.log1p(rate)) / rate : months;
  const principal = number('amount');
  const payment = principal / factor;
  const total = payment * months;
  const budget = number('budget');
  row('Monthly payment', inr.format(payment));
  row('Total interest', inr.format(Math.max(0, total - principal)));
  row('Total payable', inr.format(total));
  row('Principal at your budget', inr.format(budget * factor));
  const delta = Math.round((budget - payment) * 100) / 100;
  note(delta === 0 ? 'Exactly on budget.' : inr.format(Math.abs(delta)) +
       (delta > 0 ? ' below' : ' above') + ' your monthly budget.');
}

function refresh() {
  results.replaceChildren();
  try {
    render();
  } catch (error) {
    results.replaceChildren();
    note('Unable to calculate results. Check the fields and reload the page.');
    console.error(error);
  }
}
byId('controls').addEventListener('submit', event => {
  event.preventDefault();
  refresh();
  if (window.innerWidth <= 760) results.parentElement.scrollIntoView({block: 'nearest'});
});
refresh();
