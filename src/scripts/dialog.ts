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
