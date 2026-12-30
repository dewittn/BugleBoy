import { escapeHtml } from './html.js';

const TOAST_MS = 3000;
let toastTimer;

export function openDialog(html, className) {
  const dialog = document.createElement('dialog');
  dialog.className = className;
  dialog.innerHTML = html;
  const heading = dialog.querySelector('h1');
  if (heading) {
    heading.id = 'dialog-title';
    dialog.setAttribute('aria-labelledby', heading.id);
  }
  document.body.append(dialog);
  dialog.addEventListener('close', () => dialog.remove());
  dialog.showModal();
  return dialog;
}

export function whenClosed(dialog) {
  return new Promise((resolve) => {
    dialog.addEventListener('close', () => {
      const form = dialog.querySelector('form');
      resolve({ answer: dialog.returnValue || 'dismissed', fields: new FormData(form) });
    });
  });
}

export function dialogForm(body, { yes, no = 'Cancel', isDangerous = false }) {
  return `<form method="dialog"><button value="yes" hidden></button>${body}<div class="row">
    <button value="no" formnovalidate ${isDangerous ? 'autofocus' : ''}>${escapeHtml(no)}</button>
    <button value="yes" class="${isDangerous ? 'danger' : 'primary'}">${escapeHtml(yes)}</button></div></form>`;
}

export async function ask({ title, body = '', ...buttons }) {
  const text = `<h1>${escapeHtml(title)}</h1>${body ? `<p>${escapeHtml(body)}</p>` : ''}`;
  const { answer } = await whenClosed(openDialog(dialogForm(text, buttons), 'ask'));
  return answer;
}

function toastElement() {
  const existing = document.querySelector('.toast');
  if (existing) return existing;
  const toast = document.createElement('div');
  toast.className = 'toast';
  toast.setAttribute('role', 'status');
  document.body.append(toast);
  return toast;
}

export function showToast(text) {
  const toast = toastElement();
  toast.textContent = text;
  requestAnimationFrame(() => toast.classList.add('show'));
  clearTimeout(toastTimer);
  toastTimer = setTimeout(() => toast.classList.remove('show'), TOAST_MS);
}
