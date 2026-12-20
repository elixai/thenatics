/**
 * Beeps (Web Audio) and spoken cues (speech synthesis).
 * iOS only allows audio after a tap, so unlock() runs from the Start button.
 */
export class Sound {
  enabled = true;
  private ctx: AudioContext | null = null;

  unlock() {
    try {
      const AC = window.AudioContext ?? (window as unknown as { webkitAudioContext: typeof AudioContext }).webkitAudioContext;
      this.ctx ??= new AC();
      if (this.ctx.state === 'suspended') void this.ctx.resume();
      // A silent one-sample buffer fully unlocks output on iOS.
      const buffer = this.ctx.createBuffer(1, 1, 22050);
      const source = this.ctx.createBufferSource();
      source.buffer = buffer;
      source.connect(this.ctx.destination);
      source.start(0);
    } catch {
      this.ctx = null;
    }
    if ('speechSynthesis' in window) speechSynthesis.speak(new SpeechSynthesisUtterance(''));
  }

  beep(kind: 'tick' | 'go' | 'rest' | 'end') {
    if (!this.enabled || !this.ctx) return;
    const freq = { tick: 660, go: 990, rest: 520, end: 990 }[kind];
    const duration = kind === 'tick' ? 0.12 : 0.32;
    const t = this.ctx.currentTime;
    const osc = this.ctx.createOscillator();
    const gain = this.ctx.createGain();
    osc.type = 'sine';
    osc.frequency.value = freq;
    gain.gain.setValueAtTime(0.0001, t);
    gain.gain.exponentialRampToValueAtTime(0.35, t + 0.01);
    gain.gain.exponentialRampToValueAtTime(0.0001, t + duration);
    osc.connect(gain).connect(this.ctx.destination);
    osc.start(t);
    osc.stop(t + duration + 0.02);
  }

  say(text: string) {
    if (!this.enabled || !('speechSynthesis' in window)) return;
    speechSynthesis.cancel();
    const utterance = new SpeechSynthesisUtterance(text);
    utterance.rate = 1.05;
    speechSynthesis.speak(utterance);
  }

  stopSpeech() {
    if ('speechSynthesis' in window) speechSynthesis.cancel();
  }
}
