/**
 * Short message at the bottom of the screen, read out by screen readers.
 * With an action (such as Undo) it shows a button; one toast at a time.
 */
export function toast(message: string, ms = 2200, action?: { label: string; run: () => void }) {
  document.querySelectorAll('.toast').forEach((t) => t.remove());
  const el = document.createElement('div');
  el.className = 'toast';
  el.setAttribute('role', 'status');
  el.append(document.createTextNode(message));
  const dismiss = () => {
    el.style.opacity = '0';
    setTimeout(() => el.remove(), 300);
  };
  if (action) {
    const b = document.createElement('button');
    b.type = 'button';
    b.className = 'toast__action';
    b.textContent = action.label;
    b.addEventListener('click', () => {
      dismiss();
      action.run();
    }, { once: true });
    el.append(b);
  }
  document.body.append(el);
  setTimeout(dismiss, ms);
}
