// Offline support: registers the service worker (built into dist/sw.js) and asks it to save files.
// Service workers need https (or localhost), so phone testing over LAN http simply skips this.

const supported = () => 'serviceWorker' in navigator && window.isSecureContext && import.meta.env.PROD;

export function registerServiceWorker() {
  if (!supported()) return;
  navigator.serviceWorker.register(`${import.meta.env.BASE_URL.replace(/\/?$/, '/')}sw.js`).catch(() => {});
}

export interface SaveProgress {
  done: number;
  total: number;
  failed: number;
  finished?: boolean;
}

/** Ask the service worker to save these URLs. Resolves when it has finished (or right away if unsupported). */
export async function saveForOffline(urls: string[], onProgress?: (p: SaveProgress) => void): Promise<SaveProgress | null> {
  if (!supported() || !urls.length) return null;
  const reg = await navigator.serviceWorker.ready;
  const worker = reg.active;
  if (!worker) return null;
  return new Promise((resolve) => {
    const channel = new MessageChannel();
    channel.port1.onmessage = (e: MessageEvent<SaveProgress>) => {
      onProgress?.(e.data);
      if (e.data.finished) {
        channel.port1.close();
        resolve(e.data);
      }
    };
    worker.postMessage({ type: 'save', urls }, [channel.port2]);
  });
}

/** How many of these URLs are already saved on this phone. */
export async function countSaved(urls: string[]): Promise<number> {
  if (!('caches' in window)) return 0;
  const hits = await Promise.all(urls.map((u) => caches.match(new URL(u, location.href).href, { ignoreVary: true })));
  return hits.filter(Boolean).length;
}
