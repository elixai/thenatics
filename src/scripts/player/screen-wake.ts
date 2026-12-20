/**
 * Keeps the screen on during a workout. The browser drops the lock whenever the page
 * is hidden, so it is requested again when the page comes back.
 * iOS: Safari 16.4+, installed home-screen apps from iOS 18.4.
 */
export class ScreenWake {
  private sentinel: WakeLockSentinel | null = null;
  private wanted = false;

  async request() {
    this.wanted = true;
    if (!('wakeLock' in navigator)) return;
    try {
      this.sentinel = await navigator.wakeLock.request('screen');
    } catch {
      /* denied (low battery, not visible): the workout still runs */
    }
  }

  async reacquire() {
    if (this.wanted && document.visibilityState === 'visible' && (!this.sentinel || this.sentinel.released)) {
      await this.request();
    }
  }

  async release() {
    this.wanted = false;
    try {
      await this.sentinel?.release();
    } catch {
      /* already released */
    }
    this.sentinel = null;
  }
}
