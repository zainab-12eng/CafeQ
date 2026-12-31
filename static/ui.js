// Skeleton handoff: show shimmer until the card photo is ready
document.querySelectorAll('img.food').forEach(img => {
  const card = img.closest('.card');
  card.classList.add('loading');
  const done = () => setTimeout(() => card.classList.remove('loading'), 350);
  if (img.complete) done();
  else img.onload = img.onerror = done;
});
// Tab pill glide
const tabs = document.querySelector('.tabs');
if (tabs) {
  const pill = document.createElement('span');
  pill.className = 'pill';
  tabs.prepend(pill);
  const move = tab => {
    tabs.querySelectorAll('.btn').forEach(t => t.classList.toggle('on', t === tab));
    Object.assign(pill.style, {left: tab.offsetLeft + 'px', top: tab.offsetTop + 'px',
      width: tab.offsetWidth + 'px', height: tab.offsetHeight + 'px'});
  };
  move(tabs.querySelector('.btn-primary') || tabs.querySelector('.btn'));
  tabs.querySelectorAll('.btn').forEach(t => t.addEventListener('click', e => {
    e.preventDefault();
    move(t);
    setTimeout(() => { location.href = t.href; }, 250);
  }));
}
// Toggle squash: submit after the animation
document.querySelectorAll('.squash.auto').forEach(box =>
  box.addEventListener('change', () => setTimeout(() => box.form.submit(), 300)));
// Magnetic buttons
document.querySelectorAll('.btn-primary, .btn-lg').forEach(b => {
  b.addEventListener('mousemove', e => {
    const r = b.getBoundingClientRect();
    b.style.transform = `translate(${(e.clientX - r.left - r.width / 2) * 0.2}px,` +
      `${(e.clientY - r.top - r.height / 2) * 0.3}px)`;
  });
  b.addEventListener('mouseleave', () => { b.style.transform = ''; });
});
// Button to progress
document.addEventListener('submit', e => {
  const form = e.target, button = e.submitter;
  if (!button || !button.classList.contains('btn-primary') || form.dataset.go) return;
  e.preventDefault();
  if (button.classList.contains('progressing')) return;
  button.classList.add('progressing');
  setTimeout(() => {
    form.dataset.go = '1';
    button.classList.remove('progressing');
    form.requestSubmit(button);
  }, 600);
});
