import { onSwipe } from './swipe';

/**
 * Open a modal dialog with focus on the dialog itself rather than its first button.
 * Otherwise the browser focuses the sheet's handle on open and draws a focus outline
 * across it. Keyboard users can still Tab into the dialog's buttons.
 * The dialog needs tabindex="-1" to take focus.
 */
export function openDialog(dialog: HTMLDialogElement) {
  if (dialog.open) return;
  dialog.showModal();
  dialog.focus({ preventScroll: true });
}

/** Let every sheet on the page be closed by its handle, a tap outside it or a swipe down (Escape works by itself). */
export function closableSheets() {
  document.querySelectorAll<HTMLDialogElement>('dialog.sheet-dialog').forEach((dialog) => {
    dialog.addEventListener('click', (e) => {
      const target = e.target as HTMLElement;
      if (target === dialog || target.closest('[data-close]')) dialog.close();
    });
    onSwipe(dialog, { direction: 'down', follow: dialog, maxFollow: 200, onSwipe: () => dialog.close() });
  });
}
