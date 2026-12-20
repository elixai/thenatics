export interface SwipeOptions {
  /** Direction that triggers the action. */
  direction: 'up' | 'down';
  onSwipe: () => void;
  /** Element that follows the finger while dragging (defaults to none). */
  follow?: HTMLElement;
  /** Furthest the followed element moves, in px. */
  maxFollow?: number;
  /** Distance that counts as a swipe, in px. A quick flick needs less. */
  threshold?: number;
}

/**
 * Vertical swipe on `area` using Pointer Events (touch, pen and mouse).
 * A tap still works as a tap; a drag never also fires a click.
 * Give the area `touch-action: none` in CSS so the browser doesn't scroll instead.
 */
export function onSwipe(area: HTMLElement, options: SwipeOptions) {
  const { direction, onSwipe: trigger, follow, maxFollow = 90, threshold = 48 } = options;
  const sign = direction === 'up' ? -1 : 1;
  let pointer: number | null = null;
  let startY = 0;
  let startT = 0;
  let dragged = false;
  let distance = 0;
  let suppressClick = false;

  const settle = () => {
    if (!follow) return;
    follow.style.transition = 'transform 0.2s ease';
    follow.style.transform = '';
    follow.addEventListener('transitionend', () => (follow.style.transition = ''), { once: true });
  };

  area.addEventListener('pointerdown', (e) => {
    suppressClick = false; // a new touch is a new gesture; never swallow its tap
    if (e.button !== 0 || pointer !== null) return;
    pointer = e.pointerId;
    startY = e.clientY;
    startT = performance.now();
    dragged = false;
    distance = 0;
  });

  area.addEventListener('pointermove', (e) => {
    if (e.pointerId !== pointer) return;
    const raw = e.clientY - startY;
    distance = direction === 'up' ? -raw : raw; // positive when moving in `direction`
    if (!dragged && Math.abs(raw) > 8) {
      dragged = true;
      area.setPointerCapture(e.pointerId);
    }
    if (dragged && follow) {
      // Follow the finger in the swipe direction, with resistance; barely move the other way.
      const toward = Math.min(Math.max(distance, 0), maxFollow) * 0.7;
      const away = Math.max(Math.min(distance, 0), -24) * 0.3;
      follow.style.transition = '';
      follow.style.transform = `translateY(${sign * (toward + away)}px)`;
    }
  });

  const end = (e: PointerEvent) => {
    if (e.pointerId !== pointer) return;
    pointer = null;
    if (!dragged) return;
    suppressClick = true;
    setTimeout(() => (suppressClick = false), 400);
    const speed = distance / Math.max(1, performance.now() - startT); // px per ms
    settle();
    if (distance >= threshold || (speed > 0.45 && distance > 16)) trigger();
  };
  area.addEventListener('pointerup', end);
  area.addEventListener('pointercancel', (e) => {
    if (e.pointerId !== pointer) return;
    pointer = null;
    settle();
  });

  // A drag that ends over a button must not also press it.
  area.addEventListener(
    'click',
    (e) => {
      if (!suppressClick) return;
      suppressClick = false;
      e.preventDefault();
      e.stopPropagation();
    },
    true,
  );
}
