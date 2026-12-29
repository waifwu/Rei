// A movie over the stage: silent frames from a <video>, its sound from the sound mixer.

const FRAME = 1 / 10; // of the DS's films, in seconds

/** When a film has writing in its pictures, in seconds from and to. ui:caption.<film>.<number> has the words. */
const CAPTIONS = {
  dc_promo: [
    [34.1, 38], [38.1, 41.95], [42.1, 44.95], [48.1, 53], [53.1, 57.95], [61.1, 63.95], [64.1, 66.95], [67.1, 71], [74.1, 76.95],
    [77.1, 79.95], [80.1, 82.95], [83.1, 86], [86.1, 89.95], [90.1, 95], [95.1, 98.95], [99.1, 102.95], [103.1, 106.95],
    [107.1, 110.95], [111.2, 115.95], [116.2, 119.95], [120.2, 122.95], [123.2, 127.9], [136.5, 140.4],
  ],
};

export class Movie {
  done = false;
  #address;
  #sound;
  #held = false;
  #begun = false; // its first frame has come

  /**
   * `sound`: its recording, usually NAME_sound. With `last` it is silent instead, and at its end that many frames
   * go on repeating: with 1 it stops there, with 0 it is over.
   */
  constructor(name, { width, height, sound: voice = `${name}_sound`, last }, assets, sound) {
    Object.assign(this, { name, width, height });
    this.#sound = last === undefined ? sound : null;
    const entry = assets.get(name);
    if (!entry) {
      this.done = true;
      return;
    }
    this.#address = URL.createObjectURL(entry.blob);
    const video = Object.assign(document.createElement('video'), { muted: true, playsInline: true, src: this.#address });
    video.onended = () => {
      if (!last) this.done = true;
      else if (last > 1) {
        video.currentTime = video.duration - last * FRAME;
        this.#play();
      }
    };
    video.onerror = () => {
      if (this.done) return; // stopped before it had begun
      console.error(`${name} does not play`, video.error);
      this.done = true;
    };
    video.onplaying = () => {
      if (last === undefined && !this.done && sound.playing('movie') === undefined) sound.play('movie', voice, video.currentTime);
    };
    video.requestVideoFrameCallback?.(() => { this.#begun = true; });
    this.video = video;
    this.#play();
  }

  /** The video once it can be drawn. Safari stops the whole page when a film is drawn before its first frame has come. */
  get frame() {
    const { video } = this;
    if (!video || video.readyState < HTMLMediaElement.HAVE_CURRENT_DATA) return undefined;
    return this.#begun || !video.requestVideoFrameCallback ? video : undefined;
  }

  /** The text for the writing in the picture now, if there is any. */
  get caption() {
    const time = this.video?.currentTime;
    const at = CAPTIONS[this.name]?.findIndex(([from, to]) => from <= time && time < to) ?? -1;
    return at < 0 ? null : `ui:caption.${this.name}.${at + 1}`;
  }

  pause() {
    this.#held = this.video?.paused === false; // one that has ended must not begin again
    this.video?.pause();
  }

  resume() { if (this.#held) this.#play(); }

  #play() {
    this.video?.play().catch((error) => {
      if (this.done || error.name === 'AbortError') return; // stopped or paused before it began
      console.error(error);
      this.done = true;
    });
  }

  stop() {
    this.done = true;
    this.#sound?.stop('movie');
    this.video?.pause();
    this.video?.removeAttribute('src');
    this.video?.load(); // lets go of the file before its address is gone, which takes Safari a moment
    const address = this.#address;
    if (address) setTimeout(() => URL.revokeObjectURL(address), 2000);
    this.video = this.#address = undefined;
  }
}
