// Watches how long frames take. When a machine can't keep up it asks for a
// cheaper picture, one step at a time, and never asks for the old one back:
// a steady plain picture beats a good one that comes and goes.

export class Pace {
  /** 0 everything, 3 the bare minimum. */
  level = 0;
  private avg = 16;
  private slow = 0;
  private settle = 3;

  constructor(private readonly change: (level: number) => void, private readonly fixed: number | null = null) {
    if (fixed) {
      this.level = fixed;
      change(fixed);
    }
  }

  /** Something big just loaded, so don't judge the next few frames. */
  rest(secs = 1.5): void {
    this.settle = Math.max(this.settle, secs);
  }

  /** Milliseconds since the last frame. */
  feed(gap: number): void {
    if (this.fixed !== null || this.level >= 3) return;
    if (gap > 400) {
      this.rest();
      return;
    }
    const s = gap / 1000;
    if (this.settle > 0) {
      this.settle -= s;
      return;
    }
    this.avg += (gap - this.avg) * 0.05;
    // Under about 45 frames a second, for two and a half seconds.
    this.slow = this.avg > 22 ? this.slow + s : Math.max(0, this.slow - s * 2);
    if (this.slow < 2.5) return;
    this.slow = 0;
    this.avg = 16;
    this.rest(2);
    this.change(++this.level);
  }
}
